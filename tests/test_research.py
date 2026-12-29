"""Receipt replay plus explicitly synthetic damage to in-memory copies."""

import unittest, unittest.mock, copy, subprocess, tempfile, json, gzip
from pathlib import Path
from scripts import research as r, build, route_audit as a, expanded, redemption_logger as l, controls


class Research(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.events, cls.report = r.analyze()
        cls.data = json.loads(gzip.decompress((r.E / "later.json.gz").read_bytes()))
        cls.batch = next(rec for rec in r.corroborate.cases().values() if len(expanded.candidates(rec)) > 1)

    def test_strict_and_candidate(self):
        self.assertEqual(len(self.events), 733)
        for fund, strict, extra in [("USTB", 537, 18), ("OUSG", 18, 7)]:
            i = self.report["issuer"][fund]
            self.assertEqual((i["Manager"], i["Additional candidate"]), (strict, extra))
        self.assertEqual(
            sum(x["period"] == "Original" and x["state"] == "Additional candidate" for x in self.events), 6
        )
        self.assertEqual(self.report["vault"], dict(transfers=4222233, hits=1, shared=490))

    def test_all_thresholds(self):
        later = [x for x in self.events if x["period"] != "Original" and x["usd"]]
        m = r.metric(later)
        self.assertEqual(
            [m[k] for k in ("matched", "late", "weight", "missing", "longest")], [76, 20, 47.44, 4, 3096]
        )
        self.assertEqual(r.metric(later, 0)["late"], 76)
        self.assertEqual(r.metric(later, 3600)["late"], 0)
        self.assertTrue(
            all(
                abs(float(min(x["legs"], key=lambda y: abs(float(y["delta"])))["alt"])) > 0.02
                for x in later
                if x["state"] == "Unresolved"
            )
        )

    def test_synthetic_broken_batches(self):
        m = expanded.candidates(self.batch)
        for kind in ["extra", "cross", "missing", "duplicate"]:
            rec = copy.deepcopy(self.batch)
            logs = rec["logs"]
            leg = next(x for x in logs if x["index"] == m[0]["payout_log"])
            other = next(x for x in logs if x["index"] == m[1]["payout_log"])
            if kind == "extra":
                logs.append({**leg, "index": logs[-1]["index"] + 1})
            if kind == "duplicate":
                logs.append(leg)
            if kind == "cross":
                leg["data"], other["data"] = other["data"], leg["data"]
            if kind == "missing":
                logs.remove(leg)
            with self.assertRaises(ValueError, msg=kind):
                expanded.candidates(rec)

    def test_synthetic_replay(self):
        sample = self.data["samples"][0]
        c = next(c for c in sample["chunks"] if c["transactions"])
        for kind in ["duplicate", "altered"]:
            broken = copy.deepcopy(c)
            tx = broken["transactions"][0]
            if kind == "duplicate":
                broken["transactions"].append(tx)
            else:
                tx["events"][0]["shares_raw"] += 1
            with self.assertRaises(ValueError):
                list(l.checked_transactions(broken, set()))
        self.assertTrue(
            l.summarize_chunks(sample["scope"], iter(sample["chunks"]), sample["stop"], True)["coverage"][
                "complete"
            ]
        )
        self.assertFalse(self.report["coverage"][1]["complete"])

    def test_synthetic_tied_and_early(self):
        c = dict(sender="M", recipient="R", tx="c", block=12, log_index=1)
        hit = lambda i, t: dict(sender="R", recipient=t, tx=str(i), block=i, log_index=1)
        for others in [[hit(11, "A")], [hit(13, "A"), hit(14, "B")]]:
            addr, rows = a.collisions.classify_candidates(
                [dict(credit=c, burn_block=10, gross_numerator=10**12, after_candidates=[c] + others)]
            )
            self.assertIsNone(addr)
            self.assertEqual(rows[0]["unrelated"], len(others))

    def test_empty_or_partial_manifest(self):
        for data in ["", (r.E / "audit.sha256").read_text().splitlines()[0]]:
            with self.assertRaises(ValueError):
                a.check_pins(data)

    def test_archive_holds_committed_evidence_only(self):
        # A scratch repository stands in for the checkout, with one file in each state.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            git = lambda *a: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *a],
                                            cwd=root, check=True, capture_output=True)
            for name in build.ARCHIVED:
                p = root / name if "." in name or name == "LICENSE" else root / name / "file.txt"
                p.parent.mkdir(exist_ok=True)
                p.write_text("committed")
            (root / "docs/QUALITY.md").write_text("notes")
            git("init", "-q")
            git("add", "-A")
            git("commit", "-qm", "base")
            (root / "docs/file.txt").write_text("edited")
            (root / "docs/staged.txt").write_text("staged")
            git("add", "docs/staged.txt")
            (root / "docs/stray.txt").write_text("untracked")
            with unittest.mock.patch.object(build, "ROOT", root):
                files = dict(build.archive_files())
        self.assertEqual(len(files), len(build.ARCHIVED))
        self.assertEqual(set(files.values()), {b"committed"})

    def test_archive_includes_pinned_evidence(self):
        if not (build.ROOT / ".git").exists():
            self.skipTest("the ZIP is built from a Git checkout")
        pinned = {line.split()[1] for line in (r.E / "audit.sha256").read_text().splitlines()}
        self.assertLessEqual(pinned, {name for name, _ in build.archive_files()})

    def test_interrupted_release(self):
        def fail(path):
            (path / "incomplete").touch()
            raise OSError

        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            build.publish(p, lambda _: "test")
            first = (p / "current").resolve()
            with self.assertRaises(OSError):
                build.publish(p, fail)
            self.assertEqual((p / "current").resolve(), first)

    def test_late_headers(self):
        hits = [z for c in json.loads(a.PIN.read_text())["chunks"] for z in c["hits"]]
        for z in hits:
            a.verify_hit(z, self.data)
        with self.assertRaises(ValueError):
            a.verify_hit({**hits[0], "block_hash": "synthetic"}, self.data)

    def test_period_gates(self):
        periods = self.report["periods"]
        self.assertEqual(
            [p["state"] for p in periods], ["complete", "complete", "awaiting coverage", "awaiting coverage"]
        )
        self.assertIsNone(periods[2]["counts"])
        self.assertEqual(periods[1]["counts"]["USTB"]["burns"], 446)

    def test_reordered_routed_ousg_payment(self):
        receipt = next(
            x
            for x in r.corroborate.cases().values()
            if any(y["fund"] == "OUSG" for y in expanded.candidates(x))
        )
        rec = copy.deepcopy(receipt)
        payout = expanded.candidates(rec)[0]
        leg = next(z for z in rec["logs"] if z["index"] == payout["payout_log"])
        leg["data"] = "0x" + "0" * 64
        with self.assertRaises(ValueError):
            expanded.candidates(rec)

    def test_inventory_identity_and_damage(self):
        from scripts import liquidity

        for name, anchors, n in [
            ("inventory", liquidity.anchors(), 25),
            ("standalone-stock", liquidity.standalone(), 80),
        ]:
            rows = json.loads((r.E / (name + ".json")).read_text())
            self.assertEqual(len(rows), n)
            liquidity.validate(rows, anchors, name)
            key = next(iter(rows))
            for patch in [{"hash": "synthetic"}, {"usdc_raw": -1}, {"usdc_raw": True}]:
                with self.assertRaises(ValueError):
                    liquidity.validate({**rows, key: {**rows[key], **patch}}, anchors, name)
            rows.pop(key)
            with self.assertRaises(ValueError):
                liquidity.validate(rows, anchors, name)

    def test_control_windows(self):
        chunks = json.loads((r.E / "controls.json").read_text())
        pin = a.s.read_pin()
        self.assertEqual(
            controls.stats(pin, chunks), dict(windows=24, activity=600462, any_hit=3, fixed=0, rediscovered=0)
        )
        with self.assertRaises(ValueError):
            controls.stats(pin, chunks[1:])
        with self.assertRaises(ValueError):
            controls.stats(pin, chunks + chunks[-1:])

    def test_share_precision_and_manager_legs(self):
        from decimal import Decimal

        for row in self.events:
            if row["state"] not in ("Manager", "Additional candidate"):
                continue
            self.assertEqual(len(row["legs"]), 3)
            self.assertEqual(len({row["index"], *(leg["index"] for leg in row["legs"])}), 4)
        for name, scale in [("ousg", 18), ("ustb", 6)]:
            receipt = json.loads((r.E / "kill-test.json").read_bytes())[name]["receipt"]
            event = expanded.k.classify(receipt)
            (row,) = [
                x for x in self.events if x["tx"] == receipt["hash"] and x["index"] == event["burn_log"]
            ]
            self.assertEqual(Decimal(row["shares"]).scaleb(scale), event["shares_raw"])

    def test_separate_comparator_receipts(self):
        from scripts import comparators as c

        pins = json.loads(c.PIN.read_bytes())
        for name, paid in [("USDY", "9.854564"), ("USYC", "4991.143506")]:
            case = self.report["comparators"][name]
            self.assertEqual(case["usdc"], paid)
            self.assertFalse(any(x["tx"] == case["tx"] for x in self.events))
            for index in case["logs"]:
                broken = copy.deepcopy(pins)
                leg = next(z for z in broken[name]["logs"] if z["index"] == index)
                leg["data"] = "0x" + "0" * (len(leg["data"]) - 2)
                with self.assertRaises(ValueError):
                    c.verify(broken)

    def test_weekday_samples(self):
        days = self.report["mondays"]
        self.assertEqual([x["n"] for x in days.values()], [5, 2, 3, 4])
        self.assertEqual([x["late"] for x in days.values()], [1, 0, 0, 1])
        self.assertEqual(days["2026-11-30"], self.report["timing"]["Nov 30"])
