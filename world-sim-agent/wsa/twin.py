"""Pocket oracle: the agent's own model of the company, built from memory, forked
with and without the automation before the real oracle is asked.

LIMITATION, stated plainly: the twin reuses the stand-in's engine code with
parameters learned from memory. Against the stand-in that makes the twin's
structure correct by construction; only its parameters are learned. Against the
real World-Sim the structure itself would have to be modelled from the process
map, and that has not been done.
"""
import copy

from wsa.knowledge import twin_params
from wsa.standin.company import Company, WorldHandle, score

KPIS = ("quarantine_days_mean", "on_time_pct", "first_pass_qc_pct", "scrap_kg")


def evaluate(K, run_fn, run_params, start_day, horizon=180, seeds=(11, 12, 13, 14, 15, 16), warm=60):
    P = twin_params(K)
    base_k, auto_k = [], []
    for seed in seeds:
        c = Company(P, seed, start_day - warm)
        for _ in range(warm):
            c.step()
        b = copy.deepcopy(c)
        for _ in range(horizon):
            b.step()
        w = WorldHandle(c)
        for _ in range(horizon):
            run_fn(w, run_params)
            c.step()
        base_k.append(b.kpis(start_day, start_day + horizon))
        auto_k.append(c.kpis(start_day, start_day + horizon))
    mean = lambda ks: {k: round(sum(x[k] for x in ks) / len(ks), 2) for k in KPIS}
    b, a = mean(base_k), mean(auto_k)
    return {"baseline": b, "automation": a, "delta": {k: round(a[k] - b[k], 2) for k in KPIS},
            "score_delta": round(score(a) - score(b), 2)}


def choose(K, run_fn, start_day, horizon=180):
    """Pick settings and drop rules that do not help in the twin. Returns (params for run, report)."""
    on = [r for r, v in K["rules"].items() if v]
    report = {"trials": [], "dropped": [], "note": "Pocket oracle: twin with parameters learned from memory."}
    if not K["materials"] or not on:
        report["note"] += " No rule is switched on; nothing to tune."
        return {}, report
    grid = [{"lead_days": l, "cover_factor": c} for l in (10, 21) for c in (0.6, 0.8, 1.0)] if K["rules"]["holiday_prebuild"] else [{}]
    best, best_r = None, None
    for g in grid:
        r = evaluate(K, run_fn, g, start_day, horizon)
        report["trials"].append({"params": g, **r})
        if best_r is None or r["score_delta"] > best_r["score_delta"]:
            best, best_r = g, r
    rules = {}
    for rule in on:
        if rule == "mail_trigger":
            continue
        r = evaluate(K, run_fn, {**best, "rules": {**rules, rule: False}}, start_day, horizon)
        report["trials"].append({"params": {**best, "without": rule}, **r})
        if r["score_delta"] >= best_r["score_delta"] - 0.5:  # a rule must earn its place
            rules[rule] = False
            report["dropped"].append(rule)
            best_r = r
    report["predicted"] = best_r
    return ({**best, "rules": rules} if rules else dict(best)), report
