# Freight for Flexibility

Siting electric freight charging hubs in export-constrained renewable pockets, so
their load absorbs energy that would otherwise be curtailed.

**CEE 276D / ENERGY 176-276, Fall 2026.** Kelsey Hartfelder, Alice Zhao.
Poster session Wed 12/4, 1:30–2:50 PM.

## The two questions

**Q1 — Where should hubs go?** A load sited where the shift factor is favourable
*unloads* a constrained line instead of loading it. L7 says a well-placed generator
relieves a constraint; the mirror is that a well-placed load does too.

**Q2 — What should be built there?** Co-located solar and battery shrink the grid
connection a hub needs, which lowers interconnection cost and widens where hubs can
go at all.

## Three tracks, and why

No public model of the CAISO network has real topology, so the physics argument and
the real-geography argument have to be made on different systems. We do both and say
so.

| Track | System | Answers | Owner |
|---|---|---|---|
| **Mechanism** | 6-bus case, DC power flow | *Why* siting matters: ISF sign, N-1, post-contingency loading | Kelsey |
| **Screening** | Real CAISO data, no network model | *Which pocket*: curtailment x freight x grid access | Alice |
| **Hub design** | Single-node PyPSA, hourly | *What to build*: solar MW x battery MW/MWh -> required interconnection | Alice |

A fourth, optional layer — the 33-bus WECC network in `data/` — gives zonal context
only. It is a transport model (links, no lines, no reactances) and all three candidate
pockets fall inside one bus, `p9`. It cannot produce shift factors, contingency
analysis, or a siting result. See `docs/network-notes.md`.

## Layout

```
analysis/
  mechanism_6bus.py     mechanism figure: ISF/LODF, N-1, post-contingency loading
  curtailment_trend.py  CAISO curtailment trend chart
  screening/            pocket validation against economic curtailment + OASIS
pypsa/                  hub design model: configs, scenario matrix
workbook/               CAISO curtailment workbook (.xlsx)
data/
  raw/                  downloads, gitignored — see data/README.md
  processed/            cleaned CSVs, committed
figures/                output figures
docs/                   notes and decisions
OUTLINE.md              the project outline
```

## Running

```
pip install -r requirements.txt
python analysis/mechanism_6bus.py
```

`mechanism_6bus.py` reads `Power Flow Lab/6BusCase_networkdata.xlsx` from the course
folder, which is outside this repo.

## Conventions

- The workbook is binary; git stores it but cannot merge it. **One editor at a time.**
- Report results as **before / with load / with remedy**, and label violations
  **caused** vs. **inherited** (L12 section 5).
- Reliability is a pass/fail gate, not a benefit.
- Say "export-constrained", never "LCA" — a Local Capacity Area is import-constrained
  and means the opposite.
