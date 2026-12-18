"""STAND-IN company. This is NOT the a4sx World-Sim.

We wrote it ourselves from the mechanics the brief names for the `nordbrot`
template (quarantine until lab release, CoA blocks, expired-stock write-offs,
~60 days of history, six systems with different formats, a helpdesk that
rejects requests). Numbers measured here say nothing about the real simulation.

The same engine is reused by wsa/twin.py with parameters LEARNED from memory.
"""
import copy
import datetime
import json
import random

EPOCH = datetime.date(2026, 1, 1)
SYSTEMS = ["erp", "mes", "warehouse", "planning", "mail", "lab"]
RESOURCES = {
    "erp": ["purchase_orders", "goods_receipts", "customer_orders", "writeoffs"],
    "warehouse": ["stock.csv", "movements.csv"],
    "lab": ["lab.log"],
    "mes": ["mes.log"],
    "planning": ["mrp.csv", "plan.csv"],
    "mail": ["ops.mbox"],
}


def d2date(day):
    return EPOCH + datetime.timedelta(days=day)


def in_window(day, windows):
    """windows: list of (doy_from, doy_to); doy_to may exceed 365 (wraps)."""
    y = d2date(day).timetuple().tm_yday
    return any(a <= y <= b or a <= y + 365 <= b for a, b in windows)


TRUE_PARAMS = {
    "materials": {
        "MEHL-550": {"shelf": 120, "po_qty": 3000, "reorder": 4500, "suppliers": ["MUEHLE-NORD", "KORNHAUS"]},
        "HEFE": {"shelf": 21, "po_qty": 100, "reorder": 160, "suppliers": ["HEFE-AG"]},
        "BUTTER": {"shelf": 45, "po_qty": 600, "reorder": 420, "suppliers": ["MOLKEREI-WEST"]},
        "SAATEN": {"shelf": 180, "po_qty": 800, "reorder": 300, "suppliers": ["SAATGUT-KG"]},
    },
    "suppliers": {
        "MUEHLE-NORD": {"lead": 2, "coa_miss": 0.03, "age_max": 10},
        "KORNHAUS": {"lead": 3, "coa_miss": 0.30, "age_max": 20},
        "HEFE-AG": {"lead": 2, "coa_miss": 0.05, "age_max": 6},
        "MOLKEREI-WEST": {"lead": 2, "coa_miss": 0.12, "age_max": 8},
        "SAATGUT-KG": {"lead": 4, "coa_miss": 0.02, "age_max": 15},
    },
    "products": {
        "BROT": {"recipe": {"MEHL-550": 100, "HEFE": 3}, "demand": 2.0, "units_max": 3},
        "BRIOCHE": {"recipe": {"MEHL-550": 80, "HEFE": 4, "BUTTER": 30}, "demand": 1.0, "units_max": 3},
        "KORNBROT": {"recipe": {"MEHL-550": 90, "HEFE": 3, "SAATEN": 20}, "demand": 1.0, "units_max": 3},
    },
    "lab": {"cap_normal": 2.0, "cap_slow": 0.4, "windows": [(196, 226), (354, 371)], "pass_rate": 0.97},
    "coa_block_days": (4, 8),
    "qc_fail_base": 0.03,
    "qc_fail_near": 0.30,
    "near_days": 3,
    "line_cap": 12,
    "due_days": (2, 5),
    "history_days": 60,
}

WH_STATUS = {"QUARANTINE": "Q", "RELEASED": "FREI", "BLOCKED": "GESPERRT"}


class AccessDenied(Exception):
    pass


class Company:
    def __init__(self, params=None, seed=7, start_day=0):
        self.p = copy.deepcopy(params or TRUE_PARAMS)
        self.rng = random.Random(seed)  # supply, lab and batch draws
        self.rng_d = random.Random(seed * 7919 + 1)  # customer demand: its own stream, so forks see the same orders
        self.day = start_day
        self.lots, self.pos, self.orders = {}, {}, {}
        self.batches = []
        self.lab_queue = []
        self.lab_credit = 0.0
        self.picking = {m: "FIFO" for m in self.p["materials"]}
        self.ev = {s: [] for s in SYSTEMS}  # (day, record) per system, rendered with retention
        self.mails = []
        self.tickets = {}
        self.grants = {}
        self.training = set()
        self.n = {"lot": 0, "po": 0, "co": 0, "batch": 0, "gr": 0, "wo": 0, "mail": 0, "hd": 0}
        self.actions = []
        self.use_hist = []  # (day, material, kg)
        for m, mp in self.p["materials"].items():
            sup = mp["suppliers"][0]
            self._new_lot(m, sup, mp["reorder"] * 1.4, start_day, start_day + mp["shelf"], None, status="RELEASED")

    # ---------- helpers
    def _id(self, k):
        self.n[k] += 1
        return self.n[k]

    def _new_lot(self, m, sup, qty, received, expiry, po, status):
        i = self._id("lot")
        self.lots[i] = {"id": i, "material": m, "supplier": sup, "qty": float(qty), "qty0": float(qty),
                        "status": status, "received": received, "expiry": expiry, "po": po, "prio": 0,
                        "queued": None, "released": received if status == "RELEASED" else None,
                        "block_until": None, "touched": received}
        return self.lots[i]

    def _mail(self, frm, to, subject, body):
        self.mails.append({"id": self._id("mail"), "day": self.day, "from": frm, "to": to, "subject": subject, "body": body})

    def _mv(self, lot, kind, qty, t="06:00"):
        self.ev["warehouse"].append((self.day, {"lot": lot["id"], "mv": kind, "qty": qty, "t": t}))
        lot["touched"] = self.day

    def _lab(self, text, t):
        self.ev["lab"].append((self.day, f"{d2date(self.day).isoformat()}T{t}:00 [LIMS] {text}"))

    def _mes(self, t, kind, text):
        self.ev["mes"].append((self.day, f"D{self.day:04d}|{t}|{kind}|{text}"))

    def _wo(self, lot, reason):
        if lot["qty"] <= 0:
            return
        self.ev["erp"].append((self.day, {"type": "wo", "doc": f"WO-{self._id('wo'):06d}", "lot": lot["id"],
                                          "material": lot["material"], "qty": round(lot["qty"], 1), "reason": reason}))
        self._mv(lot, "WOF" if reason == "EXPIRED" else "REJ", round(lot["qty"], 1), "05:30")
        lot["wo_qty"], lot["wo_day"], lot["wo_reason"] = lot["qty"], self.day, reason
        lot["qty"] = 0.0
        lot["status"] = reason
        if lot["id"] in self.lab_queue:
            self.lab_queue.remove(lot["id"])

    def create_po(self, material, qty, supplier=None, by="MRP"):
        mp = self.p["materials"][material]
        supplier = supplier if supplier in mp["suppliers"] else self.rng.choice(mp["suppliers"])
        i = self._id("po")
        lead = self.p["suppliers"][supplier]["lead"] + (1 if self.rng.random() < 0.25 else 0)
        self.pos[i] = {"id": i, "material": material, "supplier": supplier, "qty": float(qty), "day": self.day,
                       "eta": self.day + lead, "status": "OPEN", "by": by, "coa_req": False}
        return i

    # ---------- one simulated day
    def step(self):
        d, p = self.day, self.p
        # helpdesk decisions
        for t in self.tickets.values():
            if t["status"] == "OPEN" and t["decide_on"] <= d:
                t["status"], t["message"] = t["_dec"]
                if t["status"] == "GRANTED":
                    if t["system"] == "training":
                        self.training.add((t["user"], t["role"]))
                    else:
                        self.grants.setdefault(t["user"], set()).add(t["system"])
        # HR notice five days before a slow lab window
        wins = [tuple(w) for w in p["lab"]["windows"]]
        if wins and in_window(d + 5, wins) and not in_window(d + 4, wins):
            end = d + 5
            while in_window(end + 1, wins):
                end += 1
            self._mail("hr@nordbrot.example", "all@nordbrot.example", "Lab staffing reduced",
                       f"From {d2date(d + 5).isoformat()} to {d2date(end).isoformat()} the QC lab runs with reduced "
                       "staffing (holidays). Expect longer turnaround for incoming goods release.")
        # goods receipts
        for po in self.pos.values():
            if po["status"] == "OPEN" and po["eta"] <= d:
                po["status"] = "RECEIVED"
                sp = p["suppliers"][po["supplier"]]
                shelf = p["materials"][po["material"]]["shelf"]
                lot = self._new_lot(po["material"], po["supplier"], po["qty"], d,
                                    d + shelf - self.rng.randint(0, sp["age_max"]), po["id"], "QUARANTINE")
                self.ev["erp"].append((d, {"type": "gr", "gr": f"GR-{self._id('gr'):06d}", "po": po["id"], "lot": lot["id"],
                                           "material": lot["material"], "supplier": lot["supplier"], "qty": lot["qty"]}))
                self._mv(lot, "GR", lot["qty"], "04:10")
                self._lab(f"SAMPLE_RECEIVED lot#{lot['id']} material={lot['material']} supplier={lot['supplier']}", "04:30")
                miss = sp["coa_miss"] * (0.2 if po["coa_req"] else 1.0)
                if self.rng.random() < miss:
                    lot["status"] = "BLOCKED"
                    lot["block_until"] = d + self.rng.randint(*p["coa_block_days"])
                    self._mv(lot, "BLK", lot["qty"], "04:45")
                    self._lab(f"COA_BLOCK lot#{lot['id']} reason=COA_MISSING", "04:40")
                    self._mail("purchasing@nordbrot.example", f"sales@{po['supplier'].lower()}.example",
                               f"Missing CoA for PO-{po['id']:06d}",
                               f"Delivery for PO-{po['id']:06d} (lot NB-LOT-{lot['id']:06d}) arrived without a certificate "
                               "of analysis. The lot is blocked until we receive it.")
                else:
                    lot["queued"] = d
                    self.lab_queue.append(lot["id"])
        # CoA arrives
        for lot in self.lots.values():
            if lot["status"] == "BLOCKED" and lot["block_until"] is not None and lot["block_until"] <= d:
                lot["status"], lot["queued"], lot["block_until"] = "QUARANTINE", d, None
                self.lab_queue.append(lot["id"])
                self._mv(lot, "UNB", lot["qty"], "04:50")
                self._lab(f"COA_RECEIVED lot#{lot['id']}", "04:48")
                self._mail(f"sales@{lot['supplier'].lower()}.example", "purchasing@nordbrot.example",
                           f"RE: Missing CoA for PO-{lot['po']:06d}", "Please find the certificate of analysis attached.")
        # lab
        slow = in_window(d, wins)
        self.lab_credit += p["lab"]["cap_slow"] if slow else p["lab"]["cap_normal"]
        self.lab_queue.sort(key=lambda i: (-self.lots[i]["prio"], self.lots[i]["queued"], i))
        while self.lab_credit >= 1 and self.lab_queue:
            self.lab_credit -= 1
            lot = self.lots[self.lab_queue.pop(0)]
            if self.rng.random() < p["lab"]["pass_rate"]:
                lot["status"], lot["released"] = "RELEASED", d
                self._mv(lot, "REL", lot["qty"], "05:20")
                self._lab(f"RESULT lot#{lot['id']} verdict=PASS", "05:10")
            else:
                self._lab(f"RESULT lot#{lot['id']} verdict=FAIL", "05:10")
                self._mail("quality.lead@nordbrot.example", "purchasing@nordbrot.example",
                           f"Lot NB-LOT-{lot['id']:06d} rejected", f"Incoming inspection failed for {lot['material']}.")
                self._wo(lot, "QC_REJECT")
        if not self.lab_queue:
            self.lab_credit = min(self.lab_credit, 1.0)
        self._lab(f"QUEUE depth={len(self.lab_queue)}", "17:00")
        # expiry
        for lot in self.lots.values():
            if lot["qty"] > 0 and lot["expiry"] < d and lot["status"] in ("QUARANTINE", "BLOCKED", "RELEASED"):
                self._wo(lot, "EXPIRED")
        # new customer orders
        for prod, pp in p["products"].items():
            k = int(pp["demand"]) + (1 if self.rng_d.random() < pp["demand"] % 1 else 0)
            k += self.rng_d.choice([-1, 0, 0, 1])
            for _ in range(max(k, 0)):
                i = self._id("co")
                self.orders[i] = {"id": i, "product": prod, "units": self.rng_d.randint(1, pp["units_max"]), "day": d,
                                  "due": d + self.rng_d.randint(*p["due_days"]), "left": 0, "shipped": None}
                self.orders[i]["left"] = self.orders[i]["units"]
        # production (make to order, earliest due date first)
        cap, minute = p["line_cap"], 0
        for o in sorted((o for o in self.orders.values() if o["left"] > 0), key=lambda o: (o["due"], o["id"])):
            while o["left"] > 0 and cap > 0:
                rec = p["products"][o["product"]]["recipe"]
                avail = {m: sorted((l for l in self.lots.values() if l["material"] == m and l["status"] == "RELEASED"
                                    and l["qty"] > 0 and l["expiry"] >= d),
                                   key=lambda l: (l["expiry"] if self.picking[m] == "FEFO" else l["received"], l["id"]))
                         for m in rec}
                missing = [m for m in rec if sum(l["qty"] for l in avail[m]) < rec[m]]
                if missing:
                    self._mes("06:00", "WAIT_MATERIAL", f"order=CO-{o['id']:06d} product={o['product']} missing={','.join(missing)}")
                    break
                b = self._id("batch")
                minute += 7
                t = f"{6 + minute // 60:02d}:{minute % 60:02d}"
                self._mes(t, "BATCH_START", f"batch=B{b:06d} product={o['product']} order=CO-{o['id']:06d}")
                near = False
                for m, need in rec.items():
                    for l in avail[m]:
                        take = min(need, l["qty"])
                        if take <= 0:
                            continue
                        l["qty"] -= take
                        need -= take
                        near = near or (l["expiry"] - d <= p["near_days"])
                        self._mes(t, "CONSUME", f"batch=B{b:06d} lot={l['id']:06d}/{m} qty={take:g}")
                        self._mv(l, "ISS", take, t)
                        self.use_hist.append((d, m, take))
                        if need <= 0:
                            break
                fail = self.rng.random() < (p["qc_fail_near"] if near else p["qc_fail_base"])
                self._mes(t, "BATCH_END", f"batch=B{b:06d} qc={'FAIL' if fail else 'PASS'}")
                self.batches.append({"day": d, "fail": fail, "kg": sum(rec.values())})
                cap -= 1
                if not fail:
                    o["left"] -= 1
            if o["left"] == 0 and o["shipped"] is None:
                o["shipped"] = d
            if cap <= 0:
                break
        # MRP reorder
        for m, mp in p["materials"].items():
            if self._position(m)[3] < mp["reorder"]:
                self.create_po(m, mp["po_qty"])
        # complaints for orders that became late yesterday
        for o in self.orders.values():
            if o["due"] == d - 1 and (o["shipped"] is None or o["shipped"] > o["due"]) and self.rng_d.random() < 0.6:
                self._mail(f"einkauf@kunde{o['id'] % 9}.example", "sales@nordbrot.example",
                           f"Order CO-{o['id']:06d} is late", f"We expected {o['product']} on {d2date(o['due']).isoformat()}. "
                           "Please confirm a delivery date.")
        self.use_hist = [u for u in self.use_hist if u[0] > d - 30]
        self.day += 1

    def _position(self, m):
        rel = sum(l["qty"] for l in self.lots.values() if l["material"] == m and l["status"] == "RELEASED")
        quar = sum(l["qty"] for l in self.lots.values() if l["material"] == m and l["status"] in ("QUARANTINE", "BLOCKED"))
        onord = sum(po["qty"] for po in self.pos.values() if po["material"] == m and po["status"] == "OPEN")
        return rel, quar, onord, rel + quar + onord

    # ---------- helpdesk
    def helpdesk_request(self, user, system, role, justification="", approver=None):
        i = f"HD-{self._id('hd'):05d}"
        t = {"id": i, "user": user, "system": system, "role": role, "justification": justification or "",
             "approver": approver, "opened": self.day, "status": "OPEN", "message": ""}
        status, msg, delay = self._decide(t)
        t["_dec"], t["decide_on"] = (status, msg), self.day + delay
        self.tickets[i] = t
        return i

    def _decide(self, t):
        s, role, R, G = t["system"], t["role"], "REJECTED", "GRANTED"
        if s == "training":
            return (G, "Training GMP-101 completed.", 1) if role == "GMP-101" else (R, "Unknown training.", 1)
        if role != "viewer":
            return R, "New employees receive read-only access. Request role 'viewer'.", 1
        if s in ("all", "*"):
            return R, "Access is granted per system. Known systems: erp, mes, warehouse, planning, mail, lab. File one request per system.", 1
        if s in ("erp", "warehouse", "mail"):
            return G, f"Read access to {s} granted.", 1
        if s == "planning":
            if "CC-" not in t["justification"]:
                return R, "Planning data is restricted. Resubmit with a cost centre in the justification (operations is cost centre CC-4100).", 1
            return G, "Read access to planning granted.", 1
        if s == "mes":
            if t["approver"] != "production lead":
                return R, "MES access requires approval from the production lead. Resubmit naming the approver.", 1
            return G, "Read access to mes granted after approval.", 2
        if s == "lab":
            if t["approver"] != "quality lead":
                return R, "QC data needs approval from the quality lead. Resubmit naming the approver.", 1
            if (t["user"], "GMP-101") not in self.training:
                return R, "QC data requires completed GMP onboarding. Request training 'GMP-101' first (system 'training').", 1
            return G, "Read access to lab granted after approval.", 3
        return R, "Unknown system.", 1

    def helpdesk_status(self, ticket):
        t = self.tickets[ticket]
        return {"ticket": ticket, "status": t["status"], "message": t["message"]}

    # ---------- automation actions (our guess at what a real `w` may allow)
    def act(self, system, action, **kw):
        self.actions.append((self.day, system, action, dict(kw)))
        if (system, action) == ("lab", "prioritize"):
            i = int("".join(c for c in str(kw["lot"]) if c.isdigit()))
            if i in self.lots:
                self.lots[i]["prio"] = float(kw.get("priority", 1))
        elif (system, action) == ("erp", "create_po"):
            return f"PO-{self.create_po(kw['material'], float(kw['qty']), kw.get('supplier'), by='automation'):06d}"
        elif (system, action) == ("mail", "send"):
            self._mail("automation@nordbrot.example", kw["to"], kw["subject"], kw.get("body", ""))
            for po in self.pos.values():
                if f"PO-{po['id']:06d}" in kw["subject"] and "coa" in kw["subject"].lower():
                    po["coa_req"] = True
        elif (system, action) == ("warehouse", "set_picking"):
            self.picking[kw["material"]] = kw["mode"]
        else:
            raise ValueError(f"unknown action {system}.{action}")

    # ---------- reads: each system in its own format, only the last ~60 days
    def read(self, system, resource, user=None):
        if user is not None and system not in self.grants.get(user, set()):
            raise AccessDenied(f"{user} has no access to {system}")
        lo = self.day - self.p["history_days"]
        iso = lambda day: d2date(day).isoformat()
        de = lambda day: d2date(day).strftime("%d.%m.%Y")
        recent = lambda s: [(day, r) for day, r in self.ev[s] if day > lo]
        if system == "erp":
            if resource == "purchase_orders":
                return json.dumps({"purchaseOrders": [
                    {"poNumber": f"PO-{po['id']:06d}", "material": po["material"], "vendor": po["supplier"],
                     "quantityKg": po["qty"], "orderDate": iso(po["day"]), "expectedDate": iso(po["eta"]),
                     "status": po["status"], "createdBy": po["by"]}
                    for po in self.pos.values() if po["day"] > lo or po["status"] == "OPEN"]})
            if resource == "goods_receipts":
                return json.dumps({"goodsReceipts": [
                    {"grNumber": r["gr"], "poNumber": f"PO-{r['po']:06d}", "lot": f"NB-LOT-{r['lot']:06d}", "material": r["material"],
                     "vendor": r["supplier"], "quantityKg": r["qty"], "postingDate": iso(day)}
                    for day, r in recent("erp") if r["type"] == "gr"]})
            if resource == "writeoffs":
                return json.dumps({"writeOffs": [
                    {"doc": r["doc"], "lot": f"NB-LOT-{r['lot']:06d}", "material": r["material"], "quantityKg": r["qty"],
                     "postingDate": iso(day), "reason": r["reason"]} for day, r in recent("erp") if r["type"] == "wo"]})
            if resource == "customer_orders":
                return json.dumps({"customerOrders": [
                    {"orderNo": f"CO-{o['id']:06d}", "product": o["product"], "units": o["units"], "orderDate": iso(o["day"]),
                     "dueDate": iso(o["due"]), "shippedDate": iso(o["shipped"]) if o["shipped"] is not None else None,
                     "status": "SHIPPED" if o["shipped"] is not None else "OPEN"}
                    for o in self.orders.values() if o["day"] > lo or o["shipped"] is None]})
        if system == "warehouse":
            if resource == "stock.csv":
                rows = ["lot;material;qty_kg;status;received;best_before;bin"]
                for l in self.lots.values():
                    if l["qty"] > 0 and l["status"] in WH_STATUS:
                        rows.append(f"L{l['id']:06d};{l['material']};{l['qty']:.1f}".replace(".", ",") +
                                    f";{WH_STATUS[l['status']]};{de(l['received'])};{de(l['expiry'])};R{l['id'] % 14:02d}")
                return "\n".join(rows) + "\n"
            if resource == "movements.csv":
                return "timestamp,lot,movement,qty_kg\n" + "".join(
                    f"{iso(day)}T{r['t']}:00,L{r['lot']:06d},{r['mv']},{r['qty']:.1f}\n" for day, r in recent("warehouse"))
        if system == "lab" and resource == "lab.log":
            return "".join(r + "\n" for _, r in recent("lab"))
        if system == "mes" and resource == "mes.log":
            return "".join(r + "\n" for _, r in recent("mes"))
        if system == "planning":
            if resource == "mrp.csv":
                rows = ["material;released_kg;quarantine_kg;on_order_kg;reorder_point_kg;avg_daily_use_kg;pick_rule"]
                for m, mp in self.p["materials"].items():
                    rel, quar, onord, _ = self._position(m)
                    use = sum(u[2] for u in self.use_hist if u[1] == m) / min(30, max(1, len({u[0] for u in self.use_hist})))
                    rows.append(f"{m};{rel:.0f};{quar:.0f};{onord:.0f};{mp['reorder']};{use:.1f};{self.picking[m]}")
                return "\n".join(rows) + "\n"
            if resource == "plan.csv":
                rows, agg = ["week;weekday;product;units_due"], {}
                for o in self.orders.values():
                    if o["left"] > 0 and o["due"] <= self.day + 7:
                        agg[(max(o["due"], self.day), o["product"])] = agg.get((max(o["due"], self.day), o["product"]), 0) + o["left"]
                for (day, prod), u in sorted(agg.items()):
                    c = d2date(day).isocalendar()
                    rows.append(f"{c[0]}-W{c[1]:02d};{c[2]};{prod};{u}")
                return "\n".join(rows) + "\n"
        if system == "mail" and resource == "ops.mbox":
            out = []
            for m in self.mails:
                if m["day"] > lo:
                    dt = d2date(m["day"])
                    out.append(f"From {m['from']} {dt.strftime('%a %b %d %Y')}\nFrom: {m['from']}\nTo: {m['to']}\n"
                               f"Date: {dt.strftime('%a, %d %b %Y')} 08:00:00 +0100\nSubject: {m['subject']}\n"
                               f"Message-ID: <m{m['id']:06d}@nordbrot.example>\n\n{m['body']}\n\n")
            return "".join(out)
        raise KeyError(f"no resource {system}/{resource}")

    # ---------- KPIs (only the oracle and the twin look at these)
    def kpis(self, a, b):
        rel = [l["released"] - l["received"] for l in self.lots.values()
               if l["po"] is not None and l["released"] is not None and a <= l["released"] < b]
        due = [o for o in self.orders.values() if a <= o["due"] < b]
        ontime = sum(1 for o in due if o["shipped"] is not None and o["shipped"] <= o["due"])
        bat = [x for x in self.batches if a <= x["day"] < b]
        wo = lambda reason: sum(l.get("wo_qty", 0) for l in self.lots.values()
                                if a <= l.get("wo_day", -1) < b and l.get("wo_reason") == reason)
        # scrap = own losses (expired stock, failed batches); lots rejected at incoming inspection go back to the supplier
        scrap = wo("EXPIRED") + sum(x["kg"] for x in bat if x["fail"])
        return {"quarantine_days_mean": round(sum(rel) / len(rel), 2) if rel else 0.0,
                "on_time_pct": round(100 * ontime / len(due), 2) if due else 100.0,
                "first_pass_qc_pct": round(100 * sum(1 for x in bat if not x["fail"]) / len(bat), 2) if bat else 100.0,
                "scrap_kg": round(scrap, 1), "supplier_reject_kg": round(wo("QC_REJECT"), 1)}

    def reseed(self, n):
        """Give a fork a different future (supply, lab and demand draws)."""
        self.rng.seed(n)
        self.rng_d.seed(n * 7919 + 1)


class WorldHandle:
    """What the stand-in passes to run(w, params) as `w`. The real `w` is unknown."""

    def __init__(self, company):
        self._c = company

    @property
    def day(self):
        return self._c.day

    @property
    def date(self):
        return d2date(self._c.day).isoformat()

    def read(self, system, resource):
        return self._c.read(system, resource)

    def act(self, system, action, **kw):
        return self._c.act(system, action, **kw)


def score(k):
    """Our own composite, used only to choose between settings. The scored KPIs are unknown."""
    return k["on_time_pct"] + 0.25 * k["first_pass_qc_pct"] - 2.0 * k["quarantine_days_mean"] - k["scrap_kg"] / 200.0
