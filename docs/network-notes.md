# Network notes

What each candidate network can and cannot do. Recorded so we do not revisit decisions.

---

# WECC240 — the one we use

File: `data/raw/wecc240[4].m`. Supplied by the professor. Inspected 2026-11-13.

Reduced 243-bus model of the Western Interconnection, converted from PSS/E by
MATPOWER 5.1 ("SIMPLIFIED WECC240 MODEL: PRELIMINARY DRAFT, RESEARCH ONLY", PSERC
project M21). 451 branches, 230 generators, `mpc.bus_name` present.

| Area | Buses | Load |
|---|---|---|
| 1 — Southwest | 28 | 32.3 GW |
| **2 — California** | **142** | **45.1 GW** |
| 3 — Northwest / Rockies | 73 | 65.2 GW |

## The pockets resolve

| Pocket | Buses |
|---|---|
| Altamont / Tesla | `TESLA` 500 (3903), `TESLA` 230 (3923), `TRACY` 500 (8002), `TRACYPMP` 230 (8005), `NEWARK` 230 (3203) |
| Westside Kern-Kings | `MIDWAY` 500 (3803), `MIDWAY` 230 (3805), `MIDWAY1`-`MIDWAY6` 500 kV (3892-3897) |
| Pacheco / Los Banos | `LOSBANOS` 500 (3901), `LOSBANOS` 230 (3917), `GATES` 500/230, `PANOCHE` 230, `MOSSLAND`, `METCALF` |

**Path 15 is explicitly modelled** as Los Banos - Gates - Midway, which is the
constraint behind two of the three pockets.

## Three things to fix first

1. **Nine branches have `x = 0`** — zero-impedance jumpers. `1/x` blows up the
   B-matrix. Merge the bus pairs or substitute 1e-5 pu.
2. **`rateA` is zero everywhere.** The PSS/E conversion did not populate normal
   ratings. Use `rateC` (short-term emergency, 250-3,600 MVA, on 172 of 236 California
   transmission branches) — which matches our "% of emergency rating" metric anyway.
   64 branches have no rating and cannot be monitored in the N-1 screen.
3. **No belly hour.** Single heavy-load snapshot, 142.7 GW total. Construct the
   high-solar / low-load condition the way `analysis/mechanism_6bus.py` does.

## Caveat to state on the poster

A reduced model equivalences buses, so a shift factor refers to an equivalent node,
not a physical busbar. The header says preliminary draft, research only.

---

# Rejected: the 33-bus PyPSA-USA network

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

---

# Rejected: others

| Candidate | Why not |
|---|---|
| RTS-GMLC | 73-bus, synthetic-Southwest geography. WECC240 is the real network with real California substations. |
| `case_ACTIVSg2000` | Synthetic 2000-bus Texas grid, bundled with MATPOWER 7.1. No California. It is the example the professor listed as an aside, not WECC240. |
