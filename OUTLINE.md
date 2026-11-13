# Project Outline — Freight Charging Hubs in Export-Constrained Pockets

*ENERGY 176/276 · Fall 2026 · K. Hartfelder + partner*

**Deadlines.** Pitch slides due **5:00 PM Tue 10/27** (.pptx preferred). 5-minute
recorded Zoom presentation **10/28**. Poster session **Wed 12/4, 1:30–2:50 PM,
Packard / Bytes Cafe**.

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
| Freight demand | FAF5 × Caltrans truck AADT | Whether trucks pass through |
| Siteability | Parcel size, highway access, substation distance | Whether it can be built |

**Where the matrices come from.** Nobody publishes ISF or LODF matrices — CAISO's are
confidential. You build them from the network's branch reactances and topology. The
notebook `Power Flow Lab/ENERGY276-DCPF-simple.ipynb` already inverts the reduced
B-matrix, which is the hard part; the ISF matrix is one step past that, and every LODF
follows from the ISFs by superposition
([L7 §3](../Study/L7-ShiftFactorsPlanning.md)). So the real source is the RTS-GMLC
branch table.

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

**Model:** PyPSA, chronological hourly dispatch over representative days (12 days by
k-medoids on net load, or 4 seasons × 3 day types). PyPSA is load-bearing — curtailment
and congestion results need a model that can actually curtail.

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
| **N-1 and N-1-1 contingency** | No post-contingency overload. Report loading as % of emergency rating, base vs. each case | NERC TPL Table 1, [L6 §5](../Study/L6-PowerFlow.md) |
| **Adequacy not degraded** | ΔLOLE and ΔEUE ≈ 0 or better | COPT code from `PSETS/PSET 2 - Reliability/` |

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

| Metric evaluated | Benefit / outcome |
|---|---|
| **Interconnection capacity required** (MW) vs. hub charging power | A 20 MW hub may need only a ~6 MW grid connection — cheaper, faster interconnection |
| **Peak grid draw and load factor** (MW, %) | Flatter, smaller connection puts less stress on the network |
| **Δ Curtailment** (MWh/yr) | Renewable energy used instead of spilled, with no new generation built |
| **Avoided interconnection cost** ($/yr, annualized) | Capital avoided on the hub's own grid connection, benchmarked against the cost shares in [L3 §4](../Study/L3-TechnologiesInterconnection.md) |
| **Corridor nodes that can host the hub** (count, at full charging power vs. with solar + battery) | A smaller connection widens where hubs can go at all — the grid stops dictating siting |
| **Solar self-consumption** (%) | Less grid energy needed per truck charged |

**Reliability rows — reported as gates, not benefits:**

| Check | Result reported as |
|---|---|
| N-1 / N-1-1 performance | Pass / fail. Loading magnitudes are reported with the mechanism (§2), not here |
| Δ LOLE, Δ EUE | Unchanged or better — adequacy not degraded |

Say plainly which numbers the model produced and which are estimates. CO₂ and diesel
PM co-benefits, if included, are post-processing estimates — not model outputs.

---

## 6. Test system, tools, data

**Anchor case:** an export-constrained pocket on the Central Valley corridor
(I-5 / SR-99). Freight and curtailment overlap most tightly there, and the ACF drayage
repeal does not touch it.

**For the 10/27 pitch:** extend the 6-bus case you already have. Take
`Power Flow Lab/6BusCase_networkdata.xlsx`, add a solar generator behind an
export-constrained line, and show a hub inside the pocket versus outside it. One
slide, two numbers. A working model at pitch time beats a bigger one that is not
built.

**For the 12/4 poster:** RTS-GMLC (NREL/GridMod, on GitHub). 73 buses, bus
coordinates, a full year of hourly wind, solar, and load. Geography is
synthetic-Southwest, so corridor freight has to be stylized — say so.

### Tools

| Task | Tool |
|---|---|
| Geospatial screening | GeoPandas or QGIS |
| Poster map | ArcGIS Pro (optional polish) |
| Power flow + dispatch | **PyPSA** — load-bearing |
| Shift factors | NumPy, extending the DCPF notebook |
| Adequacy check | Existing PSET 2 COPT code |

*Google Earth Engine is not needed — it is for raster and satellite data; ours is
vector and tabular.*

### Data

| Need | Source |
|---|---|
| Curtailment, prices, congestion | CAISO OASIS; daily renewables reports |
| Network + hourly renewables | RTS-GMLC |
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
| [L11 — Policy-Driven Planning](../Study/L11-PolicyDrivenPlanning.md) | How network upgrades get assigned and priced — LDNU/ADNU (§3), self-funded upgrades and TPD zones (§5). Underpins the avoided interconnection cost metric. §3 names **Fresno** as a study area with zero available capacity |

**For specific slides:**

| Lecture | What it gives us |
|---|---|
| [L1 — System Foundations](../Study/L1-SystemFoundations.md) | Need slide: net load, duck curve, large loads (§3) |
| [L2 — Engineering Economics](../Study/L2-EngineeringEconomics.md) | DCF and CRF for annualizing capital (§2) |
| [L3 — Technologies & Interconnection](../Study/L3-TechnologiesInterconnection.md) | Queue statistics for the Need slide. **§4 is the benchmark** for avoided interconnection cost — POI vs. network costs, and the share-of-capex table |
| [L9 — Production Cost Models](../Study/L9-ProductionCostModels.md) | The case-comparison skeleton our Base vs. A–D design copies: Case A, Case B, benefit table (§3). §2 notes PCMs treat reliability with less emphasis than power flow models — our reason for the reliability framing. We use the structure, not its APC metric |
| [L10 — Economic Transmission Planning](../Study/L10-EconomicTransmissionPlanning.md) | **Congestion defined precisely** (§2): a dispatch phenomenon, not a price one — price separation is the signature, the substance is that the wrong generators are running. Report congestion relief that way, not as LMP spreads |
| [L9&10 deck](../Lectures/ENERGY176276-9&10-PCM.pptx) | **Slide 1 is the project rubric.** |

**If short on time, read:** L7 §2 and §5 → L6-PowerFlow §5 → L4 §3 → L8 §2 → L3 §4 → L11 §5.

---

## 8. Open questions

1. **Adequacy or security?** Confirm which reliability check the professor wants
   emphasized — probabilistic adequacy (LOLE/EUE) or deterministic security
   (N-1/TPL). We currently carry both as gates.
2. **Was a topic registered earlier in the quarter?** If so, reconcile this outline
   with it.
3. **The syllabus is not in the course folder.** Check the Approach slide against it
   if it names required models.
4. **Report or poster only** for the final deliverable?

---

## 9. Pitch deck — 7 slides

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

- **10/26–10/27** — 6-bus demo; build deck; submit by 5 PM 10/27
- **10/28** — present; ask the adequacy-vs-security question
- **Late Oct–mid Nov** — RTS-GMLC into PyPSA; baseline dispatch; ISF/LODF matrices;
  screening layers
- **Mid Nov** — run and document the screen; fix the shortlist
- **Mid–late Nov** — Stage 2 sizing sweeps; Stage 3 reliability gates
- **Late Nov** — poster design
- **12/4** — poster session
