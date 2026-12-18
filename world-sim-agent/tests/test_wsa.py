"""Tests. Everything here runs against the STAND-IN company.   python3 -m unittest discover -s tests -v"""
import ast
import copy
import datetime
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from wsa import automation, live, parsers, pipeline  # noqa: E402
from wsa.adapters import StandinAdapter  # noqa: E402
from wsa.agent import Agent  # noqa: E402
from wsa.archive import Archive  # noqa: E402
from wsa.hypotheses import Ledger  # noqa: E402
from wsa.memory import LocalMemory  # noqa: E402
from wsa.standin.company import RESOURCES, Company, WorldHandle, d2date  # noqa: E402

K = {"generated_day": 0, "memory_on": True, "evidence_days": [0, 0],
     "rules": {"coa_prechase": True, "lab_priority": True, "holiday_prebuild": True, "mail_trigger": True, "fefo": True},
     "tun": {"lead_days": 14, "cover_factor": 1.0, "prio_cover_days": 5}, "risky_suppliers": ["KORNHAUS"],
     "lab": {"windows": [{"doy_from": 196, "doy_to": 226}]},
     "materials": {"MEHL-550": {"shelf": 120, "use": 760, "suppliers": ["KORNHAUS", "MUEHLE-NORD"]},
                   "HEFE": {"shelf": 21, "use": 27, "suppliers": ["HEFE-AG"]}},
     "suppliers": {"KORNHAUS": {"coa_miss": 0.3, "age_max": 20}, "MUEHLE-NORD": {"coa_miss": 0.01, "age_max": 10},
                   "HEFE-AG": {"coa_miss": 0.05, "age_max": 6}}}
SRC = automation.render(K, [], "TEST")


def company(days):
    c = Company(seed=3)
    for _ in range(days):
        c.step()
    return c


class Parsers(unittest.TestCase):
    def test_every_resource_parses_into_events(self):
        c = company(120)
        kinds = set()
        for system, resources in RESOURCES.items():
            for res in resources:
                for e in parsers.PARSERS[system](res, c.read(system, res), c.day):
                    self.assertIn("day", e)
                    kinds.add(e["kind"])
        for k in ("po", "gr", "order", "lot", "mv", "lab_sample", "lab_result", "batch_start", "consume", "mrp", "mail"):
            self.assertIn(k, kinds)

    def test_production_plan_parses_when_it_has_rows(self):
        c, rows = Company(seed=3), []
        for _ in range(260):  # the plan is empty on calm days; a slow lab period fills it with backlog
            c.step()
            rows += parsers.parse_planning("plan.csv", c.read("planning", "plan.csv"), c.day)
        self.assertTrue(rows)
        self.assertTrue(all(e["kind"] == "plan" and e["units"] > 0 and e["due"] >= e["day"] for e in rows))

    def test_formats_agree_on_the_day(self):
        self.assertEqual(parsers.iso_day("2026-01-11"), 10)
        self.assertEqual(parsers.de_day("11.01.2026"), 10)


class Retention(unittest.TestCase):
    def test_systems_forget_after_60_days(self):
        c = company(200)
        oldest = min(g["postingDate"] for g in json.loads(c.read("erp", "goods_receipts"))["goodsReceipts"])
        self.assertGreater(datetime.date.fromisoformat(oldest), d2date(200 - 61))
        self.assertNotIn(f"D{100:04d}|", c.read("mes", "mes.log"))


class RunContract(unittest.TestCase):
    def test_all_imports_are_inside_run(self):
        body = ast.parse(SRC).body
        self.assertTrue(all(isinstance(n, ast.FunctionDef) or (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant)) for n in body))
        self.assertEqual([n.name for n in body if isinstance(n, ast.FunctionDef)], ["run"])

    def test_survives_a_world_it_does_not_understand(self):
        run = automation.load(SRC)
        self.assertEqual(run(object(), None)["actions"], [])
        self.assertEqual(run(None, {"rules": {"fefo": False}})["actions"], [])

    def test_preflight_passes_and_catches_a_bad_function(self):
        pre = automation.preflight(SRC)
        self.assertTrue(pre["ok"], [c for c in pre["checks"] if not c["ok"]])
        bad = "import json\n\ndef run(w, params):\n    return json.loads(w.read('erp', 'x'))\n"
        failed = {c["check"] for c in automation.preflight(bad)["checks"] if not c["ok"]}
        self.assertIn("no import outside run()", failed)
        self.assertIn("survives: w is None", failed)

    def test_keeps_no_state_and_does_not_repeat_itself(self):
        run = automation.load(SRC)
        c = company(186)  # ten days before the slow lab period
        w = WorldHandle(c)
        first = run(w, None)["actions"]
        self.assertTrue(any(a[1] == "create_po" for a in first))
        second = [a for a in run(w, None)["actions"] if a[1] != "prioritize"]
        self.assertEqual(second, [])

    def test_improves_on_time_delivery_in_the_standin(self):
        run = automation.load(SRC)
        base = company(150)
        auto = copy.deepcopy(base)
        w = WorldHandle(auto)
        for _ in range(120):
            base.step()
            run(w, None)
            auto.step()
        self.assertGreater(auto.kpis(150, 270)["on_time_pct"], base.kpis(150, 270)["on_time_pct"])


class EndToEnd(unittest.TestCase):
    def test_pipeline_with_and_without_memory(self):
        with tempfile.TemporaryDirectory() as d:
            c = pipeline.compare(days=420, horizon=60, out=d)
            for name in ("memory_on", "memory_off"):
                for f in ("automation.py", "process_map.md", "process_map.json", "result.json"):
                    self.assertTrue(os.path.getsize(os.path.join(d, name, f)) > 0)
            self.assertGreater(c["with_memory"]["hypotheses_confirmed"], 0)
            self.assertEqual(c["without_memory"]["hypotheses_confirmed"], 0)
            self.assertEqual(c["without_memory"]["rules_on"], [])
            with open(os.path.join(d, "memory_on", "automation.py")) as f:
                self.assertIn("STAND-IN", f.read())


class LiveRun(unittest.TestCase):
    def _agent(self, d, adapter):
        return Agent(adapter, LocalMemory(os.path.join(d, "m.sqlite")), Archive(os.path.join(d, "a.sqlite")))

    def test_a_crashed_run_resumes_with_the_same_knowledge(self):
        with tempfile.TemporaryDirectory() as d1, tempfile.TemporaryDirectory() as d2:
            whole = self._agent(d1, StandinAdapter(Company(seed=5))).observe(300)
            ad = StandinAdapter(Company(seed=5))
            first = self._agent(d2, ad).observe(140, final=False)
            del first  # the process dies; only the two files survive
            second = self._agent(d2, ad)
            self.assertTrue(130 <= second.resumed_from <= 140)
            second.observe(300)
            claims = lambda a: {h["id"]: h["status"] for h in Ledger(a.memory).all()}
            self.assertEqual(claims(second), claims(whole))
            self.assertEqual(second.memory.count(), whole.memory.count())
            # planning snapshots are keyed by reading day and the restart shifts the reading days, so allow 1 %
            self.assertAlmostEqual(second.archive.stats()["events"] / whole.archive.stats()["events"], 1, delta=0.01)

    def test_live_runner_always_has_deliverables_and_shows_planning(self):
        with tempfile.TemporaryDirectory() as d:
            live.live(StandinAdapter(Company(seed=5)), d, 180, every=90, log=lambda s: None)
            with open(os.path.join(d, "status.json")) as f:
                st = json.load(f)
            self.assertEqual([h["day"] for h in st["history"]], [90, 180])
            self.assertTrue(st["preflight_ok"])
            with open(os.path.join(d, "process_map.json")) as f:
                pm = json.load(f)
            self.assertEqual({s["id"] for s in pm["systems"]}, {"erp", "mes", "warehouse", "planning", "mail", "lab"})
            self.assertTrue(next(s for s in pm["systems"] if s["id"] == "planning")["activities"])
            self.assertTrue(os.path.getsize(os.path.join(d, "automation.py")) > 0)


if __name__ == "__main__":
    unittest.main()
