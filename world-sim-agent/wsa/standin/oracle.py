"""STAND-IN oracle. NOT the World-Sim evaluation oracle.

Forks the stand-in company, runs it with and without the automation, and
reports KPI deltas. The 'receipt' is signed with a local key only so the file
shape resembles what the brief describes; it proves nothing to a jury.
Also scores a process map against the stand-in's true mechanics.
"""
import copy
import hashlib
import hmac
import json
import statistics

from wsa.standin.company import TRUE_PARAMS, WorldHandle, score

KPIS = ("quarantine_days_mean", "on_time_pct", "first_pass_qc_pct", "scrap_kg")
BETTER = {"quarantine_days_mean": -1, "on_time_pct": 1, "first_pass_qc_pct": 1, "scrap_kg": -1}


def fork_eval(company, run_fn, run_params=None, horizon=180, reseeds=(None,) + tuple(range(101, 112))):
    start, runs, errors = company.day, [], 0
    for rs in reseeds:
        base, auto = copy.deepcopy(company), copy.deepcopy(company)
        if rs is not None:
            base.reseed(rs)
            auto.reseed(rs)
        w, n_act = WorldHandle(auto), 0
        for _ in range(horizon):
            base.step()
            try:
                out = run_fn(w, run_params)
                n_act += len((out or {}).get("actions", []))
            except Exception:
                errors += 1
            auto.step()
        kb, ka = base.kpis(start, start + horizon), auto.kpis(start, start + horizon)
        runs.append({"fork": "same random stream" if rs is None else f"reseeded {rs}", "baseline": kb, "automation": ka,
                     "delta": {k: round(ka[k] - kb[k], 2) for k in KPIS}, "score_delta": round(score(ka) - score(kb), 2),
                     "actions": n_act})
    mean = {k: round(sum(r["delta"][k] for r in runs) / len(runs), 2) for k in KPIS}
    se = {k: round(statistics.stdev([r["delta"][k] for r in runs]) / len(runs) ** 0.5, 2) for k in KPIS} if len(runs) > 1 else None
    res = {"label": "STAND-IN ORACLE - not a World-Sim result", "forks": len(runs), "std_error": se,
           "forks_better": sum(r["score_delta"] > 0 for r in runs), "fork_day": start, "horizon_days": horizon, "runs": runs,
           "mean_delta": mean, "mean_score_delta": round(sum(r["score_delta"] for r in runs) / len(runs), 2),
           "worst_score_delta": min(r["score_delta"] for r in runs), "run_errors": errors,
           "improved": {k: mean[k] * BETTER[k] > 0 for k in KPIS}}
    res["receipt"] = {"signed_with": "local stand-in key (no evidential value)",
                      "hmac_sha256": hmac.new(b"standin", json.dumps(res, sort_keys=True).encode(), hashlib.sha256).hexdigest()}
    return res


def score_map(pm):
    """Compare a process map with what is true in the stand-in (we know, because we wrote it)."""
    text = json.dumps(pm).lower()
    edges = {(e["from"], e["to"]) for e in pm.get("flows", [])}
    claims = {c["id"]: c for c in pm.get("claims", [])}
    ok = lambda i: claims.get(i, {}).get("status") == "confirmed"
    wins = pm.get("slow_lab_windows", [])
    hit = lambda a, b: any(w["doy_from"] <= b and w["doy_to"] >= a or w["doy_from"] <= b + 365 and w["doy_to"] >= a + 365 for w in wins)
    checks = [
        ("all six systems appear", all(s in {x["id"] for x in pm.get("systems", [])} for s in ("erp", "mes", "warehouse", "planning", "mail", "lab"))),
        ("flow: goods receipt -> lab sample -> lab result -> warehouse release", ("lab:sample_received", "lab:result_pass") in edges and ("lab:result_pass", "warehouse:release") in edges),
        ("flow: purchase order -> goods receipt", ("erp:purchase_order", "erp:goods_receipt") in edges),
        ("flow: CoA block -> supplier chase mail -> CoA received", ("lab:coa_block", "mail:coa_chase") in edges or ("lab:coa_block", "warehouse:block") in edges),
        ("flow: customer order -> batch -> shipment", any(a == "erp:customer_order" for a, _ in edges) and any(b == "erp:shipment" for _, b in edges)),
        ("link: production waits while material sits in quarantine", ok("link_wait_quarantine")),
        ("link: late orders come from material waits", ok("link_late_wait")),
        ("link: complaint mails follow late shipments", ok("link_complaint_late")),
        ("pattern: summer lab slowdown (day-of-year 196-226)", hit(196, 226)),
        ("pattern: year-end lab slowdown (day-of-year 354-371)", hit(354, 371)),
        ("pattern: HR mail announces the slowdown", ok("mail_lab_staffing")),
        ("pattern: KORNHAUS often delivers without CoA", ok("supplier_coa_KORNHAUS")),
        ("pattern: near-expiry material causes failed batches", ok("qc_near_expiry")),
        ("access: lab needs quality lead approval", "quality lead" in text),
        ("access: lab needs GMP-101 training first", "gmp-101" in text),
        ("access: MES needs production lead approval", "production lead" in text),
        ("access: planning needs a cost centre", "cost centre" in text),
        ("material: yeast (HEFE) shelf life about 21 days", abs(pm.get("materials", {}).get("HEFE", {}).get("shelf", 0) - TRUE_PARAMS["materials"]["HEFE"]["shelf"]) <= 3),
    ]
    return {"label": "STAND-IN map score - not the jury's score", "found": sum(1 for _, v in checks if v), "of": len(checks),
            "checks": [{"item": k, "found": bool(v)} for k, v in checks]}
