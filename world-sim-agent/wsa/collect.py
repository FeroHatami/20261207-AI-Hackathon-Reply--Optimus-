"""Collectors: read every resource of every granted system, keep the raw text,
parse it into events, and note gaps. A parser failure never loses data: the raw
text is stored first."""
from wsa.adapters import AccessDenied
from wsa.parsers import PARSERS

RAW_EVERY = 30  # days between raw snapshots; systems hold 60, so snapshots overlap
RETENTION = 60


def collect(adapter, archive, memory, systems, last_ok):
    """last_ok: dict (system, resource) -> day of last successful read. Returns number of new events."""
    day, total = adapter.now(), 0
    for system in systems:
        for res in adapter.resources(system):
            try:
                text = adapter.read(system, res)
            except AccessDenied as e:
                archive.log_read(system, res, day, False, 0, str(e))
                continue
            prev = last_ok.get((system, res))
            if prev is not None and day - prev > RETENTION:
                memory.remember("coverage_gap", f"{system}/{res}:{prev}",
                                f"{system}/{res} was not read between day {prev} and day {day}; "
                                f"{day - prev - RETENTION} days of its history are lost.", {"system": system}, prev, day)
            last = archive.last_raw_day(system, res)
            if last is None or day - last >= RAW_EVERY:
                archive.store_raw(system, res, day, text)
            try:
                n = archive.add_events(PARSERS[system](res, text, day))
                archive.log_read(system, res, day, True, n)
                total += n
            except Exception as e:  # keep the raw text so the parser can be fixed and re-run
                archive.store_raw(system, res, day, text)
                archive.log_read(system, res, day, False, 0, f"parse error: {e!r}")
            last_ok[(system, res)] = day
    return total
