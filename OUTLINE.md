# Project Outline — Freight Charging Hubs in Export-Constrained Pockets

*ENERGY 176/276 · Fall 2026 · K. Hartfelder + A. Zhao*

*Last updated 2026-11-13. Repo: `github.com/kelsey-hartfelder/freight-flexibility`*

**Deadlines.** Pitch slides and presentation — **delivered 10/28**. Poster session
**Wed 12/4, 1:30–2:50 PM, Packard / Bytes Cafe**.

**Pitch rubric (20 pts).** Need 4 · Approach 6 · Benefit 4 · Collaboration 3 ·
Presentation 3. Approach is the heaviest line.

---

## 1. The two research questions

**Q1 — Where.**
> Where along a freight corridor should charging hubs go, so that their load lands
> inside export-constrained pockets and absorbs renewable energy that would otherwise
> be curtailed?

**Q2 — What to build there.**
> How can co-located solar and battery storage at a freight charging hub reduce peak
> demand and interconnection needs, while maintaining grid reliability?

Q1 picks the site. Q2 sizes the equipment. Together they answer: *what do you build,
and where?*

### Reliability is a constraint, not a benefit

We are **maintaining** reliability, not improving it. This matters for how results are
reported:

- Reliability checks are **pass/fail gates** on each candidate design.
- A design that fails N-1 is rejected, not scored lower.
- The benefits we quantify are about **interconnection, peak demand, and capital**.

So reliability metrics answer "does this make things worse?" They are not the
headline numbers.

---

## 2. The idea

### Thesis

> Curtailment is a **transmission and timing** problem, not a surplus-energy problem.
> Renewables get curtailed when a solar-rich pocket is *export-constrained* — the line
> out of the pocket hits its limit. Put load **inside** that pocket and the energy is
> used locally, without touching the constrained line.

### The mechanism

From [L7 — Shift Factors](../Study/L7-ShiftFactorsPlanning.md): a 1 MW injection at
node $n$ changes flow on line $l$ by the shift factor $\psi_{l,n}$. A 1 MW
**withdrawal** changes it by $-\psi_{l,n}$.

L7 says a well-sited *generator* can relieve a constraint instead of worsening it. The
mirror image is our project: **a well-sited load relieves a constraint too.**

So the siting rule is not "where there is sun." It is: **where the shift factor on the
binding line has the sign that unloads it, during the hours it binds, near real
freight demand.**

### The number this produces

**Post-contingency loading on the binding line**, base vs. each candidate, as a % of
emergency rating — e.g. *98% → 91%*.

This is the mechanism made measurable, so it belongs with the mechanism rather than in
the benefit table. Under a *maintaining*-reliability scope we report the freed margin
as evidence that siting works; we do not claim it as a benefit.

### The hub has three parts

| Part | Flexible? | Role |
|---|---|---|
| **Charging load** | No — driven by truck arrivals | Taken as given |
| **On-site solar** | No | Reduces grid draw |
| **Battery** | **Yes** | Decouples grid draw from truck demand |

The battery is what makes the hub's **grid draw** flexible even though **truck demand**
is not. We do not assume trucks will wait.

### Keep two mechanisms separate

A reviewer will catch this if we blur it:

- **Curtailment absorbed** = battery charging **from the grid** during belly hours.
- **Interconnection reduced** = on-site solar + battery buffering.

On-site solar does **not** absorb grid curtailment. It reduces grid draw. Adding solar
to an already solar-saturated pocket does not help the surplus unless it is consumed
on site.

### What the battery is actually for

**The Altamont pocket is wind, not solar.** The curtailed resources are Mulqueeney
Ranch (~80 MW, Brookfield — its substation sits beside PG&E's **Tesla** substation),
Vasco Winds (~78 MW, NextEra) and Golden Hills, inside an Altamont Pass fleet of
roughly 576 MW. So the midday-solar-belly framing from the pitch does not describe
this pocket and should not be used for it.

**Wind barely has a daily cycle, and that changes the argument.** In the 2024 PyPSA-USA
profiles for central and northern California, wind runs from a trough of CF 0.08 at
07:00 to a peak of 0.16 at 19:00 — a **1.95× swing**, against solar going from 3,191 MW
to zero. A 2025 *Wind Energy Science* study attributes Altamont's output to the sea
breeze and terrain speedup, strongest in the afternoon, which matches.

So the hub's value here is **not** hour-matching. It is persistence. Alice's duration
curves show pocket curtailment arriving in flat-topped, multi-day blocks — which is
what a transmission-constrained *wind* pocket looks like. A battery fills on the first
day of a block and then has nowhere to put the next day's surplus. A charging hub
absorbs every day the block lasts.

**That splits the two jobs cleanly:**

| | What absorbs the curtailment | What shrinks the interconnection |
|---|---|---|
| Wind pocket | **the charging load itself**, continuously across a multi-day block | the battery, shaving the hub's own peak |
| Solar pocket | the battery, time-shifting into the midday belly | the battery, same asset doing both |

In a wind pocket the battery is mainly an **interconnection-reduction device**, not a
curtailment-absorption device. Say which job it is doing; do not let one argument
borrow the other's evidence.

*Caveats: the diurnal shapes are zonal (all of central and northern California, not
Altamont alone), 3-hourly, 2024, and the zonal wind CF of 0.12 is low for real wind —
treat the shape as indicative and the level as unreliable. CAISO hourly generation for
the Altamont area would firm this up.*

### First network result (2026-11-15)

`analysis/network_screen.ipynb`, on WECC240. **No dispatch is assumed.** Shift factors
are network geometry, and flow direction on a pocket's export lines follows from the
definition of an export-constrained pocket rather than from a chosen hour.

Relief per MW of hub load on each pocket's own export corridor, positive = relieves:

| Hub at | Altamont corridor | Westside Kern corridor | Pacheco corridor |
|---|---|---|---|
| **`TESLA` 230** (in Altamont) | **+0.048** | +0.010 | −0.001 |
| **`MIDWAY` 230** (in Westside Kern) | −0.006 | **+0.158** | +0.005 |
| **`LOSBANOS` 230** (in Pacheco) | −0.006 | +0.012 | **+0.100** |
| `METCALF` 230 (status quo) | +0.014 | +0.010 | +0.000 |

Computed against a generation-weighted distributed slack. The reference bus is
irrelevant — the distributed matrix is identical to 1.5e-13 whether referenced from
`TESLA` or from a bus in Area 3 — and the ranking holds at 3.0–3.3× across WECC-wide
and CAISO-only weightings and across nameplate (`Pmax`) and dispatch (`Pg`) bases.

**The siting rule holds on all three pockets.** For each pocket, the node inside it
relieves its own corridor most; nodes elsewhere do little or slightly worsen it. The
status-quo site at `METCALF` scores +0.000 on the Pacheco corridor and +0.010 on
Westside Kern — a baseline that does nothing, which is what a baseline should do. That
is L7's sign mirror, measured on a real reduced network.

**But the relief ranking is not the empirical ranking.** By relief per MW, Midway
(+0.158) beats Los Banos (+0.100) beats Tesla (+0.048) — so Altamont, which ranks
**first** on curtailment, freight and grid access, comes **last** on the network
lever, and Midway beats it 3.26×. The reason is structural: Midway sits on Path 15 —
six high-voltage lines — while Tesla sits in a Bay Area mesh of eighteen export
branches that diffuses any injection. So empirical screening and network sensitivity
disagree, and the disagreement is the finding: curtailment volume says where the
stranded energy is, shift factors say where a load can act on it.

**Hosting capacity does not discriminate.** 986–4,104 MW at an assumed 85% corridor
loading, against a 9.9 MW hub. Relief and hosting are the same lever pointed
opposite ways — high sensitivity means a node can help most or hurt most.

**What we do not claim.** A "98% → 91% of emergency rating" headline. That needs a
real operating point, and WECC240 ships one snapshot with no cost curves behind it. A
constructed surplus hour was tried and discarded: with no fuel labels or costs, any
dispatch would have been arithmetic dressed as a study. The 6-bus case keeps that job.

### The trade-off worth studying

The two goals pull against each other:

- Shrink the interconnection → **minimize** grid draw.
- Absorb curtailment → **maximize** grid draw during belly hours.

The answer is a **small but well-timed** grid draw: low peak, high load factor,
concentrated in the belly. Finding that balance is the interesting part.

---

## 3. Need (4 pts)

**Open on the curtailment record.** April 2026 was an all-time California high:
**1,460 GWh curtailed in one month — more than all of 2014–2018 combined
(1,410 GWh)** ([Energy Institute](https://energyathaas.wordpress.com/2026/06/15/visualizing-california-renewables-curtailments/)).
2024 full year was **3.4 TWh, 93% solar** ([EIA](https://www.eia.gov/todayinenergy/detail.php?id=65364)).
*Refresh both before 10/27.*

Then three facts:

1. **The duck curve belly is a transmission problem too.** Midday belly deepened
   ~20,000 → ~12,000 MW from 2012 to 2020, with overgeneration at the bottom
   ([L1](../Study/L1-SystemFoundations.md)).
2. **Freight charging is a large, new, placeable load** — rare for a planner to get to
   position.
3. **Interconnection capacity is the scarce thing.** 1,300 GW queued, 75% of
   applications withdrawn ([L3](../Study/L3-TechnologiesInterconnection.md)).

One sentence: *clean energy is being thrown away in export-constrained pockets at
record volumes, while a large new freight load is sited with no reference to where
that waste happens.*

### ⚠ Do not cite ACF or ACT

The California fleet mandates have largely unwound. Citing them would undercut the
slide:

- CARB withdrew its federal **ACF** waiver request in January 2025
  ([Work Truck](https://www.worktruckonline.com/news/carb-withdraws-epa-waiver-request-for-advance-clean-fleets-rule))
- Congress revoked the **ACT** waiver by Congressional Review Act in 2025
  ([ESG Dive](https://www.esgdive.com/news/advanced-clean-trucks-waiver-revoked-refuse-fleets/749559/))
- CARB filed repeal of the drayage and high-priority fleet rules against an
  August 31, 2026 deadline ([ACT News](https://www.act-news.com/news/carb-files-acf-repeal-ahead-of-deadline/))
- Only public agency fleets keep requirements, on a longer timeline
  ([CA-RTA](https://ca-rta.org/faq-acf/))

**Verify with CARB before citing anything here.**

**Use instead:** South Coast AQMD warehouse Indirect Source Rule, port lease
requirements, EPA Clean Ports funding, and operating-cost economics. Treat
electrification pace as a low/mid/high scenario.

---

## 4. Approach (6 pts)

Three stages. Screen, simulate, check.

### Stage 1 — Screen for candidate sites *(answers Q1)*

Narrow the corridor to **3–4 candidate nodes**. Score every node, document the
weights, and make it reproducible. This stage carries the project, so it cannot be a
visual judgement.

Mirrors CAISO's Points of Interconnection heatmap
([L7 §5](../Study/L7-ShiftFactorsPlanning.md)) — same DC machinery, applied to load
siting instead of generation siting.

| Layer | Source or method | What it tests |
|---|---|---|
| Curtailment exposure | CAISO OASIS | Where surplus strands |
| Shift factor $-\psi_{l,n}$ on binding lines | ISF matrix, built from network data ([L7 §2](../Study/L7-ShiftFactorsPlanning.md)) | Whether load here unloads or overloads the line |
| Thermal headroom under N-1 | LODF screen, built from the same matrix ([L7 §3–4](../Study/L7-ShiftFactorsPlanning.md)) | Whether the node can host the hub |
| Pocket shortlist | CAISO outage report × Caltrans truck counts × CEC substations (Alice) | Which pockets are worth screening at all |
| Freight demand | FAF5 × Caltrans truck AADT | Whether trucks pass through |
| Siteability | Parcel size, highway access, substation distance | Whether it can be built |

**Where the matrices come from.** Nobody publishes ISF or LODF matrices — CAISO's are
confidential. You build them from the network's branch reactances and topology. The
notebook `Power Flow Lab/ENERGY276-DCPF-simple.ipynb` already inverts the reduced
B-matrix, which is the hard part; the ISF matrix is one step past that, and every LODF
follows from the ISFs by superposition
([L7 §3](../Study/L7-ShiftFactorsPlanning.md)). The source is the **WECC240 branch
table** (§6) — real reactances on a reduced model of the real network.

**Report the screen the way a real study reports it** ([L12 §5](../Study/L12-LargeLoadInterconnection.md)):
three columns, *before load / with load / with remedy*, one row per monitored case.
Label every violation **caused** (the hub creates it, and under cost causation it is
assignable to us) or **inherited** (already over rating before the hub arrives, and
the hub only worsens it). L12 says the inherited case is where most large-load cost
disputes actually live. Appendix A's RAS list tells us which pocket constraints are
pre-existing.

**Include a status-quo site** chosen on freight demand alone, ignoring the grid. That
is how siting is done today. Without a baseline that can lose, every candidate wins
and there is no finding.

### Stage 2 — Simulate each design *(answers Q2)*

For each candidate node, size the three components and find the resulting grid
connection.

**Sizing sweep:** solar MW × battery MW/MWh → required interconnection MW.

**Cases:**

| Case | Description |
|---|---|
| **Base** | No hub |
| **A–D** | Hub at each candidate node, including the status-quo site |
| **No solar/storage** | Same hubs, grid-only — isolates what solar + battery buy you |
| **Sizing sweep** | Solar and battery sizes varied at the best node |

**Model:** a **single-node hourly PyPSA model** — charging load, on-site solar, a
battery, and a grid link with a capacity limit. A hub is one node, so the sizing
question needs nothing bigger, and an hourly single-node model is finer in time and
faster to build than any network run.

**Run the full 8,760 hours, not representative days.** At one node with a handful of
components this is a trivial LP — representative days were in the plan when PyPSA was
going to carry a network dispatch, and that reason is gone. Representative days also
break chronology between days, which matters here specifically: pocket curtailment
arrives in multi-day blocks, and a steady load beating a battery over a long block is
the whole argument. Sampling days would hide the result we are trying to show.

*PyPSA-USA was considered and dropped:* its snakemake workflow is a week of setup and
its output resolution is wrong for us (see the rejected-networks table in §6).

**Outputs per case:** required interconnection MW, peak grid draw, load factor,
curtailment absorbed (MWh), solar self-consumption, flows and binding hours on target
lines.

**Then re-run the Stage 1 headroom screen** across every corridor node at the reduced
connection size. The first pass used full charging power; this pass uses the
interconnection MW that solar + battery actually require. How many more nodes pass is a
Q2 result — it measures how much the hardware widens the siting set.

### Stage 3 — Check reliability *(the constraint)*

Each surviving design must pass, not score:

| Check | Standard | Source |
|---|---|---|
| **N-1 and N-1-1 contingency** | No post-contingency overload. Report loading as % of **rateC** (emergency rating), base vs. each case. Runs on WECC240 | NERC TPL Table 1, [L6 §5](../Study/L6-PowerFlow.md) |
| **Adequacy not degraded** | ΔLOLE and ΔEUE ≈ 0 or better. Zonal — needs no topology | COPT code from `PSETS/PSET 2 - Reliability/` |

The two gates run on different systems. Security needs branch topology and lives on
WECC240; adequacy is zonal and runs anywhere. Say which is which.

The adequacy check reuses the COPT → LOLP → LOLE machinery already written for
PSET 2 ([L4](../Study/L4-ReliabilityEvaluation.md)). Adding a hub raises load and
should worsen LOLE slightly; the check is whether the battery offsets it.

**Cost side:** annualize hub capital and the interconnection saving with the DCF and
CRF methods from [L2](../Study/L2-EngineeringEconomics.md). Benchmark the saving against
the share-of-capex figures in [L3 §4](../Study/L3-TechnologiesInterconnection.md)
(5–10% of capex for projects that complete, 20–40% for those that withdraw), and label
it an estimate.

We do **not** claim an avoided system upgrade. That needs a planned upgrade the hub
defers, and none has been identified. The defensible claim is a smaller connection for
the hub itself.

**Sensitivities on the winning design:** solar and battery size, battery cost, solar
build-out in the pocket, freight electrification pace, discount rate.

---

## 5. Benefit (4 pts)

Report everything as a **difference from the status-quo site**.

As delivered on the 10/28 deck:

| Metric evaluated | Benefit / outcome |
|---|---|
| **Δ Post-contingency loading on the binding line** (% of emergency rating, base vs. candidate) | Adding load frees headroom instead of consuming it — the mechanism made measurable |
| **Δ Curtailment** (MWh/yr) | Renewable energy used instead of spilled, with no new generation built |
| **Interconnection capacity required** (MW) vs. hub charging power | A 20 MW hub may need only a ~6 MW grid connection — cheaper, faster interconnection |
| **Peak grid draw and load factor** (MW, %) | Flatter, smaller connection puts less stress on the network |

**Open gap:** the Approach slide ranks on **congestion relieved** and nothing measures
it. Add it as a fifth metric — binding hours and redispatch on the target lines, not
LMP spreads ([L10 §2](../Study/L10-EconomicTransmissionPlanning.md)) — or drop it from
the ranking.

**Dropped, recorded so we do not re-argue them:**

| Metric | Why |
|---|---|
| Avoided interconnection cost ($/yr) | No defensible $/kW exists for *load* interconnection, and NREL's EVI-X explicitly excludes grid upgrade costs. Would need the Kevala substation and feeder tables in the DOE Multi-State Transportation Electrification Impact Study. Revive only if those come together |
| Corridor nodes that can host the hub (count) | Needs the two-pass screen explained first, and there was no slide space. **Keep for the poster** — it is exactly the result a station-design project cannot produce |
| Solar self-consumption (%) | Partly duplicates peak grid draw |

**Reliability rows — reported as gates, not benefits:**

| Check | Result reported as |
|---|---|
| N-1 / N-1-1 performance | Pass / fail. Loading magnitudes are reported with the mechanism (§2), not here |
| Δ LOLE, Δ EUE | Unchanged or better — adequacy not degraded |

Say plainly which numbers the model produced and which are estimates. CO₂ and diesel
PM co-benefits, if included, are post-processing estimates — not model outputs.

---

## 6. Test system, tools, data

**Network: WECC240** — `data/raw/wecc240[4].m`, supplied by the professor. A reduced
243-bus model of the Western Interconnection, converted from PSS/E by MATPOWER 5.1.
451 branches, 230 generators. **Area 2 is California**: 142 buses, 45.1 GW.

All three candidate pockets are distinct, correctly named buses, and **Path 15 is
explicitly modelled** as Los Banos ↔ Gates ↔ Midway:

| Pocket | Buses in WECC240 |
|---|---|
| **Altamont / Tesla** (rank 1) | `TESLA` 500 (3903), `TESLA` 230 (3923), `TRACY` 500 (8002), `TRACYPMP` 230 (8005), `NEWARK` 230 (3203) |
| **Westside Kern–Kings** (rank 2) | `MIDWAY` 500 (3803), `MIDWAY` 230 (3805), `MIDWAY1`–`MIDWAY6` 500 kV (3892–3897) |
| **Pacheco / Los Banos** (rank 3) | `LOSBANOS` 500 (3901), `LOSBANOS` 230 (3917), `GATES` 500 (3802), `GATES` 230 (3804), `PANOCHE` 230 (3404), `MOSSLAND` 500/230/20 (3902, 3918, 3932). **`METCALF` is excluded** — it is our status-quo candidate and scoring it as an insider would destroy the baseline (+0.051 inside vs +0.001 outside). `GATES1` 500 (3891) is also excluded, though the analogous `MIDWAY1`–`6` terminals sit inside the Kern pocket; pocket boundaries are a modelling choice and worth a sensitivity |

**Three things to fix before the ISF code runs on it:**

1. ~~**Nine branches have `x = 0`**~~ — **this turned out not to be true.** No branch
   has `x = 0`. Nine have `x < 0`, which is series compensation (Path 15 and the
   California–Oregon Intertie really are series-compensated) and the DC formulation
   handles it. Nothing needed fixing.
2. **`rateA` is zero on every branch.** The PSS/E conversion did not populate normal
   ratings. Use **`rateC`**, the short-term emergency rating — 250–3,600 MVA,
   populated on 172 of 236 California transmission branches. That is the right one
   anyway, since our metric is % of emergency rating. The 64 unrated branches cannot
   be monitored in the N-1 screen; say so.
3. **There is no belly hour.** The file is a single heavy-load PSS/E snapshot
   (142.7 GW total). Construct the high-solar / low-load condition the way
   `analysis/mechanism_6bus.py` already does.

**Caveat for the poster:** WECC240 is a *reduced* model — each bus is an equivalenced
aggregation, so a shift factor refers to an equivalent node, not a physical busbar.
The file header reads "preliminary draft, research only." Cite it that way.

**The 6-bus case stays** (`analysis/mechanism_6bus.py`) as the clean teaching figure:
base 94.4% → 71.8% at the favourable node → 104.9% at the unfavourable one. Principle
on a small network, application on WECC240.

**Considered and rejected**, recorded so we do not revisit them:

| Candidate | Why not |
|---|---|
| RTS-GMLC | Synthetic-Southwest geography; WECC240 is the real network |
| 33-bus PyPSA-USA (`elec_s75_c33…nc`) | Transport model — zero lines, no reactances, and all three pockets fall inside one bus (`p9`, 109.5 TWh) |
| `case_ACTIVSg2000` | Synthetic 2000-bus Texas grid, no California |

### Tools

| Task | Tool |
|---|---|
| Shift factors, LODFs, N-1 screen | NumPy on the WECC240 branch table, extending `mechanism_6bus.py` |
| Hub sizing sweep | **PyPSA**, single node, hourly |
| Geospatial screening | GeoPandas or QGIS |
| Poster map | ArcGIS Pro (optional polish) |
| Adequacy check | Existing PSET 2 COPT code |
| MATPOWER case reading | Plain Python — a `.m` case is a text file; MATLAB is not needed |

*Google Earth Engine is not needed — it is for raster and satellite data; ours is
vector and tabular.*

### Data

| Need | Source |
|---|---|
| Network topology, reactances, ratings | **WECC240** (`data/raw/wecc240[4].m`) |
| Pocket shortlist | CAISO transmission-induced outage report — GWh figures are capacity-unavailable × hours, an **upper bound** |
| Constraint timeline | CAISO Transmission Plan **Appendix A** — RAS schemes and near-term rating upgrades |
| Truck volumes by site | Caltrans truck AADT (five-axle counts) |
| Substations and lines | CEC transmission layer (~2019 vintage) |
| Economic curtailment, congestion | CAISO OASIS nodal LMP congestion components — **still needed** |
| Forced outage rates | NERC GADS class averages; RTS-GMLC unit data |
| Technology cost | NREL ATB — `ATB2024_LCOE_2022-2040.csv` already in hand |
| Freight flows | FHWA FAF5 |
| Truck volumes | Caltrans truck AADT |
| Charging demand profiles | NREL FleetDNA; NACFE *Run on Less* |
| Charger + battery capex | NREL EVI-X, ICCT heavy-duty studies, ATB storage |

**Caveat to state:** megawatt charging (SAE J3271 / CharIN MCS) is still immature, so
equipment cost and deployment pace are uncertain. Acceptable for a 2030–2035 horizon.

---

## 7. Lectures to draw on

**Core:**

| Lecture | What it gives us |
|---|---|
| [L7 — Shift Factors](../Study/L7-ShiftFactorsPlanning.md) | The mechanism (§2), LODF for the N-1 screen (§3), the PoI heatmap precedent and study categories (§5) |
| [L6 — Power Flow](../Study/L6-PowerFlow.md) | DC power flow (§3) — the engine under PyPSA. §5 NERC TPL Table 1 defines the N-1 gate |
| [L4 — Reliability Evaluation](../Study/L4-ReliabilityEvaluation.md) | COPT and LOLE for the adequacy check (§3), and the LOLE/EUE trade-off (§5) |
| [L8 — Resource Adequacy](../Study/L8-ResourceAdequacy.md) | Deliverability (§2) and the "export vs. import constrained" distinction. Storage coupling (§4) |
| [L11 — Policy-Driven Planning](../Study/L11-PolicyDrivenPlanning.md) | How network upgrades get assigned and priced — LDNU/ADNU (§3), self-funded upgrades and TPD zones (§5). §3 names **Fresno** as a study area with zero available capacity |
| [L12 — Large Load Interconnection](../Study/L12-LargeLoadInterconnection.md) | **The closest lecture to this project.** §5 is a large-load study procedure: the inputs, the five-axis scenario matrix, the four-step method, and the *before / with load / with remedy* result format with **caused vs. inherited** violations. §6 — "load stops being an input and becomes a resource" — is our thesis in the professor's own words. §5 also notes real studies are AC, not DC: our scope answer is that Stage 1 is a **thermal** screen, which is what DC is for and what CAISO's PoI heatmaps use |

**For specific slides:**

| Lecture | What it gives us |
|---|---|
| [L1 — System Foundations](../Study/L1-SystemFoundations.md) | Need slide: net load, duck curve, large loads (§3) |
| [L2 — Engineering Economics](../Study/L2-EngineeringEconomics.md) | DCF and CRF for annualizing capital (§2) |
| [L3 — Technologies & Interconnection](../Study/L3-TechnologiesInterconnection.md) | Queue statistics for the Need slide. **§4 is the benchmark** for avoided interconnection cost — POI vs. network costs, and the share-of-capex table |
| [L9 — Production Cost Models](../Study/L9-ProductionCostModels.md) | The case-comparison skeleton our Base vs. A–D design copies: Case A, Case B, benefit table (§3). §2 notes PCMs treat reliability with less emphasis than power flow models — our reason for the reliability framing. We use the structure, not its APC metric |
| [L10 — Economic Transmission Planning](../Study/L10-EconomicTransmissionPlanning.md) | **Congestion defined precisely** (§2): a dispatch phenomenon, not a price one — price separation is the signature, the substance is that the wrong generators are running. Report congestion relief that way, not as LMP spreads |
| [L9&10 deck](../Lectures/ENERGY176276-9&10-PCM.pptx) | **Slide 1 is the project rubric.** |

**If short on time, read:** L12 §5 → L7 §2 and §5 → L6-PowerFlow §5 → L4 §3 → L8 §2 → L11 §5.

---

## 8. Division of labour

Roles as of **2026-11-13**. These have shifted since the pitch deck, where Alice led
modelling and Kelsey led geospatial siting.

| | Kelsey | Alice |
|---|---|---|
| **Now** | Charging load profiles | Geospatial siting |
| **Next** | WECC240 shift-factor screen, reliability gates, L12 study framing | Hub sizing model, curtailment validation |
| **Done** | 6-bus mechanism figure, curtailment trend chart, repo | Pocket ranking, freight overlay, Appendix A cross-check, workbook |

### Kelsey — charging load profiles

Deliverable: an **8,760-hour MW profile per depot**, scaled to hub size, saved as CSV
for the sizing model. Everything in Stage 2 keys off this, so it is on the critical
path.

**Built — `analysis/build_loadshape.ipynb` → `data/processed/charging_profile_8760.csv`.**
412 real vehicle operating days from `data/raw/hdev-depot-charging-2021/`, NREL's
generator for Borlaug et al. (2021). Energy per truck comes from VMT, the charging
window from the off-shift dwell, and the depot profile from aggregating across
vehicles, tiled across the year with weekday / weekend variation. Magnitude is
sanity-checked against NACFE *Run on Less — Electric DEPOT*.

**Duty cycle: food delivery, with warehouse delivery as the sensitivity.** Of the
three archetypes in the NREL data, food delivery is the one that looks like corridor
freight — 130 miles/day against 76 and 82, runs to 437 miles, departures from 03:35,
so a round-the-clock regional operation rather than a nine-to-five depot. It is also
the conservative pick: it has the lowest peak and the best load factor of the three,
so it makes the *weakest* case for our own thesis. Warehouse delivery is the other
plausible read of a Tracy hub (regional runs out of a distribution centre) and is
carried as the sensitivity.

**First result, and it contradicts the pitch.** At 350 kW a truck replaces a day's
driving in well under an hour, so dwell length barely constrains anything — the
profile is the distribution of *when trucks are parked*, not an overnight charge.
250 trucks/day:

| | Food (primary) | Warehouse (sensitivity) |
|---|---|---|
| Peak | **9.9 MW** at 17:00 | 18.5 MW at 17:00 |
| Load factor | **25.8%** | 8.7% |
| Energy per weekday | 70.8 MWh (1.8× NACFE's largest depot) | 44.8 MWh |
| Energy 10:00–15:00 | **39.6%** | 4.4% |
| Energy 22:00–06:00 | 1.9% | 0.1% |

Food spreads its load mainly because **its trucks finish early**: 78 of 236
vehicle-days end their last shift before 14:00 and another 57 by 16:00, so charging
starts in the afternoon rather than piling into one evening block. Mid-day dwells on
the 42 multi-shift vehicle-days add to this but are the smaller effect — allowing them
moves the midday share from 35.6% to 39.6% and the peak from 11.5 MW to 9.9 MW. Three
consequences. The **overnight-wind
framing does not survive immediate charging** under either duty cycle. The
**wind-versus-solar question gets sharper**: food's 36% midday draw lines up with a
solar pocket and warehouse's 4% does not, while Altamont Pass wind peaks late
afternoon and suits both. And the **Q2 case survives either way** — even at food's
better load factor the peak-to-average gap is large, and that gap is what solar and a
battery close. The hub is peak-constrained, not energy-constrained, so reaching
20–40 MW needs more trucks or faster chargers, not more energy.

Two things decide the shape:

- **Duty cycle mix.** Drayage dwells and charges overnight; regional haul takes midday
  top-ups. The mix decides whether the hub's draw lines up with the pocket's surplus.
- **Whether the anchor pocket is solar or wind — settled: wind** (§2). Hour-matching
  turns out not to be where the value is, so the profile does not need to chase a
  particular hour.

### Alice — geospatial siting

Continuing from the pocket ranking: validating the pockets against economic
curtailment, choosing the depot site within each pocket, and maintaining the
Appendix A constraint timeline.

### Working agreement

- The repo is the shared source of truth. The workbook is binary — **one editor at a
  time**.
- Branch for anything that touches another person's files.

---

## 9. Open questions

1. ~~**Is the anchor pocket wind or solar?**~~ **Settled 2026-11-15: wind.** See
   §2, "What the battery is actually for."
2. **Does the constraint show up in WECC240 in a belly hour?** The pocket buses exist;
   whether Path 15 or the Tesla-area lines actually bind under high solar and low load
   has not been tested. Blocking for Stage 1.
3. **Do the pocket rankings survive economic curtailment?** The ranking rests on
   outage GWh, which is an upper bound. Alice to validate against OASIS.
4. **Adequacy or security?** Which reliability check the professor wants emphasized.
   We carry both as gates; they now run on different systems (§4, Stage 3).
5. **Report or poster only** for the final deliverable?

---

## 10. Pitch deck — 7 slides

| # | Slide | Rubric line |
|---|---|---|
| 1 | Title + the two research questions | — |
| 2 | **Need** — April 2026 curtailment record, duck curve belly | Need (4) |
| 3 | **Mechanism** — export-constrained pocket, hub inside vs. outside, with post-contingency loading on the binding line | Need / Approach |
| 4 | **The hub** — three parts, and the interconnection-vs-curtailment trade-off | Approach (6) |
| 5 | **Approach** — screen, simulate, check; tools named | Approach (6) |
| 6 | **Benefit** — the metric/outcome table from §5 | Benefit (4) |
| 7 | **Team & timeline** — roles, milestones to 12/4 | Collaboration (3) |

Slides 3 and 4 carry the distinctive content. If the 6-bus demo is ready, put its two
numbers on slide 3: post-contingency loading on the binding line, hub inside the pocket
versus outside it.

### Timeline

- ~~**10/27–10/28**~~ — pitch deck and presentation. **Done.**
- ~~**Early Nov**~~ — pocket screening, freight overlay, Appendix A check, repo.
  **Done.**
- **11/13–11/18** — WECC240 reader and ISF port; fix zero-x branches and ratings;
  build the belly-hour snapshot. Charging load profiles in parallel.
- **11/18–11/23** — run and document the Stage 1 screen on WECC240; settle the
  anchor pocket.
- **11/23–11/28** — Stage 2 sizing sweeps; Stage 3 reliability gates.
- **11/28–12/03** — poster design; mock run-through.
- **12/4** — poster session, 1:30–2:50 PM.

Three weeks left. The screen is the long pole; the poster needs a week.
