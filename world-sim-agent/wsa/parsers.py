"""One parser per system format. Each turns raw text into normalised events:
{sys, kind, day, key, ...}. `key` makes re-reading the same record harmless.

Written against the STAND-IN formats. The real World-Sim formats will differ;
this is the file to adapt (the recorder keeps raw text meanwhile).
Lot, order and purchase-order identifiers are written differently in every
system; norm_id() reduces them to the number so records can be linked.
"""
import csv
import datetime
import hashlib
import io
import json
import re
from email import message_from_string
from email.utils import parsedate_to_datetime

EPOCH = datetime.date(2026, 1, 1)
MES_DAY0 = 0  # MES counts days on its own clock; offset to our day numbers


def iso_day(s):
    return (datetime.date.fromisoformat(s[:10]) - EPOCH).days


def de_day(s):
    d, m, y = s.split(".")
    return (datetime.date(int(y), int(m), int(d)) - EPOCH).days


def norm_id(s):
    m = re.search(r"(\d+)", str(s))
    return int(m.group(1)) if m else None


def _line_keys(prefix, lines):
    seen = {}
    for ln in lines:
        seen[ln] = seen.get(ln, 0) + 1
        yield ln, f"{prefix}:{hashlib.md5(ln.encode()).hexdigest()[:12]}:{seen[ln]}"


def parse_erp(resource, text, today):
    data, ev = json.loads(text), []
    for r in data.get("purchaseOrders", []):
        po = norm_id(r["poNumber"])
        ev.append({"sys": "erp", "kind": "po", "key": f"po:{po}", "day": iso_day(r["orderDate"]), "po": po,
                   "material": r["material"], "supplier": r["vendor"], "qty": float(r["quantityKg"]),
                   "eta": iso_day(r["expectedDate"]), "by": r.get("createdBy", "")})
    for r in data.get("goodsReceipts", []):
        ev.append({"sys": "erp", "kind": "gr", "key": f"gr:{r['grNumber']}", "day": iso_day(r["postingDate"]),
                   "lot": norm_id(r["lot"]), "po": norm_id(r["poNumber"]), "material": r["material"],
                   "supplier": r["vendor"], "qty": float(r["quantityKg"])})
    for r in data.get("writeOffs", []):
        ev.append({"sys": "erp", "kind": "writeoff", "key": f"wo:{r['doc']}", "day": iso_day(r["postingDate"]),
                   "lot": norm_id(r["lot"]), "material": r["material"], "qty": float(r["quantityKg"]), "reason": r["reason"]})
    for r in data.get("customerOrders", []):
        o = norm_id(r["orderNo"])
        ev.append({"sys": "erp", "kind": "order", "key": f"co:{o}", "day": iso_day(r["orderDate"]), "order": o,
                   "product": r["product"], "units": int(r["units"]), "due": iso_day(r["dueDate"])})
        if r.get("shippedDate"):
            ev.append({"sys": "erp", "kind": "ship", "key": f"ship:{o}", "day": iso_day(r["shippedDate"]), "order": o,
                       "due": iso_day(r["dueDate"])})
    return ev


MV = {"GR": "receipt", "REL": "release", "BLK": "block", "UNB": "unblock", "ISS": "issue", "WOF": "writeoff", "REJ": "reject"}


def parse_warehouse(resource, text, today):
    ev = []
    if resource == "stock.csv":
        for r in csv.DictReader(io.StringIO(text), delimiter=";"):
            lot = norm_id(r["lot"])
            ev.append({"sys": "warehouse", "kind": "lot", "key": f"lot:{lot}", "day": de_day(r["received"]), "lot": lot,
                       "material": r["material"], "received": de_day(r["received"]), "expiry": de_day(r["best_before"])})
    else:
        lines = text.strip().split("\n")[1:]
        for ln, key in _line_keys("mv", lines):
            ts, lot, mv, qty = ln.split(",")
            ev.append({"sys": "warehouse", "kind": "mv", "key": key, "day": iso_day(ts), "t": ts[11:16], "lot": norm_id(lot),
                       "mtype": MV.get(mv, mv.lower()), "qty": float(qty)})
    return ev


def parse_lab(resource, text, today):
    ev = []
    for ln, key in _line_keys("lab", [x for x in text.split("\n") if x.strip()]):
        m = re.match(r"(\S+)T(\d\d:\d\d):\d\d \[\w+\] (\w+)(.*)", ln)
        if not m:
            continue
        kv = dict(re.findall(r"(\w+)=(\S+)", m.group(4)))
        lot = re.search(r"lot#(\d+)", m.group(4))
        e = {"sys": "lab", "key": key, "day": iso_day(m.group(1)), "t": m.group(2), "lot": int(lot.group(1)) if lot else None}
        kind = {"SAMPLE_RECEIVED": "lab_sample", "COA_BLOCK": "coa_block", "COA_RECEIVED": "coa_ok", "RESULT": "lab_result",
                "QUEUE": "lab_queue"}.get(m.group(3), m.group(3).lower())
        e["kind"] = kind
        e.update({k: v for k, v in kv.items() if k in ("material", "supplier", "verdict", "reason")})
        if kind == "lab_queue":
            e["depth"] = int(kv.get("depth", 0))
        ev.append(e)
    return ev


def parse_mes(resource, text, today):
    ev = []
    for ln, key in _line_keys("mes", [x for x in text.split("\n") if x.strip()]):
        p = ln.split("|")
        if len(p) != 4:
            continue
        kv = dict(re.findall(r"(\w+)=(\S+)", p[3]))
        e = {"sys": "mes", "key": key, "day": int(p[0][1:]) + MES_DAY0, "t": p[1],
             "kind": {"WAIT_MATERIAL": "wait", "BATCH_START": "batch_start", "CONSUME": "consume", "BATCH_END": "batch_end"}.get(p[2], p[2].lower())}
        if "batch" in kv:
            e["batch"] = norm_id(kv["batch"])
        if "order" in kv:
            e["order"] = norm_id(kv["order"])
        if "product" in kv:
            e["product"] = kv["product"]
        if "lot" in kv:
            e["lot"], e["material"] = norm_id(kv["lot"]), kv["lot"].split("/", 1)[1]
            e["qty"] = float(kv["qty"])
        if "missing" in kv:
            e["missing"] = kv["missing"].split(",")
        if "qc" in kv:
            e["qc"] = kv["qc"]
        ev.append(e)
    return ev


def parse_planning(resource, text, today):
    ev = []
    if resource == "mrp.csv":
        for r in csv.DictReader(io.StringIO(text), delimiter=";"):
            ev.append({"sys": "planning", "kind": "mrp", "key": f"mrp:{today}:{r['material']}", "day": today,
                       "material": r["material"], "released": float(r["released_kg"]), "quarantine": float(r["quarantine_kg"]),
                       "on_order": float(r["on_order_kg"]), "reorder": float(r["reorder_point_kg"]),
                       "use": float(r["avg_daily_use_kg"]), "pick": r.get("pick_rule", "")})
    else:
        for r in csv.DictReader(io.StringIO(text), delimiter=";"):
            y, wk = r["week"].split("-W")
            due = (datetime.date.fromisocalendar(int(y), int(wk), int(r["weekday"])) - EPOCH).days
            ev.append({"sys": "planning", "kind": "plan", "key": f"plan:{today}:{r['week']}:{r['weekday']}:{r['product']}",
                       "day": today, "due": due, "product": r["product"], "units": int(r["units_due"])})
    return ev


# Mail meaning by rule. A language model could label unknown templates here; none is used.
MAIL_RULES = [("lab_staffing", r"lab staffing"), ("coa_reply", r"^re: missing coa"), ("coa_chase", r"missing coa"),
              ("coa_request", r"coa request"), ("complaint_late", r"is late"), ("lot_rejected", r"rejected")]


def parse_mail(resource, text, today):
    ev = []
    for raw in re.split(r"(?m)^From \S+ .*\n(?=From: )", text):
        if not raw.strip():
            continue
        msg = message_from_string(raw)
        subj, body = msg["Subject"] or "", msg.get_payload().strip()
        day = (parsedate_to_datetime(msg["Date"]).date() - EPOCH).days
        cls = next((c for c, pat in MAIL_RULES if re.search(pat, subj.lower())), "unknown")
        both = subj + " " + body
        ev.append({"sys": "mail", "kind": "mail", "key": f"mail:{msg['Message-ID']}", "day": day, "frm": msg["From"],
                   "to": msg["To"], "subject": subj, "body": body[:300], "cls": cls,
                   "template": re.sub(r"\d+", "#", subj),
                   "pos": [int(x) for x in re.findall(r"PO-(\d+)", both)],
                   "orders": [int(x) for x in re.findall(r"CO-(\d+)", both)],
                   "lots": [int(x) for x in re.findall(r"LOT-(\d+)", both)],
                   "dates": [iso_day(x) for x in re.findall(r"\d{4}-\d\d-\d\d", body)]})
    return ev


PARSERS = {"erp": parse_erp, "warehouse": parse_warehouse, "lab": parse_lab, "mes": parse_mes,
           "planning": parse_planning, "mail": parse_mail}
FORMATS = {"erp": "JSON documents", "warehouse": "CSV (semicolon, German dates and decimals; comma for movements)",
           "lab": "LIMS log lines", "mes": "pipe-separated log with its own day counter",
           "planning": "CSV (semicolon, ISO weeks)", "mail": "mbox mailbox"}
