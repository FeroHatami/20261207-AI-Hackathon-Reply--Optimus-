"""Report page: one HTML file drawn from the pipeline's real output files.

    python3 -m wsa.report        # reads out/, writes out/report.html

It shows nothing that is not in out/. Every figure on it is a STAND-IN figure
and the page says so at the top.
"""
import html
import json
import os

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")
EPOCH_DOY = 1  # simulated day 0 is 1 January

CSS = """
.viz-root{color-scheme:light;--surface:#ffffff;--page:#f6f6f4;--text:#191919;--text2:#666666;--grid:#e4e4e0;--band:#ececea;
--s1:#2a78d6;--s2:#eb6834;--good:#0a7d2c;--warn:#a15c00;--line:#d9d9d4}
@media (prefers-color-scheme: dark){:root:where(:not([data-theme="light"])) .viz-root{color-scheme:dark;--surface:#191919;--page:#101010;
--text:#efefef;--text2:#9c9c9c;--grid:#2c2c2c;--band:#262626;--s1:#338ced;--s2:#e76624;--good:#3fbf5f;--warn:#e0a040;--line:#333333}}
*{box-sizing:border-box}body{margin:0}
.viz-root{background:var(--page);color:var(--text);font:15px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;padding:28px}
.wrap{max-width:1120px;margin:0 auto}h1{font-size:26px;margin:0 0 4px}h2{font-size:18px;margin:0 0 4px}
.sub{color:var(--text2);margin:0 0 14px}.banner{border:2px solid var(--warn);border-radius:8px;padding:10px 14px;margin:14px 0 22px;background:var(--surface)}
.banner b{color:var(--warn)}.card{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:18px 20px;margin:0 0 18px}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}.tile{border:1px solid var(--line);border-radius:8px;padding:12px}
.tile .k{color:var(--text2);font-size:13px}.tile .v{font-size:26px;font-weight:650;line-height:1.2}.tile .o{color:var(--text2);font-size:13px}
table{border-collapse:collapse;width:100%;font-size:14px}th,td{text-align:left;padding:6px 8px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--text2);font-weight:600}td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}
.ok{color:var(--good);font-weight:600}.no{color:var(--text2)}svg{display:block;width:100%;height:auto}svg text{fill:var(--text2);font-size:12px}
.legend{display:flex;gap:18px;font-size:13px;color:var(--text2);margin:4px 0 6px}.sw{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:6px}
#tip{position:fixed;pointer-events:none;background:var(--surface);color:var(--text);border:1px solid var(--line);border-radius:6px;padding:6px 9px;
font-size:13px;box-shadow:0 2px 8px rgba(0,0,0,.15);display:none;max-width:320px;z-index:9}
details summary{cursor:pointer;color:var(--text2)}pre{overflow:auto;background:var(--page);padding:12px;border-radius:8px;font-size:12.5px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:18px}@media(max-width:900px){.grid{grid-template-columns:repeat(2,1fr)}.two{grid-template-columns:1fr}}
"""

JS = """
const tip=document.getElementById('tip');
document.querySelectorAll('[data-tip]').forEach(e=>{
 e.addEventListener('mousemove',ev=>{tip.style.display='block';tip.innerHTML=e.dataset.tip;
  tip.style.left=Math.min(ev.clientX+14,innerWidth-340)+'px';tip.style.top=(ev.clientY+14)+'px';});
 e.addEventListener('mouseleave',()=>tip.style.display='none');});
"""

E = html.escape


def _load(name):
    with open(os.path.join(ROOT, name)) as f:
        return json.load(f)


def _slow_days(windows, last):
    out = []
    for w in windows:
        for year in range(0, last // 365 + 2):
            a = year * 365 + w["doy_from"] - EPOCH_DOY
            out.append((a, a + w["doy_to"] - w["doy_from"]))
    return [(a, b) for a, b in out if a < last]


def chart_trace(trace, windows):
    W, H, L, R, T, B = 1060, 250, 44, 14, 12, 30
    last = trace[-1][0]
    x = lambda d: L + (W - L - R) * d / last
    y = lambda v: T + (H - T - B) * (1 - v / 100)
    s = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="On-time delivery per 30 days during observation">']
    for a, b in _slow_days(windows, last):
        s.append(f'<rect x="{x(a):.1f}" y="{T}" width="{x(min(b, last)) - x(a):.1f}" height="{H - T - B}" fill="var(--band)" '
                 f'data-tip="Slow lab period the agent learned: day {a} to {b}"/>')
    for v in (0, 25, 50, 75, 100):
        s.append(f'<line x1="{L}" x2="{W - R}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="var(--grid)"/><text x="{L - 8}" y="{y(v) + 4:.1f}" text-anchor="end">{v}%</text>')
    for d in range(0, last + 1, 100):
        s.append(f'<text x="{x(d):.1f}" y="{H - 8}" text-anchor="middle">day {d}</text>')
    pts = " ".join(f"{x(d):.1f},{y(k['on_time_pct']):.1f}" for d, k in trace)
    s.append(f'<polyline points="{pts}" fill="none" stroke="var(--s1)" stroke-width="2" stroke-linejoin="round"/>')
    for d, k in trace:
        s.append(f'<circle cx="{x(d):.1f}" cy="{y(k["on_time_pct"]):.1f}" r="9" fill="transparent" '
                 f'data-tip="Days {d - 30} to {d}<br><b>{k["on_time_pct"]}%</b> on time<br>{k["quarantine_days_mean"]} days in quarantine"/>'
                 f'<circle cx="{x(d):.1f}" cy="{y(k["on_time_pct"]):.1f}" r="2.5" fill="var(--s1)" pointer-events="none"/>')
    return "".join(s) + "</svg>"


def chart_forks(runs):
    W, rowh, L, R, T = 1060, 26, 150, 60, 8
    H = T + rowh * len(runs) + 30
    x = lambda v: L + (W - L - R) * v / 100
    s = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="On-time delivery per fork, without and with the automation">']
    for v in (0, 25, 50, 75, 100):
        s.append(f'<line x1="{x(v):.1f}" x2="{x(v):.1f}" y1="{T}" y2="{H - 26}" stroke="var(--grid)"/><text x="{x(v):.1f}" y="{H - 8}" text-anchor="middle">{v}%</text>')
    for i, r in enumerate(runs):
        cy = T + rowh * i + rowh / 2
        b, a = r["baseline"]["on_time_pct"], r["automation"]["on_time_pct"]
        tip = f'{E(r["fork"])}<br>without: <b>{b}%</b> on time<br>with: <b>{a}%</b> on time<br>scrap {r["baseline"]["scrap_kg"]:.0f} → {r["automation"]["scrap_kg"]:.0f} kg'
        s.append(f'<text x="{L - 10}" y="{cy + 4:.1f}" text-anchor="end">{E(r["fork"])}</text>'
                 f'<line x1="{x(b):.1f}" x2="{x(a):.1f}" y1="{cy}" y2="{cy}" stroke="var(--line)" stroke-width="2"/>'
                 f'<circle cx="{x(b):.1f}" cy="{cy}" r="5" fill="var(--s1)" stroke="var(--surface)" stroke-width="2"/>'
                 f'<circle cx="{x(a):.1f}" cy="{cy}" r="5" fill="var(--s2)" stroke="var(--surface)" stroke-width="2"/>'
                 f'<text x="{x(max(a, b)) + 10:.1f}" y="{cy + 4:.1f}">{a - b:+.1f}</text>'
                 f'<rect x="{L}" y="{cy - rowh / 2}" width="{W - L - R}" height="{rowh}" fill="transparent" data-tip="{E(tip)}"/>')
    return "".join(s) + "</svg>"


def chart_learning(timeline):
    W, H, L, R, T, B = 520, 200, 34, 12, 10, 28
    pts = [(t["day"], sum(v == "confirmed" for v in t["hyp"].values()), len(t["hyp"])) for t in timeline]
    last, top = pts[-1][0], max(2, max(p[2] for p in pts))
    x = lambda d: L + (W - L - R) * d / last
    y = lambda v: T + (H - T - B) * (1 - v / top)
    s = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Claims proposed and confirmed over time">']
    for v in range(0, top + 1, 2):
        s.append(f'<line x1="{L}" x2="{W - R}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="var(--grid)"/><text x="{L - 8}" y="{y(v) + 4:.1f}" text-anchor="end">{v}</text>')
    for d in range(0, last + 1, 300):
        s.append(f'<text x="{x(d):.1f}" y="{H - 8}" text-anchor="middle">day {d}</text>')
    for idx, col in ((2, "var(--s1)"), (1, "var(--s2)")):
        path, prev = [], None
        for p in pts:
            if prev is not None:
                path.append(f"{x(p[0]):.1f},{y(prev):.1f}")
            path.append(f"{x(p[0]):.1f},{y(p[idx]):.1f}")
            prev = p[idx]
        s.append(f'<polyline points="{" ".join(path)}" fill="none" stroke="{col}" stroke-width="2"/>')
    return "".join(s) + "</svg>"


def chart_map(pm, max_edges=26):
    flows = [f for f in pm["flows"] if f["from"] != f["to"]][:max_edges]
    order = [s for s in ("erp", "warehouse", "lab", "mes", "mail", "planning") if any(x["id"] == s for x in pm["systems"])]
    nodes = {}
    for f in flows:
        for a in (f["from"], f["to"]):
            nodes.setdefault(a.split(":")[0], [])
            if a not in nodes[a.split(":")[0]]:
                nodes[a.split(":")[0]].append(a)
    cols = [s for s in order if s in nodes]
    if not cols:
        return "<p class='sub'>No flow in memory.</p>"
    W, colw, rowh, T = 1060, 1060 / len(cols), 46, 34
    H = T + rowh * max(len(v) for v in nodes.values()) + 10
    pos = {a: (colw * i + colw / 2, T + rowh * j + 20) for i, c in enumerate(cols) for j, a in enumerate(nodes[c])}
    s = [f'<svg viewBox="0 0 {W} {H:.0f}" role="img" aria-label="Process flow across systems">'
         '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0L10,5L0,10z" fill="var(--text2)"/></marker></defs>']
    for i, c in enumerate(cols):
        s.append(f'<rect x="{colw * i + 6:.1f}" y="4" width="{colw - 12:.1f}" height="{H - 8:.0f}" rx="8" fill="none" stroke="var(--line)"/>'
                 f'<text x="{colw * i + colw / 2:.1f}" y="22" text-anchor="middle" style="font-weight:600;fill:var(--text)">{c.upper()}</text>')
    big = max(f["n"] for f in flows)
    for f in flows:
        (x1, y1), (x2, y2) = pos[f["from"]], pos[f["to"]]
        dx = 62 if x2 > x1 else -62 if x2 < x1 else 0
        sx, ex = x1 + dx, x2 - dx
        if dx == 0:
            sx = ex = x1 + 62
            d = f"M{sx:.1f},{y1:.1f} C{sx + 30:.1f},{y1:.1f} {ex + 30:.1f},{y2:.1f} {ex:.1f},{y2:.1f}"
        else:
            mx = (sx + ex) / 2
            d = f"M{sx:.1f},{y1:.1f} C{mx:.1f},{y1:.1f} {mx:.1f},{y2:.1f} {ex:.1f},{y2:.1f}"
        tip = f'{E(f["from"])} → {E(f["to"])}<br>seen <b>{f["n"]}</b> times, {f["mean_days"]} days apart on average'
        s.append(f'<path d="{d}" fill="none" stroke="var(--text2)" stroke-opacity=".55" stroke-width="{1 + 2.5 * f["n"] / big:.1f}" marker-end="url(#ah)"/>'
                 f'<path d="{d}" fill="none" stroke="transparent" stroke-width="12" data-tip="{E(tip)}"/>')
    for a, (cx, cy) in pos.items():
        s.append(f'<rect x="{cx - 62:.1f}" y="{cy - 13:.1f}" width="124" height="26" rx="6" fill="var(--surface)" stroke="var(--s1)" stroke-width="1.5"/>'
                 f'<text x="{cx:.1f}" y="{cy + 4:.1f}" text-anchor="middle" style="fill:var(--text)">{E(a.split(":")[1].replace("_", " "))}</text>')
    return "".join(s) + "</svg>"


def build(root=ROOT):
    cmp_, on, off = _load("comparison.json"), _load("memory_on/result.json"), _load("memory_off/result.json")
    pm, pm_off = _load("memory_on/process_map.json"), _load("memory_off/process_map.json")
    with open(os.path.join(root, "memory_on", "automation.py")) as f:
        src = f.read()
    o, oo, wm, wo = on["oracle_standin"], off["oracle_standin"], cmp_["with_memory"], cmp_["without_memory"]
    tw = on["twin"].get("predicted", {}).get("delta", {})
    names = {"quarantine_days_mean": "Days in quarantine (mean)", "on_time_pct": "On-time delivery (points)",
             "first_pass_qc_pct": "Batches passing QC first time (points)", "scrap_kg": "Scrap (kg)"}
    tiles = [("On-time delivery, with the automation", f'{o["mean_delta"]["on_time_pct"]:+.1f} pts', f'± {o["std_error"]["on_time_pct"]} over {o["forks"]} forks; without memory {oo["mean_delta"]["on_time_pct"]:+.1f}'),
             ("Forks where the automation helped", wm["oracle_forks_better"], f'without memory: {wo["oracle_forks_better"]}'),
             ("Claims confirmed on later data", wm["hypotheses_confirmed"], f'without memory: {wo["hypotheses_confirmed"]}'),
             ("True mechanics found in the process map", wm["map_items_found"], f'without memory: {wo["map_items_found"]}')]
    h = [f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
         f'<title>World-Sim agent: stand-in run</title><style>{CSS}</style></head><body><div class="viz-root"><div class="wrap">',
         '<h1>World-Sim agent: what it learned and what the automation does</h1>',
         f'<p class="sub">Observed {on["observed_days"]} simulated days. Automation tested on forks of the company for {o["horizon_days"]} days.</p>',
         '<div class="banner"><b>Stand-in results.</b> Every number on this page comes from a company we wrote ourselves to rehearse the challenge. '
         'None of it was measured in the a4sx World-Sim, the memory is a local SQLite store and not Semvec, and the oracle is our own.</div>',
         '<div class="card"><h2>With memory against without memory</h2><p class="sub">Same agent, same company, same days. Without memory it only sees what the systems still hold at the end (about 60 days).</p><div class="grid">']
    h += [f'<div class="tile"><div class="k">{E(k)}</div><div class="v">{E(str(v))}</div><div class="o">{E(x)}</div></div>' for k, v, x in tiles]
    h.append('</div></div>')
    h.append('<div class="card"><h2>Why the company is late: on-time delivery while the agent watched</h2>'
             '<p class="sub">Share of orders shipped by their due date, per 30 days, no automation. Grey bands are the slow lab periods the agent worked out from memory.</p>'
             + chart_trace(on["kpi_trace"], pm["slow_lab_windows"]) + '</div>')
    h.append('<div class="card"><h2>Stand-in oracle: each fork without and with the automation</h2>'
             '<div class="legend"><span><span class="sw" style="background:var(--s1)"></span>without automation</span>'
             '<span><span class="sw" style="background:var(--s2)"></span>with automation</span><span>number: change in points</span></div>'
             + chart_forks(o["runs"]) + '<table style="margin-top:14px"><tr><th>Measure</th><th class="n">Change (mean of forks)</th><th class="n">Std. error</th>'
             '<th class="n">Predicted by the pocket oracle</th></tr>'
             + "".join(f'<tr><td>{names[k]}</td><td class="n">{o["mean_delta"][k]:+.2f}</td><td class="n">{o["std_error"][k]}</td><td class="n">{tw.get(k, 0):+.2f}</td></tr>' for k in names)
             + f'</table><p class="sub" style="margin-top:8px">The pocket oracle is the agent\'s own model of the company, fitted from memory, used to choose settings and to drop rules that do not help '
               f'(dropped here: {E(", ".join(on["twin"]["dropped"]) or "none")}). It shares its structure with the stand-in, so its accuracy here says little about the real simulation.</p></div>')
    rows = "".join(f'<tr><td class="{"ok" if c["status"] == "confirmed" else "no"}">{c["status"]}</td><td>{E(c["statement"])}</td>'
                   f'<td class="n">{sum(t["ok"] for t in c["tests"])} of {len(c["tests"])}</td><td class="n">{c["evidence_days"][0]}–{c["evidence_days"][1]}</td>'
                   f'<td>{"yes" if c["older_than_system_history"] else "no"}</td></tr>' for c in pm["claims"])
    h.append('<div class="card"><div class="two"><div><h2>How the knowledge grew</h2><p class="sub">A claim counts only after a prediction it made came true on later data.</p>'
             + '<div class="legend"><span><span class="sw" style="background:var(--s1)"></span>claims proposed</span>'
               '<span><span class="sw" style="background:var(--s2)"></span>claims confirmed</span></div>' + chart_learning(on["timeline"]) + '</div><div><h2>Rules in the automation</h2><table><tr><th>Rule</th><th>State</th></tr>'
             + "".join(f'<tr><td>{E(k)}</td><td class="{"ok" if v else "no"}">{"on" if v else ("dropped by pocket oracle" if k in on["twin"]["dropped"] else "off")}</td></tr>' for k, v in on["knowledge"]["rules"].items())
             + f'</table><p class="sub" style="margin-top:8px">Memory records: {E(json.dumps(on["memory_records"]))}. Without memory: {E(json.dumps(off["memory_records"]))}.</p></div></div></div>')
    h.append('<div class="card"><h2>Tested claims that connect the systems</h2><table><tr><th>Status</th><th>Claim</th><th class="n">Tests passed</th><th class="n">Evidence days</th><th>Older than the systems remember</th></tr>'
             + rows + '</table></div>')
    h.append('<div class="card"><h2>Process map from memory</h2><p class="sub">Steps the agent saw follow each other on the same lot or order. Thicker arrows were seen more often. '
             'The full map with tables is in out/memory_on/process_map.md.</p>' + chart_map(pm)
             + f'<details style="margin-top:10px"><summary>The map without memory ({len(pm_off["flows"])} arrows, {len(pm_off["claims"])} untested claims)</summary>' + chart_map(pm_off) + '</details></div>')
    h.append('<div class="card"><h2>How access was obtained</h2><table><tr><th class="n">Day</th><th>System</th><th>What the helpdesk said</th><th>What the agent changed</th></tr>'
             + "".join(f'<tr><td class="n">{r["day"]}</td><td>{E(r["system"])}</td><td>{E(r["rule"])}</td><td>{E(r["fix"])}</td></tr>' for r in pm["access_rules"])
             + '</table><table style="margin-top:12px"><tr><th>System</th><th>Format</th><th>Access</th></tr>'
             + "".join(f'<tr><td>{E(s["id"])}</td><td>{E(s["format"])}</td><td>{E(s["access"])}</td></tr>' for s in pm["systems"]) + '</table></div>')
    h.append('<div class="card"><h2>The delivered automation</h2><p class="sub">Generated from memory. All imports are inside the function and it keeps no state.</p>'
             '<p class="sub">Preflight before hand-in (the oracle runs it unattended, so it must never raise): '
             + f'{sum(c["ok"] for c in on["preflight"]["checks"])} of {len(on["preflight"]["checks"])} checks passed.</p>'
             '<table><tr><th>Check</th><th>Result</th><th>Note</th></tr>'
             + "".join(f'<tr><td>{E(c["check"])}</td><td>{"passed" if c["ok"] else "FAILED"}</td><td>{E(c["note"])}</td></tr>' for c in on["preflight"]["checks"])
             + f'</table><details style="margin-top:10px"><summary>Show out/memory_on/automation.py</summary><pre>{E(src)}</pre></details></div>')
    h.append(f'</div><div id="tip"></div></div><script>{JS}</script></body></html>')
    path = os.path.join(root, "report.html")
    with open(path, "w") as f:
        f.write("".join(h))
    return path


if __name__ == "__main__":
    print(build())
