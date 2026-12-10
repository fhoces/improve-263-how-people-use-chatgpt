"""Unit tests for sample_filters.py on a made-up fixture: each filter must drop exactly the rows
marked for it, and nothing else."""

import sys
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "code"))
import sample_filters as sf  # noqa: E402


def fixture():
    # one clean row inside the window, plus one row marked for each reason
    rows = [
        # id, date, opted_out, under_18, deleted, deactivated, banned, logged_out, marked
        ("ok1", "2024-06-01", 0, 0, 0, 0, 0, 0, ""),
        ("ok2", "2025-06-26", 0, 0, 0, 0, 0, 0, ""),
        ("early", "2024-05-14", 0, 0, 0, 0, 0, 0, "1"),
        ("late", "2025-07-15", 0, 0, 0, 0, 0, 0, "1"),
        ("opt", "2024-09-01", 1, 0, 0, 0, 0, 0, "2"),
        ("kid", "2024-09-01", 0, 1, 0, 0, 0, 0, "3"),
        ("del", "2024-09-01", 0, 0, 1, 0, 0, 0, "4"),
        ("deact", "2024-09-01", 0, 0, 0, 1, 0, 0, "4"),
        ("ban", "2024-09-01", 0, 0, 0, 0, 1, 0, "4"),
        ("out", "2024-09-01", 0, 0, 0, 0, 0, 1, "5"),
    ]
    cols = ["conversation_id", "date", "opted_out_training", "self_reported_under_18",
            "conversation_deleted", "account_deactivated", "account_banned", "logged_out",
            "marked"]
    return pd.DataFrame(rows, columns=cols)


class TestFilters(unittest.TestCase):
    def setUp(self):
        self.df = fixture()

    def _check(self, out, mark):
        gone = set(self.df.conversation_id) - set(out.conversation_id)
        want = set(self.df.loc[self.df.marked == mark, "conversation_id"])
        self.assertEqual(gone, want)

    def test_date_window(self):
        self._check(sf.in_date_window(self.df), "1")

    def test_date_window_july_end(self):
        out = sf.in_date_window(self.df, end="2025-07-31")
        self.assertIn("late", set(out.conversation_id))
        self.assertNotIn("early", set(out.conversation_id))

    def test_opted_out(self):
        self._check(sf.drop_opted_out(self.df), "2")

    def test_under_18(self):
        self._check(sf.drop_under_18(self.df), "3")

    def test_deleted_or_banned(self):
        self._check(sf.drop_deleted_or_banned(self.df), "4")

    def test_logged_out(self):
        self._check(sf.drop_logged_out(self.df), "5")

    def test_all(self):
        kept, dropped = sf.apply_all(self.df)
        self.assertEqual(sorted(kept.conversation_id), ["ok1", "ok2"])
        self.assertEqual(list(dropped.values()), [2, 1, 1, 3, 1])


if __name__ == "__main__":
    unittest.main()
