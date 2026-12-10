"""Unit tests for table1.py on made-up fixtures.

The first test feeds constant daily values equal to the printed cells of Table 1 and checks that
the printed table comes back. This checks the arithmetic of the code only: the fixture is built
from the paper's own cells, so it reproduces nothing. No number here is a result."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

CODE = Path(__file__).resolve().parent.parent / "code"
sys.path.insert(0, str(CODE))
import table1 as t1  # noqa: E402

# Printed cells of Table 1 (PAPER lines 139 to 149), in millions
PRINTED = {"2024-06-26": (238, 451), "2025-06-26": (1911, 2627)}


def constant_fixture():
    """7 days per window; each day: total = printed total, and a sample of `total` messages
    (one per million) of which `nonwork` are labelled 0."""
    lab, tot = [], []
    for end, (nonwork, total) in PRINTED.items():
        for d in pd.date_range(pd.Timestamp(end) - pd.Timedelta(days=6), end):
            day = d.date().isoformat()
            tot.append({"date": day, "total": total * 1e6})
            lab += [{"date": day, "label": 0}] * nonwork
            lab += [{"date": day, "label": 1}] * (total - nonwork)
    return pd.DataFrame(lab), pd.DataFrame(tot)


class TestPrintedCells(unittest.TestCase):
    def test_arithmetic_reproduces_printed_cells(self):
        labels, totals = constant_fixture()
        text = t1.format_table(t1.build_table(labels, totals))
        self.assertIn("2024-06-26 | 238 | 53% | 213 | 47% | 451", text)
        self.assertIn("2025-06-26 | 1,911 | 73% | 716 | 27% | 2,627", text)

    def test_all_switches_agree_on_constant_days(self):
        labels, totals = constant_fixture()
        base = t1.build_table(labels, totals)
        for kw in ({"weights": "equal"}, {"share": "mean_of_daily"}):
            other = t1.build_table(labels, totals, **kw)
            pd.testing.assert_frame_equal(base, other)

    def test_script_writes_csv(self):
        labels, totals = constant_fixture()
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            labels.to_csv(tmp / "labels.csv", index=False)
            totals.to_csv(tmp / "totals.csv", index=False)
            r = subprocess.run([sys.executable, "-I", str(CODE / "table1.py"),
                                str(tmp / "labels.csv"), str(tmp / "totals.csv"),
                                str(tmp / "out")], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("2,627", r.stdout)
            self.assertTrue((tmp / "out" / "table1.csv").exists())


def varying_fixture():
    """A 7-day window with different totals and shares each day (hand-checkable numbers).
    Day k (k = 0..6): total = 100 * (k + 1); sample of 10 messages, k + 1 of them non-work
    (k + 1 = 7 is capped below 10)."""
    lab, tot = [], []
    days = pd.date_range("2024-06-20", "2024-06-26")
    for k, d in enumerate(days):
        day = d.date().isoformat()
        tot.append({"date": day, "total": 100.0 * (k + 1),
                    "total_sample_population": 50.0 * (k + 1)})
        lab += [{"date": day, "label": 0}] * (k + 1)
        lab += [{"date": day, "label": 1}] * (10 - (k + 1))
    return pd.DataFrame(lab), pd.DataFrame(tot)


class TestSwitches(unittest.TestCase):
    def setUp(self):
        self.labels, self.totals = varying_fixture()

    def row(self, **kw):
        return t1.table_row(self.labels, self.totals, "2024-06-26", **kw)

    def test_ratio_of_sums(self):
        r = self.row()
        # non-work_k = 100 (k+1) * (k+1)/10 = 10 (k+1)^2; sum over k+1 = 1..7 is 1400
        self.assertAlmostEqual(r["nonwork"], 1400 / 7)
        self.assertAlmostEqual(r["total"], 2800 / 7)
        self.assertAlmostEqual(r["nonwork_share"], 0.5)

    def test_mean_of_daily(self):
        r = self.row(share="mean_of_daily")
        self.assertAlmostEqual(r["nonwork_share"], 0.4)  # mean of 0.1 .. 0.7
        self.assertAlmostEqual(r["nonwork"], 1400 / 7)    # counts do not change

    def test_equal_weights(self):
        r = self.row(weights="equal")
        self.assertAlmostEqual(r["nonwork_share"], 28 / 70)
        self.assertAlmostEqual(r["nonwork"], 0.4 * 400)

    def test_sample_population_totals(self):
        r = self.row(totals_kind="sample_population")
        self.assertAlmostEqual(r["total"], 1400 / 7)
        self.assertAlmostEqual(r["nonwork_share"], 0.5)

    def test_missing_total_column(self):
        with self.assertRaises(KeyError):
            t1.table_row(self.labels, self.totals.drop(columns="total_sample_population"),
                         "2024-06-26", totals_kind="sample_population")

    def test_missing_day(self):
        with self.assertRaises(ValueError):
            t1.table_row(self.labels, self.totals.iloc[1:], "2024-06-26")

    def test_missing_labels_dropped(self):
        extra = pd.DataFrame([{"date": "2024-06-20", "label": None}] * 5)
        r = t1.table_row(pd.concat([self.labels, extra]), self.totals, "2024-06-26")
        self.assertAlmostEqual(r["nonwork_share"], 0.5)
        self.assertEqual(r["sampled_messages"], 70)


class TestSamplingRate(unittest.TestCase):
    def test_constant_rate_within_day_changes_nothing(self):
        labels, totals = varying_fixture()
        rates = {d: 0.01 * (i + 1) for i, d in enumerate(sorted(labels.date.unique()))}
        with_rate = labels.assign(sampling_rate=labels.date.map(rates))
        pd.testing.assert_frame_equal(t1.build_table(labels, totals, ["2024-06-26"]),
                                      t1.build_table(with_rate, totals, ["2024-06-26"]))

    def test_rate_within_day(self):
        # one day, two messages: a non-work one sampled at rate 0.5 and a work one at rate 1.0
        labels = pd.DataFrame({"date": ["2024-06-26", "2024-06-26"], "label": [0, 1],
                               "sampling_rate": [0.5, 1.0]})
        sh = t1.daily_shares(labels)
        self.assertAlmostEqual(sh.iloc[0], 2 / 3)


if __name__ == "__main__":
    unittest.main()
