"""The observing agent: access, collect, digest, hypothesise, on a fixed cycle.

memory_on=False is the off switch for the memory-effect comparison. The agent
then behaves like a colleague with no notes: it still obtains access at the
start (grants live in the company, not in the agent), but at the end it knows
only what the systems still hold, i.e. the last ~60 days.
"""
from wsa.access import AccessAgent
from wsa.archive import Archive
from wsa.collect import collect
from wsa.digest import BUCKET, LAG, bucket_text, digest_bucket
from wsa.hypotheses import Ledger
from wsa.memory import LocalMemory
from wsa.adapters import AccessDenied


class Agent:
    def __init__(self, adapter, memory=None, archive=None, memory_on=True, cycle=5):
        self.a = adapter
        self.memory = memory or LocalMemory()
        self.archive = archive or Archive()
        self.memory_on, self.cycle = memory_on, cycle
        self.access = AccessAgent(adapter, self.memory)
        self.last_ok, self.next_bucket, self.timeline = {}, None, []
        self.resumed_from = self._restore()

    def _restore(self):
        """Pick up where a previous process stopped (same archive and memory files)."""
        st = self.archive.get_state("agent")
        if not st:
            return None
        self.last_ok = {(s, r): d for s, r, d in st["last_ok"]}
        self.next_bucket, self.timeline = st["next_bucket"], st["timeline"]
        self.access.req, self.access.nrule = st["access"], st["nrule"]
        self.access.log = [tuple(x) for x in st["log"]]
        return st["day"]

    def checkpoint(self):
        self.archive.set_state("agent", {"day": self.a.now(), "last_ok": [[s, r, d] for (s, r), d in self.last_ok.items()],
                                         "next_bucket": self.next_bucket, "timeline": self.timeline,
                                         "access": self.access.req, "nrule": self.access.nrule, "log": self.access.log})
        self.archive.commit()
        self.memory.commit()

    def _digest(self):
        now = self.a.now()
        if self.next_bucket is None:
            span = self.archive.stats()["event_days"]
            if span[0] is None:
                return
            self.next_bucket = max(span[0], now - 60) // BUCKET + (0 if self.memory_on else 1)
        while (self.next_bucket + 1) * BUCKET + LAG <= now:
            st = digest_bucket(self.archive, self.next_bucket)
            self.memory.remember("bucket", f"{self.next_bucket:04d}", bucket_text(st), st, st["from"], st["to"] - 1)
            self.next_bucket += 1
        ledger = Ledger(self.memory)
        ledger.update([r["data"] for r in self.memory.recall("bucket")], now)
        self.timeline.append({"day": now, "events": len(self.archive.keys), "memory": self.memory.count(),
                              "hyp": {h["id"]: h["status"] for h in ledger.all()}})

    def _readable(self):
        out = []
        for s in self.access.granted():  # system names come from the helpdesk's own replies, never from a list of ours
            try:
                rs = self.a.resources(s)
                if rs:
                    self.a.read(s, rs[0])
                    out.append(s)
            except (AccessDenied, KeyError):
                pass
        return out

    def observe(self, until_day, final=True):
        """final=False: stop at until_day without the closing read (used for checkpoints during a live run)."""
        while self.a.now() < until_day:
            self.access.tick()
            if self.memory_on:
                collect(self.a, self.archive, self.memory, self.access.granted(), self.last_ok)
                self._digest()
                self.checkpoint()  # durable every cycle: a crash loses at most one cycle
            step = 1 if self.access.pending else self.cycle
            self.a.wait_until(min(self.a.now() + step, until_day))
        if not final:
            return self
        if not self.memory_on:
            # no memory: forget everything, look at what the systems hold right now
            self.memory.wipe()
            self.archive = Archive()
            self.last_ok, self.next_bucket = {}, None
        readable = self._readable()
        collect(self.a, self.archive, self.memory, readable, self.last_ok)
        self._digest()
        for s in readable:  # which systems exist and can be read is knowledge too, with or without history
            self.memory.remember("system", s, f"System {s} is readable (checked on day {self.a.now()}).", {"system": s},
                                 self.a.now(), self.a.now())
        self.archive.commit()
        self.memory.commit()
        return self
