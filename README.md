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

## How the work splits

| Track | System | Answers | Owner |
|---|---|---|---|
| **Screening** | Real CAISO data | *Which pocket*: curtailment x freight x grid access | Alice |
| **Siting** | **WECC240**, DC power flow | *Which bus*: ISF sign, N-1, post-contingency loading | Kelsey |
| **Hub design** | Single-node PyPSA, hourly | *What to build*: solar MW x battery MW/MWh -> required interconnection | Alice |

`analysis/mechanism_6bus.py` stays as the clean teaching figure for the poster —
94.4% base, 71.8% at the favourable node, 104.9% at the unfavourable one. Principle on
a small network, application on WECC240.

**WECC240** (`data/raw/wecc240[4].m`) is a reduced 243-bus model of the Western
Interconnection supplied by the professor. Area 2 is California (142 buses, 45.1 GW),
all three candidate pockets are distinct named buses, and Path 15 is explicitly
modelled as Los Banos - Gates - Midway. Read `docs/network-notes.md` before using it:
nine branches have zero reactance, `rateA` is empty, and there is no belly hour in the
snapshot.

Networks considered and rejected — RTS-GMLC, the 33-bus PyPSA-USA file, the synthetic
Texas case — are recorded in `docs/network-notes.md` so we do not revisit them.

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
