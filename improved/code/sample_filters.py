"""The five restrictions on the sample of classified messages (PAPER lines 340 to 346).

Written from the paper (Chatterji et al., "How People Use ChatGPT", NBER Working Paper 34255,
September 2025). The authors did not publish their code. Column names are ours; they are listed
in ../codebook.md. A table of conversations goes in; each filter drops the rows it names.

1. date window: "We only include messages from May 2024 to July 2025" (PAPER line 340).
   Default window 15 May 2024 to 26 June 2025 from footnote 14 (PAPER line 320) and the
   Figure 6 note (PAPER line 544). The end date is a parameter (31 July 2025 for line 340).
2. opted out of sharing messages for model training (PAPER line 341).
3. self-reported age under 18 (PAPER line 342).
4. conversations deleted by users; accounts deactivated or banned (PAPER lines 343 to 344).
5. logged-out users (PAPER lines 345 to 346, footnote 16).

Usage as a script:
    python3 sample_filters.py IN.csv OUT.csv [--start 2024-05-15] [--end 2025-06-26]
Prints the rows dropped by each filter.
"""

import argparse

import pandas as pd

DEFAULT_START = "2024-05-15"  # footnote 14, PAPER line 320
DEFAULT_END = "2025-06-26"    # footnote 14, PAPER line 320; "July 2025" at PAPER line 340


def _flag(df, col):
    """A yes or no column read as booleans (missing counts as no)."""
    return df[col].fillna(False).astype(bool)


def in_date_window(df, start=DEFAULT_START, end=DEFAULT_END):
    d = pd.to_datetime(df["date"]).dt.normalize()
    return df[(d >= pd.Timestamp(start)) & (d <= pd.Timestamp(end))]


def drop_opted_out(df):
    return df[~_flag(df, "opted_out_training")]


def drop_under_18(df):
    return df[~_flag(df, "self_reported_under_18")]


def drop_deleted_or_banned(df):
    bad = (_flag(df, "conversation_deleted") | _flag(df, "account_deactivated")
           | _flag(df, "account_banned"))
    return df[~bad]


def drop_logged_out(df):
    return df[~_flag(df, "logged_out")]


def apply_all(df, start=DEFAULT_START, end=DEFAULT_END):
    """Apply the five filters in the paper's order. Returns (kept table, rows dropped by each)."""
    steps = [
        ("1 date window", lambda x: in_date_window(x, start, end)),
        ("2 opted out of training", drop_opted_out),
        ("3 self-reported under 18", drop_under_18),
        ("4 deleted, deactivated or banned", drop_deleted_or_banned),
        ("5 logged out", drop_logged_out),
    ]
    dropped = {}
    for name, f in steps:
        n = len(df)
        df = f(df)
        dropped[name] = n - len(df)
    return df, dropped


def main(argv=None):
    ap = argparse.ArgumentParser(description="Apply the five sample restrictions of the paper.")
    ap.add_argument("infile")
    ap.add_argument("outfile")
    ap.add_argument("--start", default=DEFAULT_START)
    ap.add_argument("--end", default=DEFAULT_END)
    a = ap.parse_args(argv)
    df = pd.read_csv(a.infile)
    kept, dropped = apply_all(df, a.start, a.end)
    kept.to_csv(a.outfile, index=False)
    for k, v in dropped.items():
        print("%s: %d dropped" % (k, v))
    print("kept: %d of %d" % (len(kept), len(df)))


if __name__ == "__main__":
    main()
