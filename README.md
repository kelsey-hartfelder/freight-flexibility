# Freight for Flexibility

Siting electric freight charging hubs in export-constrained renewable pockets, so
their load absorbs energy that would otherwise be curtailed.

**CEE 276D / ENERGY 176-276, Fall 2026.** Kelsey Hartfelder, Alice Zhao.
Poster session Wed 12/4, 1:30–2:50 PM.

**[OUTLINE.md](OUTLINE.md) is the project** — the research questions, the mechanism,
the approach, the metrics, the networks we use and rejected, and who is doing what.
Read it first. This file only covers how the repo works.

## Layout

```
analysis/
  build_loadshape.ipynb  charging load profile -> data/processed/charging_profile_8760.csv
  mechanism_6bus.py      mechanism figure: ISF/LODF, N-1, post-contingency loading
  curtailment_trend.py   CAISO curtailment trend chart
  screening/             pocket validation against economic curtailment + OASIS
pypsa/                  hub design model: configs, scenario matrix
workbook/               CAISO curtailment workbook (.xlsx)
data/
  raw/                  downloads, gitignored — see data/README.md
  processed/            cleaned CSVs, committed
figures/                output figures
pitch/                  10/28 deck
OUTLINE.md              the project
```

## Running

```
pip install -r requirements.txt
python analysis/mechanism_6bus.py
```

`mechanism_6bus.py` reads `Power Flow Lab/6BusCase_networkdata.xlsx` from the course
folder, which sits outside this repo.

## Working agreements

- The workbook is binary. Git stores it but cannot merge it — **one editor at a time.**
- Branch for anything that touches files the other person is working in.
- Raw downloads stay out of git. Add the source to `data/README.md` instead.
