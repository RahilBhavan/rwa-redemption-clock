"""Check the lag card's data, copy and layout rules (needs matplotlib, see requirements-figure.txt)."""
from importlib.util import find_spec
import struct
import tempfile
from pathlib import Path
import unittest

if find_spec("matplotlib") is None or find_spec("fontTools") is None:
    raise unittest.SkipTest("matplotlib and fonttools are not installed")

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from matplotlib.font_manager import FontProperties

from scripts import figure


class CardTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.minutes, cls.standalone = figure.lags_minutes()
        cls.directory = tempfile.TemporaryDirectory()
        path = Path(cls.directory.name) / "Archivo-850.ttf"
        with TTFont(figure.FONT_DIR / "Archivo-VF.ttf") as variable:
            instantiateVariableFont(variable, {"wght": 850}, inplace=True).save(path)
        cls.heading = FontProperties(fname=path)
        cls.font = FontProperties(fname=figure.FONT_DIR / "IBMPlexSans-Regular.ttf")

    @classmethod
    def tearDownClass(cls):
        cls.directory.cleanup()

    def render(self, minutes=None, standalone=None):
        return figure.render(minutes or self.minutes, standalone or self.standalone, self.font, self.heading)

    def test_card_passes_its_own_check_with_the_pinned_report(self):
        fig, parts = self.render()
        figure.check(fig, parts, self.minutes, self.standalone)
        self.assertEqual(len(self.minutes), 24)
        self.assertEqual((min(self.minutes), max(self.minutes)), (3.0, 2568 / 60))
        self.assertIn("3–43 min", parts["words"]["title"])
        self.assertEqual(parts["words"]["median"], "Median 3.6 min")

    def test_copy_is_built_from_the_data_not_typed(self):
        words = figure.copy_for([5.0, 12.4, 61.0], {"unique_matches": 3, "targets": 3})
        self.assertIn("5–61 min", words["title"])
        self.assertEqual(words["median"], "Median 12.4 min")
        self.assertEqual(words["subtitle"], "3 of 3 burns paired")

    def test_check_rejects_copy_or_data_that_drifts_from_the_report(self):
        fig, parts = self.render()
        parts["title"].set_text(parts["title"].get_text().replace("43", "30"))
        parts["words"]["title"] = parts["words"]["title"].replace("43", "30")
        with self.assertRaisesRegex(ValueError, "Title range"):
            figure.check(fig, parts, self.minutes, self.standalone)
        fig, parts = self.render()
        with self.assertRaisesRegex(ValueError, "Subtitle or median label"):
            figure.check(fig, parts, self.minutes, {**self.standalone, "unique_matches": 23})
        fig, parts = self.render()
        with self.assertRaises(AssertionError):
            figure.check(fig, parts, [*self.minutes[:-1], self.minutes[-1] + 1], self.standalone)

    def test_lag_outside_the_axis_is_rejected(self):
        wide = [*self.minutes[:-1], figure.X_MAX + 1]
        fig, parts = self.render(wide)
        with self.assertRaisesRegex(ValueError, "outside the axis"):
            figure.check(fig, parts, wide, self.standalone)

    def test_swarm_stacks_only_dots_that_would_touch(self):
        self.assertEqual(figure.swarm([3.0, 3.0, 3.0], 1000, 20), [0, 1, 2])
        self.assertEqual(figure.swarm([3.0, 40.0], 1000, 20), [0, 0])

    def test_committed_card_is_the_expected_size(self):
        header = Path("evidence/burn-to-usdc.png").read_bytes()[16:24]
        self.assertEqual(struct.unpack(">II", header), (1200, 675))


if __name__ == "__main__":
    unittest.main()
