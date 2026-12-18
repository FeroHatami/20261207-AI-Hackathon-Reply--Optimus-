"""Digest: turn one 10-day slice of events into one pattern record.

This is where thousands of log lines become a few numbers, and where records
from different systems are linked by lot, purchase order and customer order.
It looks back at most LOOKBACK days, in both memory modes.
"""
from collections import defaultdict

BUCKET = 10
LOOKBACK = 60
LAG = 3  # days to wait after a slice ends before digesting it


def _index(events):
    lots, orders, batches, pos = defaultdict(dict), defaultdict(dict), {}, {}
    cases = defaultdict(list)  # (type, id) -> [(day, time, activity)]
    po_lot = {}
    mails, mrp, plans, queue, results = [], [], [], [], []
    for e in sorted(events, key=lambda e: (e["day"], e.get("t", "00:00"))):
        k, d, t = e["kind"], e["day"], e.get("t", "00:00")
        L = lots[e["lot"]] if e.get("lot") is not None else None
        if k == "po":
            pos[e["po"]] = e
        elif k == "gr":
            L.update(material=e["material"], supplier=e["supplier"], received=d, po=e["po"], qty=e["qty"])
            po_lot[e["po"]] = e["lot"]
            if e["po"] in pos:
                pd = pos[e["po"]]["day"]
                # planning: the last MRP snapshot before a human purchase order shows the stock position
                # (released + quarantine + on order) running into the reorder point
                snap = next((x for x in reversed(mrp) if x["material"] == e["material"] and pd - 7 <= x["day"] <= pd), None)
                if snap and pos[e["po"]].get("by") != "automation" and \
                        snap["released"] + snap["quarantine"] + snap["on_order"] - snap["use"] * (pd - snap["day"] + 1) <= snap["reorder"]:
                    cases[("lot", e["lot"])].append((snap["day"], "00:00", "planning:near_reorder_point"))
                cases[("lot", e["lot"])].append((pd, "00:01", "erp:purchase_order"))
            cases[("lot", e["lot"])].append((d, t, "erp:goods_receipt"))
        elif k == "lot":
            L.setdefault("material", e["material"])
            L.setdefault("received", e["received"])
            L["expiry"] = e["expiry"]
        elif k == "lab_sample":
            L.setdefault("material", e.get("material"))
            L.setdefault("supplier", e.get("supplier"))
            cases[("lot", e["lot"])].append((d, t, "lab:sample_received"))
        elif k == "coa_block":
            L["block"] = d
            cases[("lot", e["lot"])].append((d, t, "lab:coa_block"))
        elif k == "coa_ok":
            L["unblock"] = d
            cases[("lot", e["lot"])].append((d, t, "lab:coa_received"))
        elif k == "lab_result":
            L["verdict"], L["result_day"] = e.get("verdict"), d
            results.append(e)
            cases[("lot", e["lot"])].append((d, t, "lab:result_" + str(e.get("verdict", "")).lower()))
        elif k == "lab_queue":
            queue.append(e)
        elif k == "mv":
            if e["mtype"] == "release":
                L["release"] = d
            if e["mtype"] in ("writeoff", "reject"):
                L["gone"] = d
            cases[("lot", e["lot"])].append((d, t, "warehouse:" + e["mtype"]))
        elif k == "writeoff":
            L["wo"] = (d, e["qty"], e["reason"])
            L.setdefault("material", e["material"])
            cases[("lot", e["lot"])].append((d, "23:00", "erp:writeoff_" + e["reason"].lower()))
        elif k == "order":
            orders[e["order"]].update(product=e["product"], day=d, due=e["due"], units=e["units"])
            cases[("order", e["order"])].append((d, t, "erp:customer_order"))
        elif k == "ship":
            orders[e["order"]]["shipped"] = d
            cases[("order", e["order"])].append((d, "23:00", "erp:shipment"))
        elif k == "wait":
            orders[e["order"]].setdefault("waits", []).append((d, e.get("missing", [])))
            cases[("order", e["order"])].append((d, t, "mes:wait_material"))
        elif k == "batch_start":
            batches[e["batch"]] = {"product": e.get("product"), "order": e.get("order"), "day": d, "lots": []}
            cases[("order", e["order"])].append((d, t, "mes:batch_start"))
        elif k == "consume" and e["batch"] in batches:
            batches[e["batch"]]["lots"].append((e["lot"], e["material"], e["qty"]))
        elif k == "batch_end" and e["batch"] in batches:
            batches[e["batch"]]["qc"] = e.get("qc")
            cases[("order", batches[e["batch"]]["order"])].append((d, t, "mes:batch_end_" + str(e.get("qc", "")).lower()))
        elif k == "mail":
            mails.append(e)
        elif k == "mrp":
            mrp.append(e)
        elif k == "plan":
            plans.append(e)
    for e in mails:
        for po in e["pos"]:
            if po in po_lot:
                cases[("lot", po_lot[po])].append((e["day"], "08:00", "mail:" + e["cls"]))
        for o in e["orders"]:
            cases[("order", o)].append((e["day"], "08:00", "mail:" + e["cls"]))
    # planning: the production plan lists open orders; an order still on it after its due day is backlog
    for e in plans:
        for oid, O in orders.items():
            if O.get("product") == e["product"] and O.get("day", 9e9) <= e["day"] and \
                    (O.get("shipped") is None or O["shipped"] > e["day"]) and \
                    (O.get("due") == e["due"] or (O.get("due", 9e9) < e["day"] and e["due"] == e["day"])):
                cases[("order", oid)].append((e["day"], "06:00", "planning:open_on_plan"))
    return lots, orders, batches, pos, cases, mails, mrp, queue, results


def digest_bucket(archive, b):
    s, e = b * BUCKET, (b + 1) * BUCKET
    events = archive.events(s - LOOKBACK, e + LAG)
    lots, orders, batches, pos, cases, mails, mrp, queue, results = _index(events)
    inb = lambda d: d is not None and s <= d < e
    dd = lambda: defaultdict(float)
    st = {"b": b, "from": s, "to": e, "sources": sorted({x["sys"] for x in events if inb(x["day"])})}

    # lab
    per_day = defaultdict(int)
    for r in results:
        if inb(r["day"]):
            per_day[r["day"]] += 1
    q = [x["depth"] for x in queue if inb(x["day"])]
    st["lab"] = {"tests": sum(per_day.values()), "max_tests_day": max(per_day.values(), default=0),
                 "fail": sum(1 for r in results if inb(r["day"]) and r.get("verdict") == "FAIL"),
                 "queue_mean": round(sum(q) / len(q), 2) if q else 0.0, "queue_max": max(q, default=0), "days": len(q)}

    # lots: quarantine time, suppliers, materials
    quar, sup, mat = defaultdict(dd), defaultdict(dd), defaultdict(dd)
    rem_min, sup_mat, blocks = {}, defaultdict(set), []
    wo_n = wo_unrel = 0
    for lid, L in lots.items():
        m, sp = L.get("material"), L.get("supplier")
        if inb(L.get("release")) and L.get("received") is not None and L.get("po") is not None:
            dur = L["release"] - L["received"]
            quar[m]["n"] += 1
            quar[m]["sum"] += dur
            quar[m]["max"] = max(quar[m]["max"], dur)
        if inb(L.get("received")) and L.get("po") is not None:
            sup[sp]["gr"] += 1
            sup_mat[sp].add(m)
            mat[m]["gr_kg"] += L.get("qty", 0)
            if L["po"] in pos:
                sup[sp]["lead_sum"] += L["received"] - pos[L["po"]]["day"]
                sup[sp]["lead_n"] += 1
            if L.get("expiry") is not None:
                rem = L["expiry"] - L["received"]
                rem_min[(sp, m)] = min(rem_min.get((sp, m), 999), rem)
                mat[m]["shelf_max"] = max(mat[m]["shelf_max"], rem)
        if inb(L.get("block")):
            sup[sp]["blocks"] += 1
        if inb(L.get("unblock")) and L.get("block") is not None:
            blocks.append(L["unblock"] - L["block"])
        if inb(L.get("result_day")) and L.get("verdict") == "FAIL":
            sup[sp]["lab_fail"] += 1
        if L.get("wo") and inb(L["wo"][0]):
            mat[m]["writeoff_kg"] += L["wo"][1]
            if L["wo"][2] == "EXPIRED":
                wo_n += 1
                wo_unrel += 1 if L.get("release") is None and L.get("po") is not None else 0
                mat[m]["expired_kg"] += L["wo"][1]
    for p in pos.values():
        if inb(p["day"]) and p.get("by") != "automation":
            mat[p["material"]]["po_n"] += 1
            mat[p["material"]]["po_qty_sum"] += p["qty"]
    for x in mrp:
        if inb(x["day"]):
            mat[x["material"]]["reorder"] = x["reorder"]
    st["quar"] = {m: dict(v) for m, v in quar.items()}
    st["sup"] = {k: dict(v, materials=sorted(sup_mat[k]), rem_min={m: r for (s2, m), r in rem_min.items() if s2 == k})
                 for k, v in sup.items() if k}
    st["block_days"] = [min(blocks), max(blocks), len(blocks)] if blocks else None
    st["wo_expired_lots"], st["wo_expired_unreleased"] = wo_n, wo_unrel

    # production and orders
    prod = defaultdict(dd)
    recipe = defaultdict(dd)
    line = defaultdict(int)
    qc = {"near_n": 0, "near_fail": 0, "far_n": 0, "far_fail": 0}
    for B in batches.values():
        if not inb(B["day"]) or "qc" not in B:
            continue
        P = prod[B["product"]]
        P["batches"] += 1
        P["qc_fail"] += B["qc"] == "FAIL"
        line[B["day"]] += 1
        rems = []
        for lid, m, qty in B["lots"]:
            recipe[B["product"]][m] += qty
            mat[m]["issue_kg"] += qty
            if lots[lid].get("expiry") is not None:
                rems.append(lots[lid]["expiry"] - B["day"])
        if rems:
            grp = "near" if min(rems) <= 3 else "far" if min(rems) > 7 else None
            if grp:
                qc[grp + "_n"] += 1
                qc[grp + "_fail"] += B["qc"] == "FAIL"
    waits, waits_total, waits_q = defaultdict(int), 0, 0
    dues = []
    for oid, O in orders.items():
        if "product" not in O:
            continue
        P = prod[O["product"]]
        if inb(O["day"]):
            P["orders"] += 1
            P["units"] += O["units"]
            dues.append(O["due"] - O["day"])
        if inb(O["due"]):
            P["due"] += 1
            late = O.get("shipped") is None or O["shipped"] > O["due"]
            P["late"] += late
            P["late_with_wait"] += bool(late and O.get("waits"))
        for wd, missing in O.get("waits", []):
            if inb(wd):
                for m in missing:
                    waits[m] += 1
                    waits_total += 1
                    waits_q += any(L.get("material") == m and L.get("po") is not None and L.get("received", 9e9) <= wd
                                   and (L.get("release") is None or L["release"] > wd)
                                   and (L.get("gone") is None or L["gone"] > wd) for L in lots.values())
    st["prod"] = {p: dict(v, recipe={m: round(k / v["batches"], 2) for m, k in recipe[p].items()} if v.get("batches") else {})
                  for p, v in prod.items()}
    st["mat"] = {m: dict(v) for m, v in mat.items() if m}
    st["waits"], st["waits_total"], st["waits_q"] = dict(waits), waits_total, waits_q
    st["qc"] = qc
    st["line_max"] = max(line.values(), default=0)
    st["due_days"] = [min(dues), max(dues)] if dues else None

    # mail
    mc, notices, compl, compl_late, templates = defaultdict(int), [], 0, 0, {}
    for m in mails:
        if not inb(m["day"]):
            continue
        mc[m["cls"]] += 1
        templates[m["template"]] = {"cls": m["cls"], "from": m["frm"].split("@")[0], "example": m["body"][:140]}
        if m["cls"] == "lab_staffing" and len(m["dates"]) >= 2:
            notices.append([m["dates"][0], m["dates"][1], m["day"]])
        if m["cls"] == "complaint_late":
            compl += 1
            O = orders.get(m["orders"][0], {}) if m["orders"] else {}
            compl_late += bool(O.get("due") is not None and (O.get("shipped") is None or O["shipped"] > O["due"]))
    st["mail"], st["notices"], st["complaints"], st["complaints_late"] = dict(mc), notices, compl, compl_late
    st["templates"] = templates

    # directly-follows counts over linked cases (process discovery)
    dfg = defaultdict(lambda: [0, 0])
    acts = defaultdict(int)
    for (ctype, cid), evs in cases.items():
        seq, seen = [], set()
        for d, t, a in sorted(evs):
            if a not in seen:
                seen.add(a)
                seq.append((d, a))
        for (d1, a1), (d2, a2) in zip(seq, seq[1:]):
            if inb(d2):
                dfg[f"{a1}>{a2}"][0] += 1
                dfg[f"{a1}>{a2}"][1] += d2 - d1
        for d, a in seq:
            if inb(d):
                acts[a] += 1
    st["dfg"], st["acts"] = {k: v for k, v in dfg.items()}, dict(acts)
    return st


def bucket_text(st):
    lab, late = st["lab"], sum(p.get("late", 0) for p in st["prod"].values())
    due = sum(p.get("due", 0) for p in st["prod"].values())
    qn = sum(v["n"] for v in st["quar"].values())
    qd = sum(v["sum"] for v in st["quar"].values()) / qn if qn else 0
    return (f"Days {st['from']}-{st['to'] - 1}: lab ran {lab['tests']} tests, queue mean {lab['queue_mean']} (max {lab['queue_max']}); "
            f"{qn:.0f} lots released after {qd:.1f} days in quarantine on average; "
            f"{sum(v.get('blocks', 0) for v in st['sup'].values()):.0f} CoA blocks; {st['waits_total']} material waits in production; "
            f"{late:.0f} of {due:.0f} orders late; {st['wo_expired_lots']} lots expired; {st['complaints']} complaint mails.")
