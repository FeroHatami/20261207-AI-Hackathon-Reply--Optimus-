"""Raw recorder: the first thing to run against the real simulation.

It needs only adapter.resources() and adapter.read(). No parsing, no memory.
Each system forgets after about 30 real minutes (60 simulated days), so this
should be recording within minutes of getting access.

    python3 -m wsa.recorder                 # demo against the STAND-IN, 120 simulated days
    record(RealWorldSimAdapter(...), "out/raw.sqlite", systems, every_s=600)   # real use
"""
import time

from wsa.adapters import AccessDenied
from wsa.archive import Archive


def record(adapter, path, systems, every_s=600, cycles=None, sleep=time.sleep):
    arc, n = Archive(path), 0
    while cycles is None or n < cycles:
        day = adapter.now()
        for s in systems:
            for res in adapter.resources(s):
                try:
                    arc.store_raw(s, res, day, adapter.read(s, res))
                    arc.log_read(s, res, day, True, 0)
                except AccessDenied as e:
                    arc.log_read(s, res, day, False, 0, str(e))
        arc.commit()
        n += 1
        sleep(every_s)
    return arc


if __name__ == "__main__":
    from wsa.adapters import StandinAdapter
    from wsa.standin.company import SYSTEMS, Company

    c = Company()
    c.grants["agent"] = set(SYSTEMS)
    a = StandinAdapter(c)
    arc = record(a, ":memory:", SYSTEMS, cycles=4, sleep=lambda s: a.wait_until(a.now() + 30))
    print("STAND-IN demo:", arc.stats())
