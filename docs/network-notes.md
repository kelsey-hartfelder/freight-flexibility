# The 33-bus WECC network: what it can and cannot do

File: `data/raw/elec_s75_c33_ec_lv1.0_REM-3h_E_v2.nc` (PyPSA-USA output, 8.4 MB)

Inspected 2026-11-13.

## What is in it

| | |
|---|---|
| Buses | 33 (ReEDS zones, named `p1`…`p59`) |
| **Lines** | **0** |
| Links | 134 (132 AC, 2 DC) |
| Generators | 362 |
| Storage units | 81 |
| Snapshots | 2,928 — 2024 weather year, **3-hourly** |

## Why it cannot answer Q1

**It is a transport model, not a power flow model.** Every interzonal connection is a
`Link`, and the `Line` component is empty. A Link has a capacity and a controllable
flow; it has no reactance and obeys no voltage law. With no reactances there is no
B-matrix, so there are **no injection shift factors and no LODFs**. The entire Stage 1
screen is unavailable on this network.

**California is four zones, and all three candidate pockets are one of them.**

| Zone | Centroid | Covers |
|---|---|---|
| `p8` | 41.20 N, -121.62 W | far northern CA — 0.7 TWh/yr |
| `p9` | 38.19 N, -121.76 W | central + northern CA — **109.5 TWh/yr** |
| `p10` | 34.36 N, -117.83 W | southern CA — 145.1 TWh/yr |
| `p11` | 32.91 N, -117.13 W | San Diego — 23.9 TWh/yr |

Altamont/Tesla, Westside Kern–Kings and Pacheco Pass all sit inside `p9`, together
with San Francisco, Sacramento and Diablo Canyon. At this resolution the three
pockets are the same bus and the local constraint between them does not exist.

`p9` has four real links: to `p6` (Oregon, 4,800 MW), `p8` (301 MW), `p10`
(9,328 MW) and `p12` (Nevada, 298 MW). These are interregional paths, not the
230 kV constraints the pockets actually face.

**Scale.** A 30 MW hub is about 0.0003 of `p9`'s annual load. Nothing it does will be
measurable in this model.

## What it is still good for

One figure: zonal wind and solar curtailment in `p9` and `p10` across 2024, to show
the size of the resource in context. Optional, not load-bearing.

## Consequence

Q2 does not need a large network either. A hub is a single node: charging load,
on-site solar, a battery, and a grid link with a capacity limit. Sweeping solar MW x
battery MW/MWh to find the required interconnection is a small hourly PyPSA model —
faster to build, finer in time than 3-hourly, and it answers the question directly.
PyPSA-USA is not needed for either question.
