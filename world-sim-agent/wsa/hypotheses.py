"""Hypothesis ledger: propose from patterns, register a prediction about data that
does not exist yet, test it when that data arrives.

A hypothesis is `confirmed` only after at least one prediction came true on data
collected after it was proposed. `proposed` means untested. Only confirmed
hypotheses may switch on a rule in the automation.
The ledger lives in memory (kind "hypothesis"), not in this object.
"""
BUCKET = 10

RATIOS = [  # id, numerator, denominator, threshold, min count, statement
    ("link_wait_quarantine", lambda b: b["waits_q"], lambda b: b["waits_total"], 0.7, 5,
     "When production waits for a material (MES), a lot of that material is sitting in quarantine or CoA block at that moment (warehouse, lab)."),
    ("link_late_wait", lambda b: sum(p.get("late_with_wait", 0) for p in b["prod"].values()),
     lambda b: sum(p.get("late", 0) for p in b["prod"].values()), 0.6, 8,
     "Late customer orders (ERP) are orders that had a material wait in production (MES)."),
    ("link_expired_unreleased", lambda b: b["wo_expired_unreleased"], lambda b: b["wo_expired_lots"], 0.5, 3,
     "Lots written off as expired (ERP) expired before the lab ever released them (lab, warehouse)."),
    ("link_complaint_late", lambda b: b["complaints_late"], lambda b: b["complaints"], 0.7, 5,
     "Customer complaint mails refer to orders that shipped after their due date (mail, ERP)."),
]


def slow_buckets(B):
    cap = max((b["lab"]["max_tests_day"] for b in B), default=0)
    return {b["b"] for b in B if b["lab"]["queue_mean"] >= 1 and b["lab"]["days"] and
            b["lab"]["tests"] / b["lab"]["days"] <= 0.6 * cap}, cap


def _episodes(B, slow):
    eps, cur, have = [], [], {b["b"] for b in B}
    for b in sorted(have):
        if b in slow:
            cur.append(b)
        elif cur:
            eps.append((cur[0], cur[-1]))
            cur = []
    return eps  # only complete episodes (followed by a non-slow slice)


class Ledger:
    def __init__(self, memory):
        self.m = memory

    def all(self):
        return [r["data"] for r in self.m.recall("hypothesis")]

    def _save(self, h):
        tests = h.get("tests", [])
        txt = f"[{h['status']}] {h['statement']} Proposed day {h['proposed_day']}; {sum(t['ok'] for t in tests)} of {len(tests)} later tests passed."
        self.m.remember("hypothesis", h["id"], txt, h, h["evidence"][0], h["evidence"][1])

    def _test(self, h, day, expected, observed, ok):
        h.setdefault("tests", []).append({"day": day, "expected": expected, "observed": observed, "ok": bool(ok)})
        passed = sum(t["ok"] for t in h["tests"])
        h["status"] = "confirmed" if passed and passed >= len(h["tests"]) - passed else "refuted"
        h["evidence"][1] = day

    def update(self, B, now):
        if not B:
            return
        B = sorted(B, key=lambda b: b["b"])
        H = {h["id"]: h for h in self.all()}
        last = B[-1]["to"]
        slow, cap = slow_buckets(B)

        # 1. seasonal lab slowdown
        for f, t in _episodes(B, slow):
            ep = [f * BUCKET, (t + 1) * BUCKET - 1]
            hs = [h for h in H.values() if h["kind"] == "lab_season"]
            if any(ep in h["episodes"] for h in hs):
                continue
            match = next((h for h in hs if h["next"][0] - 20 <= ep[1] and ep[0] <= h["next"][1] + 20), None)
            if match:
                self._test(match, now, f"slow lab between day {match['next'][0]} and {match['next'][1]}", f"slow lab day {ep[0]}-{ep[1]}", True)
                match["episodes"].append(ep)
                match["next"] = [ep[0] + 365, ep[1] + 365]
            else:
                hid = f"lab_season_{ep[0]}"
                H[hid] = {"id": hid, "kind": "lab_season", "status": "proposed", "proposed_day": now, "evidence": [ep[0], ep[1]],
                          "episodes": [ep], "next": [ep[0] + 365, ep[1] + 365], "tests": [],
                          "statement": f"The lab works far below its normal rate for a few weeks at the same time each year "
                                       f"(first seen day {ep[0]}-{ep[1]}); the backlog delays every release."}
        for h in H.values():
            if h["kind"] == "lab_season" and h["next"][1] + 30 < last:
                self._test(h, now, f"slow lab between day {h['next'][0]} and {h['next'][1]}", "no slow period", False)
                h["next"] = [h["next"][0] + 365, h["next"][1] + 365]

        # 2. suppliers that often deliver without a certificate
        tot = {}
        for b in B:
            for s, v in b["sup"].items():
                t = tot.setdefault(s, [0, 0])
                t[0] += v.get("gr", 0)
                t[1] += v.get("blocks", 0)
        for s, (gr, bl) in tot.items():
            ogr = sum(v[0] for k, v in tot.items() if k != s)
            obl = sum(v[1] for k, v in tot.items() if k != s)
            hid = f"supplier_coa_{s}"
            h = H.get(hid)
            if h is None:
                if gr >= 8 and bl / gr >= 0.10 and bl / gr >= 2 * (obl / ogr if ogr else 0):
                    H[hid] = {"id": hid, "kind": "supplier_coa", "supplier": s, "status": "proposed", "proposed_day": now,
                              "evidence": [B[0]["from"], last], "snap": [gr, bl, ogr, obl], "rate": round(bl / gr, 3), "tests": [],
                              "statement": ""}
                    h = H[hid]
            elif h["status"] == "proposed" and gr - h["snap"][0] >= 6:
                g0, b0, og0, ob0 = h["snap"]
                new, onew = (bl - b0) / (gr - g0), ((obl - ob0) / (ogr - og0) if ogr > og0 else 0)
                self._test(h, now, f"block rate stays above {0.5 * h['rate']:.2f} and above other suppliers",
                           f"{bl - b0:.0f} of {gr - g0:.0f} new deliveries blocked ({new:.2f}); others {onew:.2f}",
                           new >= 0.5 * h["rate"] and new > onew)
                h["rate"] = round(bl / gr, 3)
            if h is not None:  # the wording always carries the counts seen so far, not those at proposal time
                h["statement"] = (f"Deliveries from {s} arrive without a certificate of analysis far more often "
                                  f"({bl:.0f} of {gr:.0f} so far) than those of other suppliers ({obl:.0f} of {ogr:.0f}); "
                                  f"each case blocks the lot for days.")

        # 3. cross-system links expressed as ratios
        for hid, num, den, thr, min_n, statement in RATIOS:
            n, d = sum(num(b) for b in B), sum(den(b) for b in B)
            h = H.get(hid)
            if h is None:
                if d >= min_n and n / d >= thr:
                    H[hid] = {"id": hid, "kind": "link", "status": "proposed", "proposed_day": now, "evidence": [B[0]["from"], last],
                              "snap": [n, d], "ratio": round(n / d, 3), "tests": [], "statement": ""}
                    h = H[hid]
            elif h["status"] == "proposed" and d - h["snap"][1] >= min_n:
                r = (n - h["snap"][0]) / (d - h["snap"][1])
                self._test(h, now, f"at least {thr * 0.85:.0%} of new cases", f"{n - h['snap'][0]:.0f} of {d - h['snap'][1]:.0f} ({r:.0%})", r >= thr * 0.85)
                h["ratio"] = round(n / d, 3)
            if h is not None:
                h["statement"] = statement + f" ({n:.0f} of {d:.0f} cases so far.)"

        # 4. near-expiry material and failed batches
        q = {k: sum(b["qc"][k] for b in B) for k in ("near_n", "near_fail", "far_n", "far_fail")}
        h = H.get("qc_near_expiry")
        rate = lambda a, c: a / c if c else 0
        if h is None:
            if q["near_n"] >= 6 and q["far_n"] >= 50 and rate(q["near_fail"], q["near_n"]) >= 3 * rate(q["far_fail"], q["far_n"]) > 0:
                H["qc_near_expiry"] = {"id": "qc_near_expiry", "kind": "qc_near_expiry", "status": "proposed", "proposed_day": now,
                                       "evidence": [B[0]["from"], last], "snap": q, "tests": [], "statement": ""}
                h = H["qc_near_expiry"]
        elif h["status"] == "proposed" and q["near_n"] - h["snap"]["near_n"] >= 6:
            s0 = h["snap"]
            rn = rate(q["near_fail"] - s0["near_fail"], q["near_n"] - s0["near_n"])
            rf = rate(q["far_fail"] - s0["far_fail"], q["far_n"] - s0["far_n"])
            self._test(h, now, "near-expiry failure rate at least twice the normal rate", f"{rn:.0%} against {rf:.0%}", rn >= 2 * rf)
        if h is not None:
            h["statement"] = (f"Batches that use a lot within 3 days of its best-before date fail QC far more often "
                              f"({q['near_fail']} of {q['near_n']} so far) than other batches ({q['far_fail']} of {q['far_n']}).")

        # 5. what the HR mail about lab staffing means
        notices = sorted({tuple(x) for b in B for x in b["notices"]})
        h = H.get("mail_lab_staffing")
        for nf, nt, md in notices:
            if nt + BUCKET > last or (h and [nf, nt] in h["notices"]):
                continue
            hit = any(b["b"] in slow and b["from"] <= nt + BUCKET and b["to"] > nf for b in B)
            if h is None:
                if hit:
                    h = H["mail_lab_staffing"] = {
                        "id": "mail_lab_staffing", "kind": "mail_meaning", "status": "proposed", "proposed_day": now,
                        "evidence": [md, nt], "notices": [[nf, nt]], "tests": [],
                        "statement": "A mail from HR with subject 'Lab staffing reduced' announces, about five days ahead, the exact "
                                     "period in which the lab slows down."}
            else:
                self._test(h, now, f"slow lab during day {nf}-{nt}", "slow" if hit else "not slow", hit)
                h["notices"].append([nf, nt])
        # 6. the HR notice itself comes back at the same time each year
        for nf, nt, md in notices:
            hs = [h for h in H.values() if h["kind"] == "notice_season"]
            if any([nf, nt] in h["episodes"] for h in hs):
                continue
            match = next((h for h in hs if abs(h["next"][0] - nf) <= 15), None)
            if match:
                self._test(match, now, f"HR notice for a period starting near day {match['next'][0]}", f"notice for day {nf}-{nt}", True)
                match["episodes"].append([nf, nt])
                match["next"] = [nf + 365, nt + 365]
            else:
                hid = f"notice_season_{nf}"
                H[hid] = {"id": hid, "kind": "notice_season", "status": "proposed", "proposed_day": now, "evidence": [md, nt],
                          "episodes": [[nf, nt]], "next": [nf + 365, nt + 365], "tests": [],
                          "statement": f"The HR notice about reduced lab staffing returns at the same time each year "
                                       f"(first announced period: day {nf}-{nt})."}
        for h in H.values():
            if h["kind"] == "notice_season" and h["next"][0] + 30 < last:
                self._test(h, now, f"HR notice for a period starting near day {h['next'][0]}", "no notice", False)
                h["next"] = [h["next"][0] + 365, h["next"][1] + 365]
        for h in H.values():
            self._save(h)
