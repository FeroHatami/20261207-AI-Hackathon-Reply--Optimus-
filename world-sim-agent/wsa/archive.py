"""Raw archive: our own durable store, independent of the memory layer.

Holds compressed raw snapshots (for audit and for rebuilding memory) and the
normalised events of the working buffer. Reasoning never reads further back than
60 days in here; long-term knowledge lives in memory (wsa/memory.py).
"""
import hashlib
import json
import sqlite3
import zlib
from collections import defaultdict


class Archive:
    def __init__(self, path=":memory:"):
        self.db = sqlite3.connect(path)
        self.db.executescript("""
            create table if not exists raw(system text, resource text, day int, sha text, blob blob,
                                           primary key(system, resource, day));
            create table if not exists events(key text primary key, day int, sys text, kind text, data text);
            create table if not exists reads(system text, resource text, day int, ok int, n_new int, note text);
            create table if not exists state(key text primary key, data text);
        """)
        self.by_day = defaultdict(list)
        self.keys = set()
        for key, data in self.db.execute("select key, data from events"):
            e = json.loads(data)
            self.keys.add(key)
            self.by_day[e["day"]].append(e)

    def last_raw_day(self, system, resource):
        r = self.db.execute("select max(day) from raw where system=? and resource=?", (system, resource)).fetchone()
        return r[0]

    def store_raw(self, system, resource, day, text):
        sha = hashlib.sha256(text.encode()).hexdigest()[:16]
        self.db.execute("insert or replace into raw values(?,?,?,?,?)",
                        (system, resource, day, sha, zlib.compress(text.encode())))
        return sha

    def raw(self, system, resource, day):
        r = self.db.execute("select blob from raw where system=? and resource=? and day=?", (system, resource, day)).fetchone()
        return zlib.decompress(r[0]).decode() if r else None

    def add_events(self, events):
        new = 0
        for e in events:
            if e["key"] in self.keys:
                continue
            self.keys.add(e["key"])
            self.by_day[e["day"]].append(e)
            self.db.execute("insert or ignore into events values(?,?,?,?,?)",
                            (e["key"], e["day"], e["sys"], e["kind"], json.dumps(e)))
            new += 1
        return new

    def log_read(self, system, resource, day, ok, n_new, note=""):
        self.db.execute("insert into reads values(?,?,?,?,?,?)", (system, resource, day, int(ok), n_new, note))

    def events(self, day_from, day_to):
        out = []
        for d in range(day_from, day_to):
            out.extend(self.by_day.get(d, ()))
        return out

    def stats(self):
        n_ev = self.db.execute("select count(*) from events").fetchone()[0]
        n_raw, raw_bytes = self.db.execute("select count(*), coalesce(sum(length(blob)),0) from raw").fetchone()
        span = self.db.execute("select min(day), max(day) from events").fetchone()
        return {"events": n_ev, "raw_snapshots": n_raw, "raw_bytes_compressed": raw_bytes, "event_days": list(span)}

    def set_state(self, key, data):  # the agent's own bookkeeping, so a crashed run can resume
        self.db.execute("insert or replace into state values(?,?)", (key, json.dumps(data)))

    def get_state(self, key):
        r = self.db.execute("select data from state where key=?", (key,)).fetchone()
        return json.loads(r[0]) if r else None

    def commit(self):
        self.db.commit()
