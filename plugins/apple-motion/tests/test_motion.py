"""Checks motion.py against Apple's documented spring values and the skill's formulas.

Run from the repo root: `python3 -m unittest discover plugins/apple-motion/tests`.
"""

import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/apple-motion/scripts/motion.py"
sys.path.insert(0, str(SCRIPT.parent))
import motion


def run(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, check=True).stdout


class SpringTest(unittest.TestCase):
    def test_matches_apple_spring_docs(self):
        m, k, c, zeta = motion.spring_params(0.5, 0.3)
        self.assertEqual(m, 1.0)
        self.assertAlmostEqual(k, 157.9, places=1)
        self.assertAlmostEqual(c, 17.6, places=1)
        self.assertAlmostEqual(zeta, 0.7)

    def test_negative_bounce_is_overdamped(self):
        _, _, _, zeta = motion.spring_params(0.3, -0.2)
        self.assertAlmostEqual(zeta, 1.25)

    def test_zero_bounce_never_overshoots(self):
        _, k, _, zeta = motion.spring_params(0.15, 0)
        self.assertTrue(all(motion.position(i / 1000, k, zeta) <= 1 + 1e-9 for i in range(1000)))

    def test_css_curve_starts_at_zero_and_ends_at_one(self):
        out = run("spring", "0.3", "0.1", "--points", "10")
        curve = out.split("linear(")[1].rstrip(")\n").split(", ")
        self.assertEqual((curve[0], curve[-1], len(curve)), ("0", "1", 11))


class ScaleTest(unittest.TestCase):
    def test_constant_inset(self):
        self.assertEqual(run("scale", "160", "3").strip(), "0.963")

    def test_clamped_to_range(self):
        self.assertEqual(run("scale", "20", "4").strip(), "0.900")
        self.assertEqual(run("scale", "1000", "1").strip(), "0.980")


class RubberTest(unittest.TestCase):
    def test_diminishing_and_signed(self):
        self.assertEqual(run("rubber", "100", "800").strip(), "51.46")
        self.assertEqual(run("rubber", "-300", "800").strip(), "-136.79")
        self.assertLess(float(run("rubber", "10000", "800")), 800)


if __name__ == "__main__":
    unittest.main()
