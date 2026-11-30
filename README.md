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
  build_loadshape.ipynb          charging load profiles (food, warehouse, beverage)
  network_screen.ipynb           WECC240 shift-factor screen (Q1)
  network.py, storage_sizing.py, cooptimize.py, freight.py, scaling.py, constraints.py
                                 shared code for the notebooks below
  screening/                     economic-curtailment screen, node master table
  site_selection.ipynb           three gates, Rankings A and B
  stage2_*.ipynb                 battery sizing, value, outage pockets, duty-cycle sensitivity
  stage3_*.ipynb                 N-1, binding constraints, co-optimisation, adequacy
  scaling.ipynb, freight_faf5.ipynb, siting_vs_status_quo.ipynb
  poster_figures.py              the four poster figures -> figures/poster/
  mechanism_6bus.py, curtailment_trend.py, style.py
data/
  raw/                           downloads, gitignored — see data/README.md
  processed/                     results CSVs, committed
figures/                         full-record figures; poster/ holds the poster set (see figures/README.md)
pitch/                           10/28 deck
OUTLINE.md                       the project
```

## Running

```
pip install -r requirements.txt
python analysis/mechanism_6bus.py
```

`mechanism_6bus.py` reads `Power Flow Lab/6BusCase_networkdata.xlsx` from the course
folder, which sits outside this repo.

## Working agreements

- Excel workbooks (`data/economic_curtailment_nodes.xlsx`, the screening workbook) are binary. Git stores them but cannot merge them — **one editor at a time.**
- Branch for anything that touches files the other person is working in.
- Raw downloads stay out of git. Add the source to `data/README.md` instead.
