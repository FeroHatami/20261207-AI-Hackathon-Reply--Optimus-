"""End-to-end pipeline against the STAND-IN company, and the memory comparison.

    python3 -m wsa.pipeline            # both runs (memory on, memory off), 900 simulated days
    python3 -m wsa.pipeline --days 400

Everything written to out/ is a STAND-IN result. Nothing here has been run
against the real a4sx World-Sim.
"""
import argparse
import json
import os
import time

from wsa import automation, knowledge, processmap, twin
from wsa.adapters import StandinAdapter
from wsa.agent import Agent
from wsa.archive import Archive
from wsa.hypotheses import Ledger
from wsa.memory import LocalMemory
from wsa.standin import oracle
from wsa.standin.company import Company

LABEL = "STAND-IN run: produced against a company we wrote ourselves, not the a4sx World-Sim"
ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")


def deliver(agent, now, memory_on, horizon=180, label=LABEL):
    """From memory to the two deliverables: knowledge -> run(w, params) tuned and pruned in the
    pocket oracle -> preflight -> process map. Used by the stand-in pipeline and by the live runner."""
    hyps = Ledger(agent.memory).all()
    K = knowledge.build(agent.memory, now, memory_on)
    src = automation.render(K, hyps, label)
    run_fn = automation.load(src)
    run_params, twin_report = twin.choose(K, run_fn, now, horizon)
    if run_params:  # write the chosen settings into the function so it needs no params
        K["tun"].update({k: v for k, v in run_params.items() if k != "rules"})
        K["rules"].update(run_params.get("rules", {}))
        src = automation.render(K, hyps, label)
        run_fn = automation.load(src)
    pre = automation.preflight(src)
    pm = processmap.build(agent.memory, K, now, label)
    return {"hypotheses": hyps, "knowledge": K, "source": src, "run": run_fn, "twin": twin_report, "preflight": pre, "map": pm}


def write_deliverables(d, D):
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "automation.py"), "w") as f:
        f.write(D["source"])
    with open(os.path.join(d, "process_map.json"), "w") as f:
        json.dump(D["map"], f, indent=1)
    with open(os.path.join(d, "process_map.md"), "w") as f:
        f.write(processmap.markdown(D["map"]))


def run_once(memory_on, days=900, seed=7, horizon=180, out=ROOT):
    name = "memory_on" if memory_on else "memory_off"
    d = os.path.join(out, name)
    os.makedirs(d, exist_ok=True)
    for f in ("archive.sqlite", "memory.sqlite"):
        if os.path.exists(os.path.join(d, f)):
            os.remove(os.path.join(d, f))
    t0 = time.time()
    company = Company(seed=seed)
    kpi_trace = []
    adapter = StandinAdapter(company, on_day=lambda c: kpi_trace.append([c.day, c.kpis(c.day - 30, c.day)]) if c.day % 30 == 0 and c.day else None)
    agent = Agent(adapter, LocalMemory(os.path.join(d, "memory.sqlite")), Archive(os.path.join(d, "archive.sqlite")), memory_on)
    agent.observe(days)
    now = adapter.now()
    D = deliver(agent, now, memory_on, horizon)
    hyps, K, run_fn, twin_report, pm = D["hypotheses"], D["knowledge"], D["run"], D["twin"], D["map"]
    orc = oracle.fork_eval(company, run_fn, None, horizon)
    res = {"label": LABEL, "memory_on": memory_on, "memory_backend": agent.memory.backend, "observed_days": now,
           "seconds": round(time.time() - t0, 1), "archive": agent.archive.stats(), "memory_records": agent.memory.count(),
           "access_log": agent.access.log, "hypotheses": hyps, "knowledge": K, "twin": twin_report, "preflight": D["preflight"],
           "oracle_standin": orc, "map_score_standin": oracle.score_map(pm), "timeline": agent.timeline, "kpi_trace": kpi_trace}
    write_deliverables(d, D)
    with open(os.path.join(d, "result.json"), "w") as f:
        json.dump(res, f, indent=1)
    return res


def compare(days=900, seed=7, horizon=180, out=ROOT):
    on, off = run_once(True, days, seed, horizon, out), run_once(False, days, seed, horizon, out)
    row = lambda r: {"pattern_records": r["memory_records"].get("bucket", 0),
                     "hypotheses_confirmed": sum(h["status"] == "confirmed" for h in r["hypotheses"]),
                     "rules_on": [k for k, v in r["knowledge"]["rules"].items() if v],
                     "preflight_ok": r["preflight"]["ok"],
                     "map_items_found": f"{r['map_score_standin']['found']} of {r['map_score_standin']['of']}",
                     "oracle_mean_delta": r["oracle_standin"]["mean_delta"],
                     "oracle_std_error": r["oracle_standin"]["std_error"],
                     "oracle_forks_better": f"{r['oracle_standin']['forks_better']} of {r['oracle_standin']['forks']}",
                     "oracle_mean_score_delta": r["oracle_standin"]["mean_score_delta"],
                     "oracle_worst_score_delta": r["oracle_standin"]["worst_score_delta"],
                     "twin_predicted_delta": r["twin"].get("predicted", {}).get("delta")}
    cmp_ = {"label": LABEL, "observed_days": days, "fork_horizon_days": horizon, "with_memory": row(on), "without_memory": row(off)}
    with open(os.path.join(out, "comparison.json"), "w") as f:
        json.dump(cmp_, f, indent=1)
    return cmp_


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=900)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--horizon", type=int, default=180)
    a = ap.parse_args()
    print(json.dumps(compare(a.days, a.seed, a.horizon), indent=1))
    from wsa import report
    print("report:", report.build())
