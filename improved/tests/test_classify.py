"""Unit tests for classify.py (made-up answers)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "code"))
import classify as cl  # noqa: E402


class TestParseLabel(unittest.TestCase):
    def test_one(self):
        self.assertEqual(cl.parse_label("1"), 1)

    def test_zero(self):
        self.assertEqual(cl.parse_label("0"), 0)

    def test_white_space(self):
        self.assertEqual(cl.parse_label(" 1\n"), 1)

    def test_other(self):
        self.assertIsNone(cl.parse_label("maybe"))
        self.assertIsNone(cl.parse_label("1 (work)"))
        self.assertIsNone(cl.parse_label(""))
        self.assertIsNone(cl.parse_label(None))


class TestStub(unittest.TestCase):
    def test_call_model_raises(self):
        with self.assertRaises(cl.ModelNotAvailable) as cm:
            cl.call_model({"model": "gpt-5-mini", "messages": []})
        self.assertIn("PAPER line 391", str(cm.exception))


if __name__ == "__main__":
    unittest.main()
