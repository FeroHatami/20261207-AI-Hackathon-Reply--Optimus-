"""Process map, generated from memory only (never from the raw archive).

Activities and the arrows between them come from the directly-follows counts
stored in the 10-day pattern records. Cross-system claims come from the
hypothesis ledger, each with its test history and the age of its evidence.
"""
import re
from collections import defaultdict

from wsa.parsers import FORMATS

RETENTION = 60


def build(memory, K, now, label):
    B = [r["data"] for r in memory.recall("bucket")]
    acts, dfg = defaultdict(int), defaultdict(lambda: [0, 0])
    templates = {}
    for b in B:
        for a, n in b["acts"].items():
            acts[a] += n
        for k, (n, d) in b["dfg"].items():
            dfg[k][0] += n
            dfg[k][1] += d
        templates.update(b["templates"])
    flows = []
    for k, (n, d) in dfg.items():
        a, c = k.split(">")
        if n >= 3 and n >= 0.05 * min(acts[a], acts[c]):
            flows.append({"from": a, "to": c, "n": n, "mean_days": round(d / n, 1), "cross_system": a.split(":")[0] != c.split(":")[0]})
    flows.sort(key=lambda f: -f["n"])
    grants = {r["data"]["system"]: r for r in memory.recall("access_grant")}
    rules = memory.recall("access_rule")
    seen = sorted({a.split(":")[0] for a in acts} | {s for b in B for s in b["sources"]} |
                  {r["data"]["system"] for r in memory.recall("system")})
    systems = [{"id": s, "format": FORMATS.get(s, "unknown"), "access": grants[s]["text"] if s in grants else "not recorded in memory",
                "activities": {a.split(":")[1]: n for a, n in sorted(acts.items()) if a.startswith(s + ":")}} for s in seen]
    claims = []
    for r in memory.recall("hypothesis"):
        h = r["data"]
        claims.append({"id": h["id"], "kind": h["kind"], "statement": h["statement"], "status": h["status"],
                       "proposed_day": h["proposed_day"], "tests": h.get("tests", []), "evidence_days": h["evidence"],
                       "older_than_system_history": h["evidence"][0] < now - RETENTION})
    return {"label": label, "generated_day": now, "memory_on": K["memory_on"], "evidence_days": K["evidence_days"],
            "pattern_records": len(B), "systems": systems, "flows": flows, "claims": claims,
            "access_rules": [{"system": r["data"]["system"], "day": r["data"]["day"], "rule": r["data"]["message"], "fix": r["data"]["fix"]} for r in rules],
            "mail_meanings": [{"subject": t, **v} for t, v in sorted(templates.items())],
            "slow_lab_windows": K["lab"]["windows"], "lab": {k: v for k, v in K["lab"].items() if k != "windows"},
            "materials": K["materials"], "suppliers": K["suppliers"], "products": K["products"],
            "coverage_gaps": [r["text"] for r in memory.recall("coverage_gap")]}


def _nid(a):
    return re.sub(r"\W", "_", a)


def mermaid(pm, max_edges=40):
    out = ["flowchart LR"]
    used = {x for f in pm["flows"][:max_edges] for x in (f["from"], f["to"])}
    for s in pm["systems"]:
        nodes = [a for a in used if a.startswith(s["id"] + ":")]
        if nodes:
            out.append(f"  subgraph {s['id'].upper()}")
            out += [f"    {_nid(a)}[\"{a.split(':')[1].replace('_', ' ')}\"]" for a in sorted(nodes)]
            out.append("  end")
    for f in pm["flows"][:max_edges]:
        arrow = "==>" if f["cross_system"] else "-->"
        out.append(f"  {_nid(f['from'])} {arrow}|\"{f['n']}x, {f['mean_days']} d\"| {_nid(f['to'])}")
    return "\n".join(out)


def markdown(pm):
    L = [f"# Process map", "", f"**{pm['label']}**", "",
         f"Generated on simulated day {pm['generated_day']} from the agent's memory ({pm['pattern_records']} pattern records, "
         f"evidence from days {pm['evidence_days']}). Memory: {'on' if pm['memory_on'] else 'OFF'}.", "",
         "## Flow across systems", "", "Thick arrows cross a system boundary. Labels: how often the step was seen, mean days between.", "",
         "```mermaid", mermaid(pm), "```", "", "## Systems and how access is obtained", "",
         "| System | Format | Access |", "|---|---|---|"]
    L += [f"| {s['id']} | {s['format']} | {s['access']} |" for s in pm["systems"]]
    L += ["", "### Helpdesk rules learned from rejections", ""]
    L += [f"- Day {r['day']}, {r['system']}: \"{r['rule']}\" Fix: {r['fix']}." for r in pm["access_rules"]] or ["- none in memory"]
    L += ["", "## What connects the systems (tested claims)", "",
          "| Status | Claim | Tests passed | Evidence days | Older than the systems remember |", "|---|---|---|---|---|"]
    for c in pm["claims"]:
        L.append(f"| {c['status']} | {c['statement']} | {sum(t['ok'] for t in c['tests'])} of {len(c['tests'])} | "
                 f"{c['evidence_days'][0]}-{c['evidence_days'][1]} | {'yes' if c['older_than_system_history'] else 'no'} |")
    if not pm["claims"]:
        L.append("| - | no claims in memory | - | - | - |")
    L += ["", "## Slow lab periods (day of year)", ""]
    L += [f"- Day of year {w['doy_from']} to {w['doy_to']} (from {w['source']}); seen on days {w['seen']}." for w in pm["slow_lab_windows"]] or ["- none known"]
    lab = pm["lab"]
    L += ["", f"Lab: up to {lab['cap_normal']:g} tests a day normally, {lab['cap_slow']} a day in slow periods; quarantine "
              f"{lab['quarantine_days_mean']} days on average, {lab['quarantine_days_slow']} days in and just after slow periods.", "",
          "## Suppliers", "", "| Supplier | Deliveries | Without CoA | Lead time (days) |", "|---|---|---|---|"]
    L += [f"| {s} | {v['gr']} | {v['blocks']} ({v['coa_miss']:.0%}) | {v['lead']} |" for s, v in pm["suppliers"].items()]
    L += ["", "## Materials", "", "| Material | Shelf life (days) | Use per day (kg) | Expired (kg) | Suppliers |", "|---|---|---|---|---|"]
    L += [f"| {m} | {v['shelf']} | {v['use']} | {v['expired_kg']} | {', '.join(v['suppliers'])} |" for m, v in pm["materials"].items()]
    L += ["", "## What mails mean", ""]
    L += [f"- \"{m['subject']}\" from {m['from']}: {m['cls']}" for m in pm["mail_meanings"]]
    if pm["coverage_gaps"]:
        L += ["", "## Gaps in observation", ""] + [f"- {g}" for g in pm["coverage_gaps"]]
    return "\n".join(L) + "\n"
