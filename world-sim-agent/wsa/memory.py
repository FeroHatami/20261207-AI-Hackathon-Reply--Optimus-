"""Memory layer: patterns, not raw data.

A record is a short text (what a person or an embedding store would read), a data
dict (what code reads), and the day range of the evidence behind it.

LocalMemory  -> SQLite, works today.
SemvecMemory -> stub with the same four methods; Semvec access was not available.

Off switch for the memory-effect comparison: the pipeline calls wipe() before the
final analysis when memory is off, so the agent reasons only over what the
systems still hold. See wsa/pipeline.py.
"""
import json
import sqlite3


class LocalMemory:
    backend = "local-sqlite (stand-in for Semvec)"

    def __init__(self, path=":memory:"):
        self.db = sqlite3.connect(path)
        self.db.execute("create table if not exists mem(kind text, key text, text text, data text, "
                        "day_from int, day_to int, primary key(kind, key))")

    def remember(self, kind, key, text, data=None, day_from=None, day_to=None):
        self.db.execute("insert or replace into mem values(?,?,?,?,?,?)",
                        (kind, str(key), text, json.dumps(data or {}), day_from, day_to))

    def recall(self, kind=None, query=None):
        sql, args = "select kind, key, text, data, day_from, day_to from mem", []
        if kind:
            sql, args = sql + " where kind=?", [kind]
        rows = [{"kind": k, "key": key, "text": t, "data": json.loads(d), "day_from": a, "day_to": b}
                for k, key, t, d, a, b in self.db.execute(sql + " order by day_from, key", args)]
        if query:
            words = query.lower().split()
            rows = [r for r in rows if all(w in r["text"].lower() for w in words)]
        return rows

    def wipe(self):
        self.db.execute("delete from mem")

    def count(self):
        return dict(self.db.execute("select kind, count(*) from mem group by kind").fetchall())

    def commit(self):
        self.db.commit()


class SemvecMemory:
    """TODO: map remember/recall/wipe/count onto Semvec once access exists (the other
    hackathon material says it integrates via MCP; that is unverified background)."""
    backend = "semvec"

    def __init__(self, **config):
        raise NotImplementedError("Semvec access details were not available.")
