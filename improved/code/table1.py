"""Assemble Table 1 of the paper from labelled sampled messages and exact daily totals.

Written from the paper (Chatterji et al., "How People Use ChatGPT", NBER Working Paper 34255,
September 2025; Table 1 on PDF p. 4, PAPER lines 132 to 156). The authors did not publish their
code or data; both inputs are internal to OpenAI, so this script has never been run on them.

Inputs (column names are ours, see ../codebook.md):
- labels CSV: one row per sampled user message: date, label (1 work, 0 non-work, empty if the
  model's answer was not acceptable), and an optional sampling_rate.
- totals CSV: one row per day: date, total (exact messages from all consumer plans, PAPER line
  151), and an optional total_sample_population (the same count with the sample's exclusions).

Method:
- Daily non-work share from the labelled sample, with weights (switch --weights).
- Daily non-work count = daily total times daily non-work share; work = total minus non-work
  ("Daily counts of work and non-work related messages are estimated by classifying a random
  sample of conversations from that day", PAPER line 152).
- Reported values are 7-day averages ending on 26 June 2024 and 26 June 2025 (PAPER lines 155
  to 156). Counts are averaged over the 7 days; the share is set by --share.
- Rows with a missing label are dropped from the share (our choice; the paper does not say).

Switches, with defaults:
--weights day_total   PAPER lines 347 to 348 ("adjust our sampling weights to maintain a fixed
                      ratio with aggregate messages sent") and line 544 ("reweighted to reflect
                      total message volumes on a given day"). Each day's weights sum to its
                      exact total: equal weights within a day. If the labels have a
                      sampling_rate column, weight 1 / rate within the day, then rescale to the
                      day total (our refinement; same table when the rate is constant within a
                      day). The paper gives no formula.
          equal       equal weights across all days: the share is pooled over the window's
                      sampled messages, then applied to the mean total.
--totals all_consumer PAPER line 151: "exact measurements of message volume from all consumer
                      plans".
         sample_population  totals with the sample's exclusions (PAPER lines 153 to 155); the
                      paper does not say which one Table 1 uses.
--share ratio_of_sums the share is the 7-day mean non-work count over the 7-day mean total, so
                      that the printed share agrees with the printed counts (PAPER lines 139 to
                      149).
        mean_of_daily the mean of the 7 daily shares (the smoothing of PAPER line 155 applied to
                      the shares).

Usage:
    python3 table1.py LABELS.csv TOTALS.csv OUTDIR [--end-dates 2024-06-26 2025-06-26]
Writes OUTDIR/table1.csv and prints the table in millions.
"""

import argparse
from pathlib import Path

import pandas as pd

END_DATES = ("2024-06-26", "2025-06-26")  # PAPER lines 155 to 156
WINDOW_DAYS = 7                           # PAPER line 155
TOTAL_COLUMNS = {"all_consumer": "total", "sample_population": "total_sample_population"}


def _days(df):
    return pd.to_datetime(df["date"]).dt.normalize()


def daily_shares(labels):
    """Non-work share of each day, weighted within the day (default weights).

    With a sampling_rate column each message counts 1 / rate; otherwise all count the same.
    Rescaling each day's weights to its exact total does not change the day's share, so the
    share is all the default weighting needs."""
    lab = labels.dropna(subset=["label"]).copy()
    lab["day"] = _days(lab)
    if "sampling_rate" in lab.columns and lab["sampling_rate"].notna().all():
        lab["w"] = 1.0 / lab["sampling_rate"].astype(float)
    else:
        lab["w"] = 1.0
    lab["w_nonwork"] = lab["w"] * (lab["label"].astype(int) == 0)
    g = lab.groupby("day")[["w", "w_nonwork"]].sum()
    return (g["w_nonwork"] / g["w"]).rename("nonwork_share")


def table_row(labels, totals, end_date, weights="day_total", totals_kind="all_consumer",
              share="ratio_of_sums", window_days=WINDOW_DAYS):
    """One row of Table 1 for the window of `window_days` days ending on `end_date`."""
    end = pd.Timestamp(end_date)
    days = pd.date_range(end - pd.Timedelta(days=window_days - 1), end, freq="D")
    col = TOTAL_COLUMNS[totals_kind]
    tot = totals.assign(day=_days(totals)).set_index("day")
    if col not in tot.columns:
        raise KeyError("totals file has no column %r (switch --totals %s)" % (col, totals_kind))
    missing = [d.date().isoformat() for d in days if d not in tot.index]
    if missing:
        raise ValueError("no daily total for %s" % ", ".join(missing))
    total_d = tot.loc[days, col].astype(float)

    lab = labels.dropna(subset=["label"])
    in_win = lab[_days(lab).isin(days)]
    if weights == "day_total":
        sh = daily_shares(in_win)
        gaps = [d.date().isoformat() for d in days if d not in sh.index]
        if gaps:
            raise ValueError("no labelled message on %s" % ", ".join(gaps))
        sh = sh.loc[days]
        nonwork_d = total_d.values * sh.values
        nonwork = nonwork_d.mean()
        total = total_d.mean()
        if share == "ratio_of_sums":
            s = nonwork / total
        elif share == "mean_of_daily":
            s = sh.mean()
        else:
            raise ValueError("share must be ratio_of_sums or mean_of_daily")
    elif weights == "equal":
        if len(in_win) == 0:
            raise ValueError("no labelled message in the window")
        s = (in_win["label"].astype(int) == 0).mean()
        total = total_d.mean()
        nonwork = s * total
    else:
        raise ValueError("weights must be day_total or equal")
    return {"end_date": end.date().isoformat(), "nonwork": nonwork, "nonwork_share": s,
            "work": total - nonwork, "work_share": 1 - s, "total": total,
            "sampled_messages": len(in_win)}


def build_table(labels, totals, end_dates=END_DATES, **switches):
    return pd.DataFrame([table_row(labels, totals, d, **switches) for d in end_dates])


def _round(x):
    return int(x + 0.5) if x >= 0 else -int(-x + 0.5)


def format_table(t):
    """The table as the paper prints it: millions with thousands separators, whole percents."""
    lines = ["Window ending | Non-Work (M) | (%) | Work (M) | (%) | Total Messages (M)"]
    for r in t.itertuples():
        lines.append("%s | %s | %d%% | %s | %d%% | %s" % (
            r.end_date, format(_round(r.nonwork / 1e6), ","), _round(100 * r.nonwork_share),
            format(_round(r.work / 1e6), ","), _round(100 * r.work_share),
            format(_round(r.total / 1e6), ",")))
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Assemble Table 1 of the paper.")
    ap.add_argument("labels", help="CSV: date, label, optional sampling_rate")
    ap.add_argument("totals", help="CSV: date, total, optional total_sample_population")
    ap.add_argument("outdir", help="folder for table1.csv")
    ap.add_argument("--end-dates", nargs="+", default=list(END_DATES))
    ap.add_argument("--window-days", type=int, default=WINDOW_DAYS)
    ap.add_argument("--weights", default="day_total", choices=["day_total", "equal"])
    ap.add_argument("--totals", dest="totals_kind", default="all_consumer",
                    choices=list(TOTAL_COLUMNS))
    ap.add_argument("--share", default="ratio_of_sums", choices=["ratio_of_sums", "mean_of_daily"])
    a = ap.parse_args(argv)
    t = build_table(pd.read_csv(a.labels), pd.read_csv(a.totals), a.end_dates,
                    weights=a.weights, totals_kind=a.totals_kind, share=a.share,
                    window_days=a.window_days)
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    t.to_csv(out / "table1.csv", index=False)
    print(format_table(t))


if __name__ == "__main__":
    main()
