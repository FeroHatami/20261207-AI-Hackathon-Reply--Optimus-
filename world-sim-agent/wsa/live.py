"""Live runner: the loop to run on the day, for the whole simulation.

    python3 -m wsa.live --standin --days 900 --every 90      # demo against the STAND-IN (fast clock)

It observes continuously and, every `--every` simulated days, writes the current
deliverables to out/live/: automation.py, process_map.md/json and status.json.
So there is always something to hand in, and "have we observed enough?" can be
answered from status.json (which claims are confirmed, which rules are on, what
the pocket oracle predicts, whether the preflight passes).

It is crash-safe: archive and memory are committed every cycle and the agent's
own bookkeeping is stored with them. Start it again with the same --out and it
continues; only the simulated days that passed while it was down and that are
older than the systems' 60 days are lost, and those are recorded as gaps.

Against the real World-Sim: pass an implemented RealWorldSimAdapter to live()
(wsa/adapters.py). That adapter does not exist yet, so `--standin` is the only
mode that runs today, and everything it writes is a STAND-IN result.
"""
import argparse
import json
import os

from wsa import pipeline
from wsa.agent import Agent
from wsa.archive import Archive
from wsa.memory import LocalMemory


def live(adapter, out, until_day, every=90, memory=None, label=pipeline.LABEL, horizon=180, log=print):
    os.makedirs(out, exist_ok=True)
    agent = Agent(adapter, memory or LocalMemory(os.path.join(out, "memory.sqlite")), Archive(os.path.join(out, "archive.sqlite")), True)
    if agent.resumed_from is not None:
        log(f"resumed: last checkpoint was simulated day {agent.resumed_from}, now day {adapter.now()}")
    history = []
    while adapter.now() < until_day:
        stop = min((adapter.now() // every + 1) * every, until_day)
        agent.observe(stop, final=stop >= until_day)
        now = adapter.now()
        D = pipeline.deliver(agent, now, True, horizon, label)
        pipeline.write_deliverables(out, D)
        st = {"label": label, "day": now, "memory_backend": agent.memory.backend, "resumed_from": agent.resumed_from,
              "systems_readable": agent.access.granted(), "archive": agent.archive.stats(), "memory_records": agent.memory.count(),
              "claims": {h["id"]: h["status"] for h in D["hypotheses"]},
              "rules_on": [r for r, v in D["knowledge"]["rules"].items() if v],
              "twin_predicted_delta": D["twin"].get("predicted", {}).get("delta"), "preflight_ok": D["preflight"]["ok"],
              "coverage_gaps": D["map"]["coverage_gaps"]}
        history.append({k: st[k] for k in ("day", "rules_on", "twin_predicted_delta", "preflight_ok")} |
                       {"confirmed": sum(v == "confirmed" for v in st["claims"].values())})
        st["history"] = history
        with open(os.path.join(out, "status.json"), "w") as f:
            json.dump(st, f, indent=1)
        log(f"day {now}: {history[-1]['confirmed']} confirmed claims, rules on: {', '.join(st['rules_on']) or 'none'}, "
            f"preflight {'ok' if st['preflight_ok'] else 'FAILED'}")
    return agent


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--standin", action="store_true", help="run against the company we wrote ourselves")
    ap.add_argument("--days", type=int, default=900)
    ap.add_argument("--every", type=int, default=90)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--out", default=os.path.join(pipeline.ROOT, "live"))
    a = ap.parse_args()
    if not a.standin:
        raise SystemExit("Only --standin runs today: RealWorldSimAdapter in wsa/adapters.py is not implemented "
                         "(no World-Sim access details yet).")
    from wsa.adapters import StandinAdapter
    from wsa.standin.company import Company
    for f in ("archive.sqlite", "memory.sqlite"):  # the stand-in company itself is not saved, so a demo starts clean
        if os.path.exists(os.path.join(a.out, f)):
            os.remove(os.path.join(a.out, f))
    live(StandinAdapter(Company(seed=a.seed)), a.out, a.days, a.every)
