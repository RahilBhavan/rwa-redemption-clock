import csv
import json
import unittest
from scripts import route_audit as a


class AuditTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.summary = a.audit()

    def test_rebuild(self):
        with (a.ROOT / "evidence" / "census.csv").open() as f:
            self.assertEqual(list(csv.DictReader(f)), [{k: str(v) for k, v in r.items()} for r in self.rows])
        self.assertEqual(self.summary, json.loads((a.ROOT / "evidence" / "audit.json").read_text()))

    def test_no_double_count(self):
        self.assertEqual(len({(x["tx"], x["log"]) for x in self.rows}), 210)
        for label, n in [("full", 210), ("excluding_large", 209)]:
            totals = self.summary[label]
            groups = [totals["groups"][k] for k in ("same_tx", "inferred", "unresolved")]
            self.assertEqual([g["n"] for g in groups], [166, 24, n - 190])
            self.assertEqual(sum(a.Decimal(g["usd"]) for g in groups), a.Decimal(totals["usd"]))
        self.assertEqual(self.summary["burners"], 1)

    def test_boundary_and_ambiguity(self):
        windows = {r["blocks"]: r for r in self.summary["windows"]}
        self.assertEqual([windows[n]["missing"] for n in (25, 100, 214)], [3, 1, 0])
        self.assertEqual(
            [windows[300][k] for k in ("single", "competing_burns", "competing_hits")], [4, 4, 57]
        )
        self.assertEqual(windows[300]["control"]["placebo_hits"], 4)
        self.assertEqual(windows[600]["control"]["placebo_windows"], 96)
        self.assertEqual(windows[600]["changed"] + windows[600]["missing"], 0)
        self.assertGreater(windows[600]["in_band"], windows[300]["in_band"])
        self.assertEqual(
            [windows[600][k] for k in ("single", "competing_burns", "competing_hits")], [3, 4, 91]
        )
        self.assertEqual(windows[600]["control"]["placebo_hits"], 8)

    def test_incomplete_scan_fails(self):
        b = a.s.read_pin()
        _, _, targets, _ = a.s.context(b["burns"])
        chunks = json.loads(a.PIN.read_text())["chunks"]
        with self.assertRaisesRegex(ValueError, "coverage"):
            a.expand(b, targets, chunks[:-1])
        del chunks[0]["decoy_hits"]["5"]
        with self.assertRaisesRegex(ValueError, "placebo"):
            a.expand(b, targets, chunks)

    def test_clock(self):
        rows = [x for x in self.rows if x["candidate_tx"]]
        self.assertEqual(len({(x["candidate_tx"], x["candidate_log"]) for x in rows}), 24)
        self.assertEqual(sorted(x["lag_s"] for x in rows)[11:13], [216, 216])
        self.assertEqual(sum(x["lag_s"] > 300 for x in rows), 3)
        self.assertEqual(max(x["lag_s"] for x in rows), 2568)
