"""
Need slide: CAISO monthly wind and solar curtailment, May 2014 - September 2026,
with the April 2026 record flagged against all of 2014-2018 combined.

Data: CAISO's "Wind and solar curtailment totals by month" chart download,
  https://www.caiso.com/content/charts/curtailments-monthly.csv
linked from https://www.caiso.com/about/our-business/managing-the-evolving-grid

Note the older production-and-curtailments-data-*.xlsx report was discontinued
on 6/1/2025, so this CSV is the live monthly series. A copy is kept in
Project/data/processed/; pass --refresh to re-download it.

Run:  python3 curtailment_trend.py [--refresh]
"""

import sys
import urllib.request
import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data" / "processed" / "caiso_curtailment_monthly.csv"
FIGS = HERE.parent / "figures"
URL = "https://www.caiso.com/content/charts/curtailments-monthly.csv"

FLAG_YEAR, FLAG_MONTH = 2026, 4        # the record month
ERA = (2014, 2018)                     # the period it is compared against

import style
from style import SAND, INK, LINE, SURF, MUTED, FAINT

style.apply()


def load(refresh=False):
    if refresh or not DATA.exists():
        DATA.parent.mkdir(exist_ok=True)
        print(f"downloading {URL}")
        urllib.request.urlretrieve(URL, DATA)

    # header is: Date, Wind and solar curtailment, <as-of date>
    df = pd.read_csv(DATA, encoding="utf-8-sig", usecols=[0, 1],
                     names=["date", "mwh"], header=0)
    df = df.dropna(subset=["date"])
    df["date"] = pd.to_datetime(df["date"], format="%m/%d/%Y")
    df["gwh"] = df["mwh"].astype(float) / 1000.0
    return df.sort_values("date").reset_index(drop=True)


def main():
    df = load(refresh="--refresh" in sys.argv)

    flag = df[(df.date.dt.year == FLAG_YEAR) & (df.date.dt.month == FLAG_MONTH)].iloc[0]
    era = df[df.date.dt.year.between(*ERA)]
    era_total = era.gwh.sum()
    by_year = df.groupby(df.date.dt.year).gwh.sum()
    ytd_year = int(df.date.dt.year.max())
    ytd = by_year[ytd_year]
    prev_full = by_year[ytd_year - 1]
    last_month = df.date.max()

    print(f"series: {df.date.min():%b %Y} to {last_month:%b %Y}, {len(df)} months")
    print(f"{FLAG_YEAR}-{FLAG_MONTH:02d}: {flag.gwh:,.0f} GWh"
          f"  (max month = {df.loc[df.gwh.idxmax(), 'date']:%b %Y})")
    print(f"{ERA[0]}-{ERA[1]} combined: {era_total:,.0f} GWh")
    print(f"{ytd_year} through {last_month:%b}: {ytd/1000:,.2f} TWh"
          f"   vs {ytd_year-1} full year {prev_full/1000:,.2f} TWh"
          f"  ({ytd/prev_full:.2f}x)")

    fig, ax = plt.subplots(figsize=(13.33, 5.9))
    fig.subplots_adjust(left=0.065, right=0.975, top=0.855, bottom=0.145)

    is_flag = (df.date.dt.year == FLAG_YEAR) & (df.date.dt.month == FLAG_MONTH)
    ax.bar(df.date, df.gwh, width=24,
           color=np.where(is_flag, INK, SAND), zorder=3)

    # the five-year span the record month is measured against
    span_lo = pd.Timestamp(ERA[0], 1, 1)
    span_hi = pd.Timestamp(ERA[1], 12, 31)
    ax.hlines(era_total, span_lo, df.date.max() + pd.Timedelta(days=40),
              color=INK, lw=1.5, ls=(0, (6, 4)), zorder=4)
    ax.text(pd.Timestamp(2014, 6, 1), era_total + 52,
            f"all of {ERA[0]}–{ERA[1]} combined: {era_total:,.0f} GWh",
            fontsize=11.5, color=INK, fontweight="bold", va="bottom")

    # bracket under the five years that total is drawn from
    bl, bh = pd.Timestamp(2014, 5, 1), pd.Timestamp(2018, 12, 1)
    ax.plot([bl, bh], [172, 172], color=MUTED, lw=1.3, zorder=4)
    for d in (bl, bh):
        ax.plot([d, d], [122, 172], color=MUTED, lw=1.3, zorder=4)
    ax.text(pd.Timestamp(2016, 8, 1), 112, f"{ERA[0]}–{ERA[1]}",
            fontsize=10.5, color=MUTED, ha="center", va="top")

    # the record month
    ax.annotate(f"April {FLAG_YEAR}\n{flag.gwh:,.0f} GWh in one month",
                xy=(flag.date - pd.Timedelta(days=14), flag.gwh + 8),
                xytext=(pd.Timestamp(2025, 11, 1), 1812),
                fontsize=12.5, color=INK, fontweight="bold",
                ha="right", va="top", linespacing=1.45,
                arrowprops=dict(arrowstyle="-", color=INK, lw=1.5))

    ax.set_ylim(0, 1830)
    ax.set_xlim(pd.Timestamp(2014, 1, 1), pd.Timestamp(2027, 2, 1))
    ax.set_yticks(range(0, 1601, 400))
    ax.set_yticklabels([f"{v:,}" for v in range(0, 1601, 400)], fontsize=10)
    ax.set_ylabel("GWh curtailed per month", fontsize=10.5, color=MUTED, labelpad=10)
    ax.set_xticks([pd.Timestamp(y, 1, 1) for y in range(2014, 2027)])
    ax.set_xticklabels([str(y) for y in range(2014, 2027)], fontsize=10)
    ax.yaxis.grid(True, color=LINE, lw=1.0, zorder=0)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(LINE)
    ax.tick_params(axis="both", length=0)

    style.title(fig, 0.065, 0.925, "CAISO Wind and Solar Curtailment By Month")
    fig.text(0.065, 0.035,
             "Source: CAISO, “Wind and solar curtailment totals by month” "
             "(caiso.com/content/charts/curtailments-monthly.csv), retrieved "
             f"27 Oct 2026. Series begins May 2014.",
             fontsize=8.5, color=FAINT, va="bottom")

    for f in style.save(fig, FIGS / "curtailment_trend"):
        print(f"wrote {f}")


if __name__ == "__main__":
    main()
