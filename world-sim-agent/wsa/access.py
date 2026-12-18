"""Access agent: gets read access through the helpdesk and treats every rejection
as process knowledge. It knows no system names and no rules in advance; it reads
the hints in each rejection text and adjusts the next request."""
import re

HINTS = [
    ("prereq", r"[Rr]equest training '([\w-]+)' first \(system '(\w+)'\)"),
    ("role", r"[Rr]equest role '([\w-]+)'"),
    ("systems", r"Known systems: ([\w, ]+)\."),
    ("approver", r"approval from the ([\w ]+?)\."),
    ("cost_centre", r"\b(CC-\d+)\b"),
]


class AccessAgent:
    def __init__(self, adapter, memory, max_tries=6):
        self.a, self.m, self.max_tries = adapter, memory, max_tries
        self.req = {}
        self.log = []
        self.nrule = 0
        self._want("all", "all", "admin")

    def _want(self, key, system, role, wait_for=None):
        if key not in self.req:
            self.req[key] = {"system": system, "role": role, "just": "New employee. I need read access to learn the operation.",
                             "approver": None, "ticket": None, "state": "todo", "tries": 0, "wait_for": wait_for}

    @property
    def pending(self):
        return any(r["state"] in ("todo", "open") for r in self.req.values())

    def granted(self):
        return sorted(r["system"] for r in self.req.values() if r["state"] == "granted" and r["system"] != "training")

    def tick(self):
        day = self.a.now()
        for key, r in list(self.req.items()):
            if r["state"] == "open":
                st = self.a.helpdesk_status(r["ticket"])
                if st["status"] == "GRANTED":
                    r["state"] = "granted"
                    need = [f"role '{r['role']}'"] + ([f"approver '{r['approver']}'"] if r["approver"] else []) + \
                           (["a cost centre in the justification"] if "CC-" in r["just"] else []) + \
                           ([f"prerequisite {r['wait_for']}"] if r["wait_for"] else [])
                    text = f"Access to {r['system']} was granted on day {day} after {r['tries']} request(s). It needs: {', '.join(need)}."
                    self.m.remember("access_grant", key, text, {"system": r["system"], "day": day, "tries": r["tries"],
                                                                "role": r["role"], "approver": r["approver"],
                                                                "prerequisite": r["wait_for"]}, day, day)
                    self.log.append((day, key, "GRANTED", st["message"]))
                elif st["status"] == "REJECTED":
                    self.log.append((day, key, "REJECTED", st["message"]))
                    self._learn(key, r, st["message"], day)
            if r["state"] == "todo":
                dep = self.req.get(r["wait_for"]) if r["wait_for"] else None
                if dep is not None and dep["state"] != "granted":
                    continue
                r["ticket"] = self.a.helpdesk_request(r["system"], r["role"], r["just"], r["approver"])
                r["tries"] += 1
                r["state"] = "open"
                self.log.append((day, key, "REQUEST", f"role={r['role']} approver={r['approver']} just={r['just']}"))

    def _learn(self, key, r, msg, day):
        fixes = []
        for name, pat in HINTS:
            mt = re.search(pat, msg)
            if not mt:
                continue
            if name == "prereq":
                pk = f"{mt.group(2)}:{mt.group(1)}"
                self._want(pk, mt.group(2), mt.group(1))
                r["wait_for"] = pk
                fixes.append(f"first obtain {mt.group(1)} via '{mt.group(2)}'")
                break
            if name == "role" and r["role"] != mt.group(1):
                r["role"] = mt.group(1)
                fixes.append(f"ask for role '{mt.group(1)}'")
            elif name == "systems":
                for s in [x.strip() for x in mt.group(1).split(",") if x.strip()]:
                    self._want(s, s, r["role"])
                r["state"] = "superseded"
                fixes.append("file one request per system")
            elif name == "approver" and r["approver"] != mt.group(1):
                r["approver"] = mt.group(1)
                fixes.append(f"name the {mt.group(1)} as approver")
            elif name == "cost_centre" and mt.group(1) not in r["just"]:
                r["just"] += f" Cost centre {mt.group(1)}."
                fixes.append(f"state cost centre {mt.group(1)}")
        self.nrule += 1
        fix = "; ".join(fixes) if fixes else "no usable hint found"
        self.m.remember("access_rule", f"{self.nrule:02d}:{key}",
                        f"Helpdesk rule for {r['system']}: \"{msg}\" What to do instead: {fix}.",
                        {"system": r["system"], "message": msg, "fix": fix, "day": day}, day, day)
        if r["state"] == "open":
            r["state"] = "todo" if fixes and r["tries"] < self.max_tries else "abandoned"
