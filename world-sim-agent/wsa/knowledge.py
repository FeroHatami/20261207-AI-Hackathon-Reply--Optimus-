"""Consolidate memory into one structure. Everything downstream (process map,
pocket oracle, automation) reads this and nothing else, so what the agent can
do is exactly what its memory holds."""
import datetime
from collections import defaultdict

from wsa.hypotheses import slow_buckets

EPOCH = datetime.date(2026, 1, 1)
RETENTION = 60


def doy(day):
    return (EPOCH + datetime.timedelta(days=day)).timetuple().tm_yday


def build(memory, now, memory_on):
    B = sorted((r["data"] for r in memory.recall("bucket")), key=lambda b: b["b"])
    H = [r["data"] for r in memory.recall("hypothesis")]
    conf = lambda kind: [h for h in H if h["kind"] == kind and h["status"] == "confirmed"]
    confirmed_ids = {h["id"] for h in H if h["status"] == "confirmed"}
    slow, cap = slow_buckets(B)
    K = {"generated_day": now, "memory_on": memory_on, "evidence_days": [B[0]["from"], B[-1]["to"] - 1] if B else None,
         "n_buckets": len(B)}

    mat, sup, prod = defaultdict(lambda: defaultdict(float)), defaultdict(lambda: defaultdict(float)), defaultdict(lambda: defaultdict(float))
    rem_min, sup_mat, recipe, recipe_n = {}, defaultdict(set), defaultdict(lambda: defaultdict(float)), defaultdict(int)
    blocks, dues, line = [], [], 0
    for b in B:
        for m, v in b["mat"].items():
            for k, x in v.items():
                mat[m][k] = max(mat[m][k], x) if k == "shelf_max" else x if k == "reorder" else mat[m][k] + x
            mat[m]["buckets"] += 1
        for s, v in b["sup"].items():
            for k in ("gr", "blocks", "lead_sum", "lead_n", "lab_fail"):
                sup[s][k] += v.get(k, 0)
            sup_mat[s].update(v["materials"])
            for m, r in v["rem_min"].items():
                rem_min[(s, m)] = min(rem_min.get((s, m), 999), r)
        for p, v in b["prod"].items():
            for k in ("orders", "units", "due", "late", "batches", "qc_fail"):
                prod[p][k] += v.get(k, 0)
            if v.get("batches"):
                recipe_n[p] += 1
                for m, kg in v["recipe"].items():
                    recipe[p][m] += kg
        if b["block_days"]:
            blocks.append(b["block_days"])
        if b["due_days"]:
            dues.append(b["due_days"])
        line = max(line, b["line_max"])
    days = max(1, len(B) * 10)
    K["materials"] = {m: {"shelf": int(v["shelf_max"]) or 60, "po_qty": round(v["po_qty_sum"] / v["po_n"]) if v["po_n"] else None,
                          "reorder": v.get("reorder") or None, "use": round(v["issue_kg"] / (v["buckets"] * 10), 2),
                          "suppliers": sorted(s for s in sup_mat if m in sup_mat[s]),
                          "expired_kg": round(v["expired_kg"]), "writeoff_kg": round(v["writeoff_kg"])}
                      for m, v in mat.items() if v["issue_kg"] > 0}
    K["suppliers"] = {s: {"lead": round(v["lead_sum"] / v["lead_n"]) if v["lead_n"] else 3, "gr": int(v["gr"]), "blocks": int(v["blocks"]),
                          "coa_miss": round(v["blocks"] / v["gr"], 3) if v["gr"] else 0.0,
                          "age_max": max([K["materials"][m]["shelf"] - r for (s2, m), r in rem_min.items()
                                          if s2 == s and m in K["materials"]] or [0])}
                      for s, v in sup.items()}
    K["products"] = {p: {"recipe": {m: round(kg / recipe_n[p], 1) for m, kg in recipe[p].items()},
                         "demand": round(v["orders"] / days, 3), "units_max": max(1, round(2 * v["units"] / v["orders"] - 1)) if v["orders"] else 1,
                         "due": int(v["due"]), "late": int(v["late"]), "batches": int(v["batches"]), "qc_fail": int(v["qc_fail"])}
                     for p, v in prod.items() if recipe_n[p]}
    tests, fails = sum(b["lab"]["tests"] for b in B), sum(b["lab"]["fail"] for b in B)
    sb = [b for b in B if b["b"] in slow]
    qn = sum(v["n"] for b in B for v in b["quar"].values())
    K["lab"] = {"cap_normal": float(cap or 1), "cap_slow": round(sum(b["lab"]["tests"] for b in sb) / (10 * len(sb)), 2) if sb else None,
                "pass_rate": round(1 - fails / tests, 3) if tests else 0.97,
                "quarantine_days_mean": round(sum(v["sum"] for b in B for v in b["quar"].values()) / qn, 2) if qn else None,
                "quarantine_days_slow": None, "windows": []}
    sq = sum(v["n"] for b in B if b["b"] in slow or b["b"] - 1 in slow for v in b["quar"].values())
    if sq:
        K["lab"]["quarantine_days_slow"] = round(sum(v["sum"] for b in B if b["b"] in slow or b["b"] - 1 in slow for v in b["quar"].values()) / sq, 2)

    # yearly slow windows: confirmed season hypotheses, refined by HR notices if their meaning is confirmed
    notices = sorted({tuple(x[:2]) for b in B for x in b["notices"]}) if "mail_lab_staffing" in confirmed_ids else []
    for h in conf("lab_season"):
        f, t = h["episodes"][-1]
        src = "slices with a backed-up, slow lab"
        hit = [n for n in notices if n[0] <= t and n[1] >= f - 15]
        if hit:
            f, t = hit[-1]
            src = "dates in the HR staffing mail, checked against the slow lab slices"
        else:
            f -= 10  # detection lags the true start
        K["lab"]["windows"].append({"doy_from": doy(f), "doy_to": doy(f) + (t - f), "source": src, "hypothesis": h["id"],
                                    "seen": h["episodes"]})
    if "mail_lab_staffing" in confirmed_ids:  # yearly HR notices cover periods the queue statistics missed
        for h in conf("notice_season"):
            f, t = h["episodes"][-1]
            if not any(w["doy_from"] <= doy(f) + (t - f) and w["doy_to"] >= doy(f) for w in K["lab"]["windows"]):
                K["lab"]["windows"].append({"doy_from": doy(f), "doy_to": doy(f) + (t - f), "hypothesis": h["id"], "seen": h["episodes"],
                                            "source": "HR staffing mail that came back a year later (its meaning is a confirmed claim)"})
    K["block_days"] = [min(x[0] for x in blocks), max(x[1] for x in blocks)] if blocks else [5, 5]
    K["due_days"] = [min(x[0] for x in dues), max(x[1] for x in dues)] if dues else [2, 5]
    K["line_cap"] = line or 10
    q = {k: sum(b["qc"][k] for b in B) for k in ("near_n", "near_fail", "far_n", "far_fail")}
    K["qc"] = dict(q, fail_base=round(q["far_fail"] / q["far_n"], 3) if q["far_n"] else 0.03,
                   fail_near=round(q["near_fail"] / q["near_n"], 3) if q["near_n"] else None)
    K["risky_suppliers"] = sorted(h["supplier"] for h in conf("supplier_coa"))
    K["confirmed"] = sorted(confirmed_ids)
    K["rules"] = {"coa_prechase": bool(K["risky_suppliers"]),
                  "lab_priority": "link_wait_quarantine" in confirmed_ids or bool(conf("lab_season")),
                  "holiday_prebuild": bool(K["lab"]["windows"]),
                  "mail_trigger": "mail_lab_staffing" in confirmed_ids,
                  "fefo": "qc_near_expiry" in confirmed_ids}
    K["tun"] = {"lead_days": 14, "cover_factor": 1.0, "prio_cover_days": 5}
    K["beyond_retention"] = bool(B) and B[0]["from"] < now - RETENTION
    return K


def twin_params(K):
    """Parameters for the pocket oracle, in the engine's schema, from knowledge only."""
    mats = {m: {"shelf": v["shelf"], "po_qty": v["po_qty"] or round(v["use"] * 4), "reorder": v["reorder"] or round(v["use"] * 6),
                "suppliers": v["suppliers"] or ["UNKNOWN"]} for m, v in K["materials"].items()}
    sups = {s: {"lead": v["lead"], "coa_miss": v["coa_miss"], "age_max": v["age_max"]} for s, v in K["suppliers"].items()}
    sups.setdefault("UNKNOWN", {"lead": 3, "coa_miss": 0.05, "age_max": 5})
    lab = K["lab"]
    return {"materials": mats, "suppliers": sups,
            "products": {p: {"recipe": {m: q for m, q in v["recipe"].items() if m in mats}, "demand": v["demand"], "units_max": v["units_max"]}
                         for p, v in K["products"].items()},
            "lab": {"cap_normal": lab["cap_normal"], "cap_slow": lab["cap_slow"] or lab["cap_normal"],
                    "windows": [(w["doy_from"], w["doy_to"]) for w in lab["windows"]], "pass_rate": lab["pass_rate"]},
            "coa_block_days": tuple(K["block_days"]), "qc_fail_base": K["qc"]["fail_base"],
            "qc_fail_near": K["qc"]["fail_near"] if K["qc"]["fail_near"] is not None else K["qc"]["fail_base"],
            "near_days": 3, "line_cap": K["line_cap"], "due_days": tuple(K["due_days"]), "history_days": 60}
