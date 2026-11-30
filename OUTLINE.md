# Project Outline — Freight Charging Hubs in Export-Constrained Pockets

*ENERGY 176/276 · Fall 2026 · K. Hartfelder + A. Zhao*

*Last updated 2026-11-19. Repo: `github.com/kelsey-hartfelder/freight-flexibility`*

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
> How can battery storage at a freight charging hub reduce peak demand and
> interconnection needs, while maintaining grid reliability?

*As pitched, Q2 named "co-located solar and battery storage". On-site solar was
dropped on 2026-11-20 (§4, Stage 2): the hub peaks at 17:00 on winter evenings, so solar
cannot shrink the connection, and in a solar pocket it displaces the curtailed energy
the hub exists to absorb.*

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

**What the project found (2026-11-29):** the same 9.9 MW hub absorbs **4–5× more** curtailed
energy inside an export-constrained solar pocket than at today's freight-led site (`METCALF`),
with no new N-1 overload and no measurable loss of adequacy. The headline table is in §5.

### The mechanism

From [L7 — Shift Factors](../Study/L7-ShiftFactorsPlanning.md): a 1 MW injection at
node $n$ changes flow on line $l$ by the shift factor $\psi_{l,n}$. A 1 MW
**withdrawal** changes it by $-\psi_{l,n}$.

L7 says a well-sited *generator* can relieve a constraint instead of worsening it. The
mirror image is our project: **a well-sited load relieves a constraint too.**

So the siting rule is not "where there is sun." It is: **where the shift factor on the
binding line has the sign that unloads it, during the hours it binds, near real
freight demand.**

### The numbers this produces

- **Curtailment absorbed**, MWh/day, at each site against the status quo — the headline (§5).
- **Relief per MW** on the pocket's own export corridor, from shift factors — a gate: does a hub
  here help or hurt? (below).
- **The trucks' relief value on the lines CAISO confirms bind**, at CAISO's shadow prices — the
  check that the model's relief lands on real constraints (§4, Stage 3).

*Planned but not the headline:* post-contingency loading on the binding line (e.g. *98% → 91%*).
On WECC240 a 9.9 MW hub moves it by only −0.08 to −0.47 pp, and only in a constructed export
hour; a real operating point is needed for a loading headline. The 6-bus case keeps that job.

### The hub's parts

| Part | Flexible? | Role |
|---|---|---|
| **Charging load** | No — driven by truck arrivals | Taken as given |
| ~~**On-site solar**~~ | No | ~~Reduces grid draw~~ — dropped 2026-11-20, see §4 Stage 2 |
| **Battery** | **Yes** | Decouples grid draw from truck demand |

The battery is what makes the hub's **grid draw** flexible even though **truck demand**
is not. We do not assume trucks will wait.

### Keep two mechanisms separate

A reviewer will catch this if we blur it:

- **Curtailment absorbed** = the hub drawing grid energy in negative-price hours: the trucks
  directly (22–28 MWh/day at the econ sites with no battery), plus what the battery stores then
  and delivers later (+8–11 MWh/day).
- **Interconnection reduced** = the battery holding the hub below its 17:00 peak.

The two compete for the same battery: capping the connection at 9 MW keeps 87–91% of its
curtailment gain, but at 6 MW it all goes to the peak (§4, Stage 2).

On-site solar does **not** absorb grid curtailment. It reduces grid draw, and only in
the hours the pocket is already spilling. That is why it was dropped (§4, Stage 2).

### The anchor pockets changed on 2026-11-19

**Alice's OASIS pull reopened the siting question, and the answer moved.** The pocket
ranking we had been working from rests on the CAISO transmission-induced *outage*
report, which measures capacity forced offline — an upper bound, not energy the market
actually backed down. `analysis/screening/econ_nodes_screen_complete.ipynb` now ranks
every CAISO pricing node on **economic** curtailment: how often its real-time price
goes negative — first across 24 sample days, then all of 2025.

**No Altamont node appears in the top ten.** The ten are Avenal,
Dairyland/Adera, Newhall (PG&E, near Firebaugh), Little Bear/Mendota, Westlands (Panoche),
Huron/Schindler (`Q526C2`), Tejon/Grapevine, Sun Harvest/Dos Palos, San Bernard (Kern) and
Adobe Solar/Wheeler Ridge. *Names corrected 2026-11-24 from node coordinates; several
earlier labels (Corcoran, San Bernardino, Arvin, Santa Clarita Newhall) were the wrong
place.* Three sit in Kern County on `MIDWAY` 230. Four later fail the FAF5 freight gate
(Little Bear, Newhall, Sun Harvest, Dairyland), leaving six: Avenal, Huron, Westlands, Adobe
Solar, San Bernard and Tejon.

**So the anchor is economic curtailment, and the anchor pockets are solar.** Every one
of the ten is negative in more than half of daytime intervals and almost never at
night. That settles §9 question 1 the other way: *solar*, not wind.

Two things follow:

- **The battery does both jobs again.** In a solar pocket it time-shifts charging into
  the midday belly *and* shaves the hub's peak. The wind-persistence argument — that a
  battery fills on day one of a multi-day block and a charging load beats it — applied
  to Altamont and goes with Altamont. Recorded below so we do not re-derive it.
- **The charging profile's midday share now matters again.** Food delivery draws 39.6%
  of its energy between 10:00 and 15:00 (§8), which lines up with a solar pocket.
  Warehouse delivery, at 4.4%, does not. *Tested 2026-11-29:* without a battery, warehouse and
  beverage trucks absorb 59–71% less; with the 6 MW / 18 MWh battery every profile draws 48–55%
  of its energy from curtailed power, and the site order holds (§4, Stage 2).

*Rejected, recorded so we do not re-argue it:* the wind-pocket framing. Altamont Pass
(Mulqueeney Ranch, Vasco Winds, Golden Hills, ~576 MW) swings only 1.95× across the
day, so hour-matching there is not where the value is and the battery would be an
interconnection-reduction device only. True of Altamont, and Altamont is no longer the
anchor.

### Three screens, and why none works alone

| | measures | says |
|---|---|---|
| Curtailment (Alice, OASIS) | where energy is actually stranded | *is there anything here to absorb?* |
| Shift factors (`network_screen.ipynb`) | where a load unloads the corridor | *can a load here act on it?* |
| Freight (FHWA FAF5) | trucks passing within 10 miles | *would 250 trucks a day actually stop here?* |

The status-quo site makes the point in one number. `METCALF` 230 relieves **its own**
export corridor at **+0.096/MW**, in the same range as the study pockets (+0.15 to +0.17).
It is still the wrong site: a load bus in San Jose with almost nothing stranded behind it
(5.2 MWh/day absorbed, against 22–28 inside the pockets). Freight cuts the other way: Little
Bear absorbs the most of any node but sees about 100 trucks a day.

> **Relief without curtailment is worthless. Curtailment without relief is
> unreachable. Neither is worth anything without the trucks.** No single screen picks a
> site; the three together do (`site_selection.ipynb`).

### Network result (updated 2026-11-19)

`analysis/network_screen.ipynb`, on WECC240. **No dispatch is assumed.** Shift factors
are network geometry, and flow direction on a pocket's export lines follows from the
definition of an export-constrained pocket rather than from a chosen hour.

Relief per MW of hub load on each pocket's own export corridor, positive = relieves:

**A pocket is one substation** — every bus sharing a name stem, at any voltage. That
is a rule a reader can check, it is the same rule the econ-nodes notebook uses to map
pricing nodes onto buses, and it replaces the hand-drawn boundaries an earlier version
used. Those were not reproducible and the boundary moved the answer: `METCALF` scored
+0.051 inside a hand-drawn Pacheco pocket and +0.001 outside it.

| Hub at | TESLA corridor | MIDWAY corridor | LOSBANOS corridor | METCALF corridor |
|---|---|---|---|---|
| **`TESLA` 230** | **+0.053** | +0.010 | −0.009 | +0.009 |
| **`MIDWAY` 230** | −0.007 | **+0.158** | +0.010 | −0.021 |
| **`LOSBANOS` 230** | −0.006 | +0.012 | **+0.141** | −0.024 |
| **`METCALF` 230** (status quo) | +0.016 | +0.010 | −0.012 | **+0.096** |
| *rated export lines* | *14* | *6* | *6* | *8* |

Computed against a generation-weighted distributed slack. The reference bus is
irrelevant — the distributed matrix is identical to 1.5e-13 whether referenced from
`TESLA` or from a bus in Area 3 — and the ranking holds at 3.0–3.3× across WECC-wide
and CAISO-only weightings and across nameplate (`Pmax`) and dispatch (`Pg`) bases.

**The siting rule holds on every pocket, including the status-quo site.** Read down
the diagonal: each node tops its own corridor and does little or slightly worsens the
others. That is L7's sign mirror, measured on a real reduced network.

**Read the line count before the relief number.** Relief rises as the export-line
count falls, because a withdrawal has to show up somewhere and fewer lines concentrate
it. Tesla's +0.053 across 14 lines and Midway's +0.158 across 6 are not a clean
ranking. Treat relief as a **gate** — does a hub here help or hurt? — and rank
candidates on curtailment absorbed instead. The `MC CALL` bus (+0.496 across two
export lines) is the reductio. No screened node turned out to sit behind it: Q526C2,
first mapped there, tracks `PANOCHE` prices (2026-11-28).

**With that said, Altamont ranks first on the outage screen and last on the network
lever**, about 3× below Midway. Midway sits on Path 15, a tight corridor of six
high-voltage lines; Tesla sits in a Bay Area mesh of fourteen export branches that
diffuses any injection. The two screens disagree, and the disagreement is the
finding.

**The study pockets, same method** (`figures/poster/relief_study_pockets`): `GATES` +0.148
(7 lines), `PANOCHE` +0.167 (6), `MIDWAY` +0.158 (6), `METCALF` +0.096 (8). A hub outside a
pocket scores near zero on it, and exactly 0.000 on `PANOCHE`, whose evenly rated lines cancel
any through-flow. A load outside a pocket can't change what the pocket exports.

**Check against reality (§4, Stage 3).** CAISO's 2025 binding constraints show the congestion
is real but often sits on 70–115 kV lines WECC240 doesn't model, and on the three binding lines
it does model, Los Banos comes out *negative* (−$440k/yr): it sits at the receiving end. The
shift-factor relief is the right sign for the pocket, not always for the line that binds.

**Hosting capacity does not discriminate.** 392–4,104 MW at an assumed 85% corridor
loading, against a 9.9 MW hub — 40× to 400× headroom. Relief and hosting are the same lever pointed
opposite ways — high sensitivity means a node can help most or hurt most.

**What we do not claim.** A "98% → 91% of emergency rating" headline. That needs a
real operating point, and WECC240 ships one snapshot with no cost curves behind it. A
constructed surplus hour was tried and discarded: with no fuel labels or costs, any
dispatch would have been arithmetic dressed as a study. The 6-bus case keeps that job. (Alice's
constructed midday hour, §4 Stage 3, is used only as a pass/fail N-1 check, not as a headline.)

### The trade-off worth studying

The two goals pull against each other:

- Shrink the interconnection → **minimize** grid draw.
- Absorb curtailment → **maximize** grid draw during belly hours.

The answer is a **small but well-timed** grid draw: low peak, high load factor,
concentrated in the belly. *What the model found:* the first megawatt off the connection is
nearly free (9 MW keeps 87–91% of the battery's curtailment gain), the next ones are not, and
once equipment costs are counted the economic battery is small (Avenal 0.8 MW / 3.8 MWh, Adobe
Solar 1.3 / 2.3, with the 30% tax credit) and nobody shrinks the connection voluntarily.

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
| **Economic curtailment** | **CAISO OASIS nodal LMPs — done, `screening/econ_nodes_screen_complete.ipynb`.** Share of real-time intervals at a negative price; ranked on 24 sample days, re-run on all of 2025 (2026-11-24) | Where energy is actually backed down. **This is the anchor** |
| Shift factor $-\psi_{l,n}$ on binding lines | ISF matrix, built from network data ([L7 §2](../Study/L7-ShiftFactorsPlanning.md)) | Whether load here unloads or overloads the line |
| Thermal headroom under N-1 | LODF screen, built from the same matrix ([L7 §3–4](../Study/L7-ShiftFactorsPlanning.md)) | Whether the node can host the hub |
| Pocket shortlist | CAISO outage report × Caltrans truck counts × CEC substations (Alice) | Which pockets are worth screening at all. **Superseded as the anchor by the OASIS row above** — it ranked Altamont first and the market does not |
| Freight demand | Caltrans truck AADT — **done, `screening/nodes_master.ipynb`**: km from each node to the nearest route with ≥ 2,000 five-axle trucks/day | Whether trucks pass through |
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

**A pocket is one substation**: every bus sharing a name stem, at any voltage. A rule,
not a judgement call, and the same rule on both sides of the screen.

**Relief is a gate, not a ranking.** It scales with how few export lines a pocket has,
so it answers "does a hub here help or hurt?" and not "which node helps most." Rank on
curtailment absorbed. Always report the export-line count beside a relief number.

**Include a status-quo site** chosen on freight demand alone, ignoring the grid. That
is how siting is done today. Without a baseline that can lose, every candidate wins
and there is no finding. `METCALF` plays that role, and it loses on the *product* of
the two screens while scoring respectably on either alone. In Stage 2 it absorbs
7.5 MWh/day against 30–43 at the econ nodes (§4, Stage 2).

**Selection rule (2026-11-28, `analysis/site_selection.ipynb` → `data/processed/site_shortlist.csv`).**
Three gates, then a rank, then one site per pocket (pocket = WECC240 bus), so `PANOCHE` or
`MIDWAY` cannot fill the list:

| Step | Test |
|---|---|
| Gate: network | Relief > 0 per MW on the pocket's own corridor |
| Gate: mapping | Bus mapping `verified` (price check), **`CAISO-confirmed`** (a binding constraint at the pocket drives the node's congestion price) or `weak`; `untested` fails |
| Gate: freight | The busiest road within 10 miles carries enough trucks that a 9.9 MW hub (250 trucks/day) needs **≤ 10% of them** (FHWA FAF5 combination-unit trips, `faf5_node_flows.csv`) *(2026-11-29; was ≤ 10 miles to a Caltrans route with ≥ 2,000 five-axle trucks/day)* |
| Rank | Two rankings are kept side by side (below): **A**, before costs, on study 3 bill saving with prices floored at −$150; **B**, with costs, on net benefit at the co-optimised solar + storage + connection size |

Each pick is also flagged on whether it beats the status-quo site (`METCALF`), and on whether it **adds to** the
230/500 kV constraints CAISO confirmed bind (`stage3_congestion_confirmed.ipynb`). Both are flags, not gates.

*Mapping update (2026-11-29):* all ten economic-curtailment nodes are `CAISO-confirmed`: their congestion price
falls $22–96/MWh when their pocket's top binding constraint binds, against $1–15 otherwise. **Dairyland
(untested → confirmed by Le Grand–Adera Tap 115 kV) now passes the mapping gate**, but it fails the FAF5 freight
gate (needs 17% of SR-99's trucks), so the Wilson pocket is on neither list. Altamont
stays untested; Westside Kern, Los Banos and Metcalf aren't supported by CAISO's constraints.

#### Ranking A — storage at its knee size, before equipment costs (2026-11-28; FAF5 freight gate 2026-11-29)

Ranked on study 3 bill saving at nodal LMP, prices floored at −$150, with the knee-size battery (about 6 MW / 18
MWh) and no capital cost. This measures **what a battery is worth** at each node, not whether it is worth building.
Reproduce with `RANKING=A` in `site_selection.ipynb` → `data/processed/site_shortlist_A.csv`.

| Node | Pocket (bus) | Gates (capture of passing trucks needed) | Bill saving $k/yr | Absorbed MWh/day |
|---|---|---|---|---|
| **Avenal** | **Gates** | **passes** (8% of I-5) | **690** | **39.1** |
| Dairyland / Adera | Wilson | fails freight (17% of SR-99) | 354 | 40.7 |
| Newhall (PG&E) | Wilson | fails freight (245% of SR-33) | 348 | 41.7 |
| **San Bernard (Kern)** | **Midway** | **passes** (6% of I-5) | **345** | **30.7** |
| Little Bear / Mendota | Panoche | fails freight (245% of SR-33) | 338 | 42.9 |
| Tejon / Grapevine | Midway | passes (6%) | 312 | 30.1 |
| Adobe Solar / Wheeler Ridge | Midway | passes (6%) | 310 | 31.2 |
| **Westlands** | **Panoche** | **passes** (8%) | **295** | **33.3** |
| Huron / Schindler (Q526C2) | Panoche | passes (8%) | 287 | 38.0 |
| Sun Harvest / Dos Palos | Panoche | fails freight (174% of SR-33) | 280 | 30.9 |
| *San Jose (Metcalf), status quo* | *Metcalf* | *baseline* | *202* | *7.5* |
| **Los Banos** | **Los Banos** | **passes** (8.5%) | **151** | **9.4** |
| Altamont (Vasco) | Tesla | fails mapping (untested) and freight (12% of I-580) | 143 | 6.1 |
| Westside Kern | Midway | passes (7%) | 113 | 13.7 |

**List A (one per pocket):** 1. **Avenal → `GATES`** ($690k/yr); 2. San Bernard → `MIDWAY` ($345k); 3. Westlands →
`PANOCHE` ($295k); 4. Los Banos → `LOSBANOS` ($151k, **flagged: adds to CAISO's binding constraints**, −$440k/yr on
them). Los Banos beats Metcalf on curtailment absorbed but not on dollars. The Kern-south pick is close (San Bernard
$345k, Tejon $312k, Adobe Solar $310k).

*Freight gate changed 2026-11-29* from distance to a Caltrans route to FAF5 truck flows: whether enough trucks pass
for a 9.9 MW hub, not just whether a busy road is near. It removes Little Bear, Newhall and Sun Harvest (SR-33,
100–145 trucks/day; Sun Harvest had passed on a Caltrans count for SR-152 that FAF5 shows turning onto I-5 at Los
Banos) and Dairyland (17%). The three SR-33 nodes stay in every results table, marked as failing the gate.

#### Ranking B — co-optimised solar + storage + connection, with costs (2026-11-29)

Ranked on net benefit (reference hub cost − optimal cost) from step 3 (`stage3_cooptimisation.ipynb`). Decision
case: NREL ATB 2025 Moderate costs in 2025 $, plus a 30% ITC. Gates are the same as for Ranking A.
The notebook default → `data/processed/site_shortlist.csv`.

| Pick | Pocket | Node | Solar MW | Battery MW / MWh | Connection MW | Net benefit $k/yr |
|---|---|---|---|---|---|---|
| 1 | Midway (Kern-south) | Adobe Solar / Wheeler Ridge | 0 | 1.3 / 2.3 | 9.9 | 18 |
| 2 | Gates | **Avenal** | 0 | 0.8 / 3.8 | 9.9 | 11 |
| 3 | Panoche | **Huron / Schindler (Q526C2)** | 0 | 0 / 0 | 9.9 | 0 |
| 4 | Los Banos | Los Banos *(flag: adds to CAISO's binding constraints)* | 0 | 0 / 0 | 9.9 | 0 |

*Ties at $0 are broken by curtailment absorbed, so Panoche's pick is Q526C2 (27.6 MWh/day, 14.9 km from I-5) over
Westlands (23.9 MWh/day, 3.8 km). Breaking ties on freight distance instead would pick Westlands.*

**What considering costs changes:**

- **The pockets on the list stay the same** (Gates, Midway, Panoche, Los Banos), because the gates don't depend on
  costs. Within Midway the pick moves from San Bernard to **Adobe Solar**, the only Kern-south node where a battery
  pays for itself, and within Panoche from Westlands to Q526C2 on the tie-break.
- **Hardware shrinks or disappears.** Ranking A assumes a 6 MW / 18 MWh battery everywhere. With costs, only Adobe
  Solar (1.3 / 2.3) and Avenal (0.8 / 3.8) build any storage. The Panoche and Los Banos picks build none. With no
  tax credit, **no node builds storage**.
- **No solar anywhere on the list.** Solar is never chosen inside a curtailment pocket, because it would displace
  negative-price grid energy.
- **Dollar values collapse from hundreds of $k to tens.** Ranking A counts the battery's gross value. Ranking B nets
  out its cost: Avenal goes from $690k/yr of value to $11k/yr of net benefit.
- **At ATB 2035 costs (+ ITC)** storage starts to pay at a real size: Avenal 3.3 / 10.9 ($78k/yr) and Adobe
  Solar 1.9 / 5.0 ($51k/yr).
- **The siting result survives costs; the hardware result doesn't, yet.** A hub inside a pocket absorbs 22–35
  MWh/day with no battery. Storage adds a few MWh/day and pays only with the ITC or 2030s costs.


**Ranking B for the wind pockets, with absorbed curtailed wind valued** (`stage3_wind_value.ipynb` →
`cooptimisation_wind_value.csv`). LMPs undervalue Los Banos and Altamont: transmission-induced curtailment often isn't
priced (negative LMP in about 5% and 3% of hours). So each MWh drawn during the pocket's wind curtailment earns
V = $10 (REC), $30 (2025 PTC, 3.0 ¢/kWh) or $45/MWh.

- **Storage and solar still aren't built**, at any V or cost case. 99% of curtailed hours fall in blocks ≥ 24 h (the
  longest 237 days at Los Banos), so a battery cycles only about 6–9 times a year. That is the wind-persistence
  argument rejected in §2, now confirmed with data.
- **The trucks alone capture the value:** 13.4 GWh/yr absorbed at Los Banos and 9.6 at Altamont, worth **$403k and
  $289k/yr at the PTC value** ($134–605k across V). This is a *siting* value, set beside, not inside, the Ranking B
  net benefits (Adobe Solar $18k/yr). It assumes a contract with the wind owner and that operators let the plant
  raise output.

### Stage 2 — Simulate each design *(answers Q2)*

For each node, size the battery and find the resulting grid connection.

**Done 2026-11-25 to 11-28, on all of 2025 (8,760 hours), at all 14 nodes**: the ten
economic-curtailment nodes, the three transmission-curtailment pockets and the status-quo
site. Code: `analysis/storage_sizing.py`. Notebooks: `stage2_storage_sizing.ipynb`
(study 2, sized on curtailment MWh), `stage2_storage_value.ipynb` (study 3, sized on LMP
dollars) and `stage2_congestion_pockets.ipynb` (the transmission pockets and status quo, all
14 side by side). Results: `data/processed/storage_*.csv`.

**Model:** an hourly single-node LP per node and battery size, with perfect foresight,
solved with SciPy/HiGHS. It is the single-node model planned here, without PyPSA, which
added nothing for one bus. Fixed truck load; the battery serves only the trucks (no export);
grid draw ≤ 9.9 MW unless capped lower; 92% one-way efficiency; cyclic state of charge.

| Study | Dispatch objective | Size picked by |
|---|---|---|
| 1 (econ screen, Stage 1) | Greedy rule: charge only from negative-price power | 4 fixed sizes |
| 2 | Maximise truck energy from negative-price power | Knee of MWh absorbed: power first (8 h of energy), then duration |
| 3 | Minimise the hub's bill at nodal LMP (split into energy, congestion and loss) | Knee of bill saving |

**Results**

- **One battery size fits every node: about 6 MW / 18 MWh (3 h).** It is 5 MW / 15 MWh at
  Little Bear in study 2, and 6 MW / 12 MWh where price spikes reward short cycling in
  study 3. The knee is set by the shared truck profile and the length of the midday
  negative-price window, not by the node. That is 1.8 h of storage per MW of charging, in
  line with real hubs (Prologis Denker: 18 MWh for 9 MW).
- **What differs by node is the payoff.** The knee battery adds +7.7 to +11.3 MWh/day of
  curtailment absorbed. With it: Little Bear 42.9, Newhall 41.7, Dairyland 40.7, Avenal
  39.1 MWh/day. **Avenal gains the most** (+11.3), because its negative windows run longer
  than the trucks can fill alone.
- **In dollars, Avenal leads by a wide margin:** $690k/yr of bill saving, twice Little
  Bear's $344k, with the same result when prices are floored at −$150. Its negative prices
  are rarer but deeper (−$82/MWh when negative, vs −$34 at Little Bear): a tighter export
  constraint. **61–87% of the saving at every econ node is the congestion component**, so
  the battery's dollar value *is* congestion relief.
- **Dollars and curtailment point the same way.** For the same battery, bill-minimising
  dispatch absorbs exactly as much curtailment as curtailment-maximising dispatch, at every
  node and size. Negative prices are the curtailment signal.
- **The two Q2 outputs trade off, non-linearly.** Used only to shave peaks, the knee battery
  cuts the connection from 9.9 to **5.9 MW** (6.5 at Little Bear). With the connection
  capped and the battery still maximising curtailment: **9 MW keeps 87–91% of the
  curtailment gain**, 8 MW keeps 45–63%, and 6 MW keeps none, because the whole battery
  goes to the 17:00 peak.
- **The transmission-curtailment pockets come last.** With the same battery: Altamont 6.1,
  Los Banos 9.4 and Westside Kern 13.7 MWh/day, against 30–43 at the econ nodes; $113–151k/yr,
  and mostly energy arbitrage (20–38% congestion). This confirms the 2026-11-19 decision to
  anchor on economic curtailment.
- **The status-quo site loses on curtailment** (Metcalf 7.5 MWh/day) but out-earns all
  three transmission pockets in dollars ($202k/yr). Report both.
- **Location within a bus matters.** Westside Kern (`MIDWAY_1_N002`) and the three Kern-south
  nodes share the `MIDWAY` 230 bus and its relief, but absorb 13.7 vs 30–31 MWh/day.

**Bus mappings, checked 2026-11-28** (econ notebook Step 7b). Each node's 2025 congestion
component was correlated with an anchor node at each candidate bus, and with every other node:

| Mapping | Status | Evidence |
|---|---|---|
| Westlands, Sun Harvest → `PANOCHE` | verified | r = 0.98, 0.89 with the Panoche anchor |
| Q526C2 → `PANOCHE` | **remapped** from `GATES`, verified | r = 0.95 vs 0.47 at Gates |
| Newhall → `WILSON` | **remapped** from `PANOCHE`, weak | moves with Dairyland (r = 0.98), Panoche only 0.54 |
| Dairyland → `WILSON` | untested | the Wilson anchor has no 2025 prices (renamed since 2014) |
| Little Bear → `PANOCHE` | weak | 0.69 with Panoche; closer to Newhall/Dairyland (0.90/0.81) |
| Avenal → `GATES` | weak | its own pocket: best match Panoche 0.47, Gates 0.36 |
| Tejon, San Bernard, Adobe Solar → `MIDWAY` | weak | one pocket (r = 0.95–0.99 with each other), but Midway only 0.23–0.59 |

The node-to-node matrix shows three real pockets: **Westside** (Westlands, Q526C2, Sun
Harvest), **Dairyland–Newhall–Little Bear**, and **Kern-south**, plus Avenal alone. WECC240's
buses fit the first well and the other two loosely, so relief numbers there are the
weakest in the study.

**Q2 nodes — revised 2026-11-29 (Little Bear fails the FAF5 freight gate):**

| Role | Node → bus | Why |
|---|---|---|
| Primary | **Avenal** (`AVENAL_6_GN001`) → `GATES` 230 | Largest dollar value and largest storage gain; 8-line pocket. **11 km from I-5**, not on it (the node is by Avenal State Prison, not at Kettleman City) |
| Panoche case | **Westlands** (`PANOCHE_2_N055`) → `PANOCHE` 230 | Verified mapping, 3.8 km from I-5, needs 8% of passing trucks. Ranking A's Panoche pick. Absorbs 33.3 MWh/day with the knee battery; Q526C2, Ranking B's pick on a $0 tie-break, absorbs more (38.0) but is 15 km off I-5 |
| Contrast case | **Adobe Solar** (`S621AC_7_N001`, formerly "Arvin") → `MIDWAY` 230 | Weak prices, but the best freight site of the ten: 2.4 km from SR-99 at Wheeler Ridge |

*Dropped:* **Little Bear**, the old high-curtailment case. It absorbs the most of any node (42.9 MWh/day) but sees
about 100 trucks/day on SR-33, so a 9.9 MW hub there has no trucks to serve. The best grid site and the best
freight sites are different places — a poster point.

*With costs (Ranking B):* Avenal's economic battery is 0.8 MW / 3.8 MWh at 2025 costs + ITC (3.3 / 10.9 at 2035
costs), Westlands' is none, and Adobe Solar's is 1.3 / 2.3. The Q2 roles still hold. The knee sizes above are
what each node's battery is *worth*, not what is worth *building*.

**On-site solar — dropped 2026-11-20; under review.** All 100 of the hub's highest-load
hours fall at 17:00, so solar cannot shrink the connection, and in a solar pocket it
displaces the curtailed midday energy the hub is there to absorb. The final deliverable now
asks for a solar + storage mix, so the next model (below) makes solar MW a decision
variable with real costs. The expected answer is little or no solar in the export-constrained
pockets and possibly some where midday is not congested. That is a finding, not a gap.

**Step 3 — solar + battery + connection co-optimisation (done 2026-11-29,
`analysis/stage3_cooptimisation.ipynb`, code `analysis/cooptimize.py` → `data/processed/cooptimisation_*.csv`).** One annual LP per node chooses
solar MW, battery MW / MWh and connection MW at least total cost. Inputs: NREL ATB 2025 Moderate (2023 $ → 2025 $):
PV $1,465/kW_ac; battery $230/kWh + $476/kW, split from ATB's own 2 h / 4 h costs. Plus $400/kW interconnection
(2020 $), 7% real. Solar is a placeholder clear-sky profile until PVWatts profiles are pulled.

- **No solar in any curtailment pocket, in any case.** Strong-sun hours are negative-price there, so on-site solar
  displaces free grid energy and lowers curtailment absorbed. Solar appears only outside the pockets (≤ 1 MW at Metcalf
  and Altamont at 2035 costs; 1–3 MW under a forced connection cap).
- **Storage barely pays at 2025 costs.** No tax credit: nothing builds. With a 30% ITC (the decision case): Adobe Solar
  1.3 MW / 2.3 MWh ($18k/yr) and Avenal 0.8 MW / 3.8 MWh ($11k/yr). At ATB 2035 costs + ITC: Avenal 3.3 / 10.9
  ($78k/yr), Adobe Solar 1.9 / 5.0 ($51k/yr). The economic battery is small and 3–4 h long, well short of the knee
  studies' 6 MW / 18 MWh.
- **The connection is never shrunk voluntarily.** A 9 MW cap still pays at Adobe Solar and Avenal; 8 MW is net-negative
  everywhere.

**Next:** PVWatts solar profiles; revenue line (fleet charging price, LCFS, retail EV tariff); 2024 prices and
forecast-based dispatch for robustness; ~~FAF5 freight demand to size each hub~~ (done 11/29, Scaling §); reduced-connection Stage 1 headroom re-run.

**Duty-cycle sensitivity (done 2026-11-29, Kelsey, `analysis/stage2_profile_sensitivity.ipynb` →
`data/processed/profile_sensitivity.csv`).** Stage 2's sizing re-run with the other two NREL archetypes —
warehouse delivery (18.5 MW peak, 4.4% of energy 10:00–15:00) and beverage delivery (15.1 MW, 12.4%;
`charging_profile_8760_beverage.csv`) — at the eight passing nodes plus Metcalf. Food reproduces Stage 2
exactly. Averages over the six passing econ nodes:

| Profile | Absorbed, no battery | Absorbed, 6 MW / 18 MWh | Share of hub energy from curtailed power | Knee |
|---|---|---|---|---|
| Food | 24.5 MWh/day | 33.7 | 40% → 55% | 6 / 18 |
| Warehouse | 10.0 | 19.0 | 26% → 49% | 7–8 / 21–24 |
| Beverage | 7.2 | 17.1 | 20% → 48% | 7 / 21–28 |

- **Without storage the duty cycle decides a lot:** evening fleets absorb 59–71% less than food delivery,
  whose midday charging was doing much of the work.
- **The battery removes most of that dependence:** with it, every profile draws 48–55% of its energy from
  curtailed power, and the battery adds the same 9–10 MWh/day for each. The remaining MWh gap is hub size
  (14 and 13 GWh/yr vs 22). Evening fleets need a somewhat bigger battery.
- **The siting conclusion holds for every profile:** econ nodes 15–20 MWh/day with the battery, outage
  pockets 5–7, Metcalf 4–4.5. Without a battery, evening fleets favour Kern-south, whose negative prices run
  later into the afternoon.
- *Poster line:* "Site choice holds for every duty cycle tested. Without storage, evening-charging fleets
  absorb 60–70% less curtailment; with a 6 MW / 18 MWh battery, every fleet draws about half its energy from
  curtailed power."

**Caveats:** perfect foresight makes every number an upper bound; hourly prices; wholesale
value at nodal LMP, not a retail bill; one year (2025); the battery cycles 250–350 times a
year.

### Stage 3 — Check reliability *(the constraint)*

**N-1 done 2026-11-29** (`analysis/stage3_network.ipynb`, code `analysis/network.py` → `data/processed/n1_security.csv`,
`n1_caused_violations.csv`). DC power flow on the WECC240 snapshot plus every single-branch outage (LODF), loading as %
of rateC. Each node is run before load / with load (9.9 MW hub at peak) / with remedy (5.9 MW, the battery-shaved
connection), with every violation labelled caused or inherited:

| Result | |
|---|---|
| **Caused violations** | **None at any node**, at 9.9 MW or 5.9 MW. The N-1 gate passes everywhere |
| Inherited (snapshot) | 43 branches overloaded in some N-1 case before any hub (10 in CA, e.g. Midway–Los Banos 500 at 127%, Tesla 500 kV transformer at 136%) |
| Hub's effect on them | Worsens 6–9 by > 0.1 pp, at most +1.1 pp (Los Banos). The 5.9 MW remedy: ≤ 0.66 pp. Kern-south hubs reduce the worst branch (−0.45 pp) |
| N-1 hosting capacity | **405–2,844 MW** per bus before a new overloaded branch (Wilson 405 … Tesla 2,844); 9.9 MW is 0.3–2.4% of it. Per outage *case*, northern nodes have 4–26 MW, because the Tesla transformer already sits at 99–100% in 47 cases (inherited) |

The snapshot is a heavy-load case, not a midday export hour: Path 15 flows into Midway in it, so a Kern-south hub
slightly *raises* Midway–Los Banos 500 here and would relieve it in a curtailment hour. Adequacy (ΔLOLE / ΔEUE) passes too —
see below.

**Stronger congestion metric (same notebook, Part A → `congestion_line_flows.csv`).** The hub's hourly grid draw is
pushed through the shift factors onto each export line and summed over binding hours (congestion component < 0). On
the **key export line under its critical outage**, a trucks-only hub relieves **11–17.5 MWh/day** at the econ nodes
(Wilson pocket highest; Avenal 11.0) vs 0.9–4.8 at the transmission pockets and 2.1 at Metcalf. That is 1.6–2× the old
rating-weighted proxy, and it ranks Newhall and Dairyland first. Storage adds +2–4 MWh/day at the econ nodes (knee battery) or ≤ 0.8
(Ranking B). At peak that is 0.1–0.4% of the key line's rating: real, correctly signed relief at the margin, not a
cleared constraint.

**N-1 in a CONSTRUCTED midday export hour, beside the snapshot (2026-11-29, `analysis/stage3_n1_constructed.ipynb`
→ `n1_constructed.csv`, `n1_snapshot_vs_constructed.csv`).** Constructed, not measured: California load × 0.5; solar
injected at each pocket bus (2.0–3.7 GW) until its worst export line reaches 100% of rateC under N-1. That is the
export-constrained hour itself, built this way because WECC240's pocket buses hold almost no generation. Los Banos is
already over its limit (a Path 15 through-path in WECC240). Metcalf gets spring load only.

| Pocket | Worst export-line N-1 %, **snapshot** (before → with hub) | **CONSTRUCTED** (before → with hub) | Caused, snapshot / constructed |
|---|---|---|---|
| Gates | 70.6 → 70.4 | 100.0 → 99.9 | 0 / 0 |
| Panoche | 69.5 → 69.4 | 100.0 → 99.8 | 0 / 0 |
| Wilson | 34.8 → 35.1 | 100.0 → 99.5 | 0 / 0 |
| Midway | 126.5 → 126.7 | 100.0 → 99.9 | 0 / 0 |
| Tesla | 83.1 → 83.0 | 100.0 → 99.9 | 0 / 0 |
| Los Banos | 126.5 → 126.4 | 145.7 → 145.5 | 0 / 0 |
| Metcalf | 37.7 → 37.6 | 31.9 → 31.8 | 0 / 0 |

In the export-limited hour **the hub relieves the binding export line at every pocket** (−0.08 to −0.47 pp at 9.9
MW). The snapshot's rises at Wilson and Midway were the snapshot's flow direction. **No caused violation in either
hour.** Constructed-hour hosting capacity is 25–1,389 MW. The low values are set by remote lines at the edge of
the constructed balance (Imperial–Devers 230 for Panoche), not by headroom at the pocket.

**Key lines checked against CAISO's binding constraints (2026-11-29, `analysis/stage3_binding_constraints.ipynb`,
code `constraints.py` → `binding_constraints_*.csv`).** CAISO OASIS day-ahead shadow prices for every binding
constraint in 2025 (`PRC_NOMOGRAM`, 437 constraints):

| Pocket | WECC240 key line binds? | What actually binds | Explains the node's congestion hours |
|---|---|---|---|
| Wilson | no | Le Grand–Adera Tap **115 kV** (2,637 h) | 70% |
| Midway (Kern-south) | no | SC21A tap–Arvin **70 kV** (2,111 h, $237) | 41% |
| Panoche | no | Los Banos–Panoche 230 #2 (1,598 h, $126), Panoche–Gates 230 #2 | 45–49% |
| Gates (Avenal) | yes (627 h) | Kettleman–Gates **70 kV** (923 h, $90) | 24% (key line 9%) |
| Los Banos | **yes** (1,598 h, $126, top constraint) | same | 20% |
| Tesla | no | Tesla–Los Banos 500 (316 h) | ~0% |

**The congestion is real; the key lines mostly aren't it.** Two of seven bind, neither under the model's critical
outage. In four pockets the binding element is a **70–115 kV line WECC240 doesn't model**. Consequences: (1) the
congestion metric has the right pocket but often the wrong line. Re-run it on the binding lines WECC240 has; for the
local lines, a hub on the constrained side relieves nearly one-for-one, and those lines are rated tens of MW, so a 9.9
MW hub is material. (2) The N-1 gate must be repeated on the local 70–115 kV system (needs PG&E's model). (3) Siting
must name the constrained-side substation (Arvin 70 kV, Adera 115 kV, Kettleman 70 kV), not just the pocket. Day-ahead
binding hours are compared with real-time congestion, so the overlaps are conservative.

**Congestion relief re-run on the lines CAISO confirmed bind (2026-11-29, `analysis/stage3_congestion_confirmed.ipynb`
→ `congestion_confirmed_*.csv`).** Three binding constraints are in WECC240: Los Banos–Panoche 230 (1,760 h, $125),
Panoche–Gates 230 (1,160 h, $101) and Gates1–Midway 500 (528 h, $19). The relief is computed under CAISO's own
contingency, in CAISO's binding hours, valued at CAISO's shadow prices. All three bind **northward** (Midway → Gates →
Panoche → Los Banos), so a hub relieves the lines downstream of it and loads the ones upstream. Net value for a 9.9 MW
hub: **Avenal +$189k/yr, Panoche +$150k, Wilson +$80k, Kern-south +$49k, Metcalf −$18k, Los Banos −$440k.** Los
Banos sits at the receiving end of the most valuable constraint, reversing the model's earlier relief result. The
largest values are local and not in WECC240 (Arvin 70 kV clears at $278/MWh: up to about $3M/yr for a hub on its
constrained side, an upper bound).

Each surviving design must pass, not score:

| Check | Standard | Source |
|---|---|---|
| **N-1 and N-1-1 contingency** | No post-contingency overload. Report loading as % of **rateC** (emergency rating), base vs. each case. Runs on WECC240 | NERC TPL Table 1, [L6 §5](../Study/L6-PowerFlow.md) |
| **Adequacy not degraded** | ΔLOLE and ΔEUE ≈ 0 or better. Zonal — needs no topology | COPT code from `PSETS/PSET 2 - Reliability/` |

The two gates run on different systems. Security needs branch topology and lives on
WECC240; adequacy is zonal and runs anywhere. Say which is which.

**Adequacy done 2026-11-29 — passes** (`analysis/stage3_adequacy.ipynb` → `data/processed/adequacy_*.csv`).
PSET 2's COPT → LOLP → LOLE machinery ([L4](../Study/L4-ReliabilityEvaluation.md)), generalised from five
identical units to WECC240's 104 California units (92 GW) by adding one unit at a time; it reproduces
PSET 2's binomial table exactly. One forced-outage rate (6%) for every unit, since WECC240 has no fuel
types. CAISO 2025 hourly load, scaled ×1.824 so the base case meets the 1-in-10 standard (0.1 days/yr);
imports are folded into that calibration.

| Case | LOLE (days/yr) | Δ LOLE | EUE (MWh/yr) | Δ EUE |
|---|---|---|---|---|
| No hub | 0.1000 | — | 433.1 | — |
| Hub, trucks only (9.9 MW) | 0.1004 | +0.0004 | 434.5 | +1.4 |
| Hub + 6 MW / 18 MWh battery | 0.1003 | +0.0003 | 434.1 | +1.0 |

- **Not measurably degraded:** +0.4% of the standard, one extra day short every ~2,400 years. Robust to the
  outage rate (4–8%: Δ LOLE 0.0003–0.0004 days/yr).
- **The battery shrinks the increase but doesn't erase it** (EUE increase down a third, LOLE down a quarter).
  The hub peaks at 17:00 and the system at 18:00, so a battery spent holding the hub to 5.9 MW is empty by
  the system's peak. Run against the system's peak instead, it would help more; the gate doesn't need it.
- *Poster line:* "Adequacy not degraded: a 9.9 MW hub adds 0.0004 days/yr to a 0.1 days/yr loss-of-load
  standard." 

**Why the result is the same at every node.** The check is single-area ("copper plate"): every California
generator can serve every MW of load. That is PSET 2's logic — five units serving one load, no network —
and the COPT → LOLE method assumes it by construction. It is also how system adequacy is judged in practice
(CAISO's planning reserve margin and the 1-in-10 standard are system-wide); location is handled separately,
through local capacity requirements and deliverability.

In reality location cuts the project's way. A hub in an **export-constrained** pocket (Avenal, Westlands,
Adobe Solar) is served by generation that is already stranded and needs no import capability, so the zonal
number *overstates* its effect. A hub at `METCALF`, inside the Bay Area's **import-constrained** load
pocket, draws on scarce import capability, so the zonal number *understates* it
([L8 §2](../Study/L8-ResourceAdequacy.md)). The locational reliability test is N-1, which passes at every
node. Showing the adequacy difference in numbers needs a multi-area model (a COPT per zone, linked by
transmission limits) — out of scope, and at 9.9 MW it would not change the answer. *Poster clause:* "zonal
check (PSET 2 method); in an export-constrained pocket the hub is served by stranded local generation, so
the real effect is smaller still."

**Cost side:** annualize hub capital and the interconnection saving with the DCF and
CRF methods from [L2](../Study/L2-EngineeringEconomics.md). Benchmark the saving against
the share-of-capex figures in [L3 §4](../Study/L3-TechnologiesInterconnection.md)
(5–10% of capex for projects that complete, 20–40% for those that withdraw), and label
it an estimate.

We do **not** claim an avoided system upgrade. That needs a planned upgrade the hub
defers, and none has been identified. The defensible claim is a smaller connection for
the hub itself.

**Sensitivities on the winning design:** battery size, battery cost, solar
build-out in the pocket, freight electrification pace, discount rate. *Done:* duty cycle (warehouse and
beverage delivery, §4 Stage 2), forced-outage rate for adequacy (4–8%), freight-gate threshold and mapping
strictness (`site_selection.ipynb`).

### Scaling — beyond one hub *(separate from the single-hub results above)*

**Done 2026-11-29** (`analysis/scaling.ipynb`, code `analysis/scaling.py` → `data/processed/scaling_*.csv`). Every
result above is for one 9.9 MW hub. This section asks how much hub capacity it takes to absorb a meaningful share of
each pocket's curtailment, and which limit binds first.

**Denominator:** CAISO Curtailed and Non-Operational Generator daily reports, 2025-11-05 to 2026-11-04 (365 files,
`data/raw/caiso_curtailment_daily/`). Only *transmission-induced* rows count, and only solar and wind. CAISO's
capacity × hours is converted to energy actually lost hour by hour (clear-sky solar profile, flat 35% wind). Each
resource is placed in the nearest project pocket within 30 km.

| Pocket | Energy lost (GWh/yr) | One hub absorbs | MW for 10 / 25 / 50% | 50% with battery | 25% size vs N-1 hosting (branch / outage case) | Binds first |
|---|---|---|---|---|---|---|
| Los Banos (Pacheco wind) | 161 | 8% | 12 / 40 / 177 | 81 MW | 40 vs 541 / 109 MW | **freight demand**: 43% of SR-33's five-axle trucks |
| Altamont / Tesla (wind) | 103 | 9% | 11 / 27 / 122 | 54 MW | 27 vs 2,844 / **4.3 MW** | **network**: new outage cases on the inherited Tesla transformer limit |
| Gates (Avenal) | 2.7 | 46% | 1.5 / 4 / 11 | 6 MW | — | little recorded |
| Panoche | 1.5 | 40% | 1.8 / 5.5 / 14 | 8 MW | — | little recorded |
| Midway | 0.7 | 23% | 3.6 / 11 / 33 | 15 MW | — | little recorded |
| Wilson, Metcalf | 0 | — | — | — | — | none recorded |

- **The two curtailment types sit in different places.** Transmission-induced curtailment is in the wind pockets
  (98% at Los Banos and Altamont). The negative-price pockets curtail economically, which this report doesn't
  record, so their numbers here are a lower bound. That is the same disagreement as Stage 1's two screens.
- **Absorbing a quarter of a wind pocket's transmission-induced curtailment takes 3–4 hubs (27–40 MW)**, 1–8% of
  branch-level N-1 hosting capacity. No caused N-1 violation at those sizes. Trucks alone can't pass about 80%
  (no overnight charging); a battery can.
- **Above about 41 MW (Altamont) and 67 MW (Los Banos), single-hub results stop scaling:** hub load passes 15% of a
  typical curtailment hour.
- *Caveat:* transmission-induced limits are operator-set during outages. Co-located load helps only where the limit
  is on the pocket's net export and operations recognise the load.

**Part B — economic (negative-price) curtailment** (same notebook → `scaling_economic_summary.csv`). CAISO stopped
publishing curtailment by location on 2025-06-01, so it is allocated: 2025 wind + solar curtailment (3.77 TWh) × **92%
local** (CAISO year-end 2024 curtailment report: local economic 3.15 of 3.42 TWh) × the pocket's share of fleet solar +
wind MW × its negative-hour share relative to the 14-node median, spread over its negative-price hours with a solar
shape.

| Pocket | Located solar + wind MW | Economic curtailment (GWh/yr, lower bound) | One hub absorbs | MW for 10 / 25 / 50% | **Hub MW per 100 MW solar + wind, 25%** |
|---|---|---|---|---|---|
| Midway | 167 | 17.0 | 44% | 2.1 / 5.5 / 11 | 3.3 |
| Panoche | 148 | 15.8 | 52% | 1.8 / 4.5 / 9.3 | 3.0 |
| Los Banos | 424 | 11.9 | 20% | 5.0 / 12.6 / 26 | 3.0 |
| Gates | 91 | 11.3 | 67% | 1.1 / 2.8 / 5.7 | 3.1 |
| Altamont / Tesla | 175 | 3.1 | 48% | 2.0 / 5.0 / 10 | 2.9 |
| Wilson | not located | — | — | — | — |

**About 3 MW of hubs per 100 MW of pocket solar + wind absorbs a quarter of its economic curtailment**, at every pocket.
The ratio doesn't depend on the capacity undercount (only 13% of fleet MW is located). Economic curtailment is midday
and daily, which matches the truck profile, so one hub takes a far larger share of it than of the multi-day
transmission-induced blocks.

### Freight demand — FAF5 truck flows (2026-11-29)

**`freight_faf5.ipynb`, `freight.py` → `data/processed/faf5_node_flows.csv`.** FHWA FAF5 2022 highway assignment
(daily combination-unit truck trips, both directions) joined by link ID to the NTAD FAF5 network. For each node, the busiest
link within 10 miles. The 9.9 MW profile is 250 trucks/day, so the share of passing CU trucks a 9.9 MW hub needs is
250 / CU trips. Holding the profile shape, hub MW = 9.9 × (capture × CU trips) / 250.

| Node group | Busiest road (≤10 mi) | CU trucks/day | Share needed for 9.9 MW | MW at 2.5% capture (1–5%) |
|---|---|---|---|---|
| Kern: Adobe Solar, San Bernard, Tejon | I-5 (Grapevine) | 4,068 | 6% | 4.0 (1.6–8.1) |
| Westside Kern (Midway) | I-5 | 3,415 | 7% | 3.4 |
| Avenal, Huron, Westlands | I-5 | 3,030–3,240 | 8% | 3.0–3.2 |
| Los Banos | I-5 | 2,946 | 8.5% | 2.9 |
| Altamont (Vasco) | I-580 | 2,101 | 12% | 2.1 |
| Dairyland | SR-99 | 1,444 | 17% | 1.4 |
| Little Bear, Newhall, Sun Harvest | SR-33 | 100–145 | >100% | ≈0.1 |
| San Jose (status quo) | US-101 | 798 | 31% | 0.8 |

- **The I-5 and Kern nodes have the freight for a 9.9 MW hub at 6–8% capture; the SR-33 nodes do not have it at any
  capture.** Little Bear and Newhall already fail the 10-mile freight gate. Sun Harvest passes it on SR-152's Caltrans
  count, but FAF5 puts only ~145 CU trucks/day on SR-152 there, because most of that freight turns onto I-5 at Los Banos. Little Bear and Sun Harvest are 20–22 km from I-5
  (`cu_trips_max_25km`), so a hub there works only if trucks detour about 20 km.
- **San Jose's freight is mostly urban delivery, which FAF5 doesn't count.** FAF5 counts only freight between FAF zones,
  so it sits at 15–36% of Caltrans' 5-axle AADT on the same road. That low reading does not mean the status-quo site lacks
  demand.
- **Hub size is an assumption about capture, not a measurement.** At 2.5% capture the I-5 nodes support 3–4 MW, below the
  modelled 9.9 MW. At that size every single-hub energy result scales down in proportion. The siting comparison is
  like-for-like, so it is unchanged.

---

## 5. Benefit (4 pts)

Report every site's own value, with the status-quo site (`METCALF`) as a row of the same
table, so the comparison is read across rows rather than built into the numbers.

**Headline table (2026-11-29, `figures/poster/headline_table`, data in
`data/processed/poster_headline_table.csv`).** One 9.9 MW food-delivery hub at every site that
passes the three gates, and at Metcalf. All of 2025, perfect-foresight dispatch.

| Site (pocket) | Relief / MW | Trucks needed | Absorbed, trucks only → + 6/18 battery (MWh/day) | Battery value before cost ($k/yr) | Trucks' relief value on CAISO-binding lines ($k/yr) | N-1 new overloads |
|---|---|---|---|---|---|---|
| **Avenal** (Gates) | +0.148 | 8% | 27.8 → 39.1 | 690 | +189 | 0 |
| **Westlands** (Panoche) | +0.167 | 8% | 23.9 → 33.3 | 295 | +150 | 0 |
| **Adobe Solar** (Midway) | +0.158 | 6% | 23.2 → 31.2 | 368 | +49 | 0 |
| Huron (Panoche) | +0.167 | 8% | 27.6 → 38.0 | 287 | +150 | 0 |
| San Bernard (Midway) | +0.158 | 6% | 22.6 → 30.7 | 345 | +49 | 0 |
| Tejon (Midway) | +0.158 | 6% | 21.9 → 30.1 | 312 | +49 | 0 |
| Los Banos (outage pocket) | +0.141 | 8.5% | 6.5 → 9.4 | 151 | −440 | 0 |
| Westside Kern (outage pocket) | +0.158 | 7% | 9.8 → 13.7 | 113 | +49 | 0 |
| *Metcalf (status quo)* | +0.096 | 31% | 5.2 → 7.5 | 202 | −18 | 0 |

*Battery value is before the battery's cost:* with 2025 costs and the 30% tax credit only Avenal
and Adobe Solar build one, and a small one; without the credit none does. *The binding-line
column is the trucks alone*, on the three 230/500 kV lines CAISO confirmed bind; local
70–115 kV constraints are not in WECC240. *Adequacy:* +0.0004 days/yr, every site.

**Poster headline:** *"Inside a curtailment pocket, the same hub absorbs 4–5× more"* — 21.9–27.8
vs 5.2 MWh/day with trucks only, 30.1–39.1 vs 7.5 with the battery, no new N-1 overload anywhere.
**Robustness:** the site order holds for warehouse and beverage duty cycles (§4, Stage 2), for
outage rates of 4–8% in the adequacy check; how the shortlist moves with the freight and mapping
gate settings is tabled in `site_selection.ipynb`.

**Supporting: siting versus the status quo (2026-11-29, `analysis/siting_vs_status_quo.ipynb` →
`data/processed/siting_vs_status_quo.csv`).** The same 9.9 MW trucks-only hub at each node, minus the same hub at
Metcalf. Metcalf's own row is the zero anchor.

| Node | Δ curtailment absorbed (MWh/day) | Δ key-line relief, N-1 (MWh/day) | Caused N-1 violations (pocket / Metcalf) | Δ inherited branches worsened | Δ key-line worst N-1 loading, snapshot (pp)* |
|---|---|---|---|---|---|
| San Bernard (Kern) | +17.4 | +21.9 | 0 / 0 | +1 | +0.26 |
| Tejon / Grapevine | +16.7 | +21.9 | 0 / 0 | +1 | +0.26 |
| Adobe Solar / Wheeler Ridge | +18.0 | +21.9 | 0 / 0 | +1 | +0.26 |
| Newhall (PG&E) | +28.2 | +18.6 | 0 / 0 | +2 | +0.30 |
| Dairyland / Adera | +27.2 | +18.5 | 0 / 0 | +2 | +0.30 |
| Little Bear / Mendota | +30.0 | +18.0 | 0 / 0 | 0 | +0.42 |
| Huron / Schindler (Q526C2) | +22.4 | +16.4 | 0 / 0 | 0 | +0.42 |
| Westlands | +18.7 | +16.1 | 0 / 0 | 0 | +0.42 |
| Sun Harvest / Dos Palos | +17.0 | +15.6 | 0 / 0 | 0 | +0.42 |
| Westside Kern | +4.6 | +8.8 | 0 / 0 | +1 | +0.26 |
| Avenal | +22.6 | +5.6 | 0 / 0 | 0 | −0.05 |
| Los Banos / Pacheco | +1.3 | +3.6 | 0 / 0 | 0 | +1.11 |
| Altamont | −1.0 | +0.4 | 0 / 0 | +3 | −0.06 |
| *San Jose (Metcalf), status quo* | *0* | *0* | *0 / 0* | *0* | *0* |

A Metcalf hub *adds* flow to the Panoche, Wilson and Midway key lines under N-1, so siting decides the sign. Avenal's
key line (Midway–Gates 500) is large and shared, and a Metcalf hub partly relieves it too. The notebook also reports
the key line's worst N-1 loading in the WECC240 snapshot (last column).

\* *Snapshot sign, not export-hour sign.* In WECC240's heavy-load case the Panoche, Wilson and Los Banos pockets
**import** (−422, −432 and −238 MW net) and Midway–Los Banos 500 flows *into* Midway. So adding load there raises
those key lines' worst N-1 loading: +0.26 to +0.42 pp, and +1.11 pp at Los Banos. In a midday export hour, which is when these
constraints bind, the same load lowers them. Gates and Tesla export in the snapshot, and Avenal (−0.05) and
Altamont (−0.06) show the expected sign. It is reported to be transparent about the snapshot, not as evidence
the hub worsens these lines.

*This supporting table is Alice's difference-from-Metcalf view. It includes the four nodes that
later failed the freight gate, and its key-line relief uses the model's key lines, which mostly
don't bind in practice — the headline table's CAISO-binding column replaces it.*


As delivered on the 10/28 deck, and what each became:

| Metric evaluated | Promised | Result |
|---|---|---|
| **Δ Post-contingency loading on the binding line** | Adding load frees headroom | Right sign but small: −0.08 to −0.47 pp in a constructed export hour. Not a headline (§2) |
| **Δ Curtailment** | Renewable energy used instead of spilled | **The headline:** 4–5× more absorbed inside a pocket than at Metcalf |
| **Interconnection capacity required** vs. charging power | A 20 MW hub may need only ~6 MW | A 9.9 MW hub can get to 5.9 MW with a 6 MW / 18 MWh battery, but only by giving up its curtailment gain; 9 MW keeps 87–91% of it. With costs, no node shrinks the connection |
| **Peak grid draw and load factor** | Flatter, smaller connection | Food delivery: 9.9 MW peak, 25.8% load factor; the battery cuts the peak, not the energy |

~~**Open gap:** the Approach slide ranks on congestion relieved and nothing measures
it.~~ **Closed 2026-11-19.** The share of real-time intervals at a negative price is
that measure, and it is a dispatch phenomenon rather than a price spread, which is
what [L10 §2](../Study/L10-EconomicTransmissionPlanning.md) asks for. Alice's Step 8
turns it into MWh/day of curtailment avoided, with and without a battery.

**Dropped, recorded so we do not re-argue them:**

| Metric | Why |
|---|---|
| Avoided interconnection cost ($/yr) | No defensible $/kW exists for *load* interconnection, and NREL's EVI-X explicitly excludes grid upgrade costs. Would need the Kevala substation and feeder tables in the DOE Multi-State Transportation Electrification Impact Study. Revive only if those come together |
| Corridor nodes that can host the hub (count) | Every node hosts the 9.9 MW hub 40–400× over (N-1 hosting 405–2,844 MW per bus), so the count is "all of them" and the two-pass screen was dropped |
| Solar self-consumption (%) | Partly duplicates peak grid draw |

**Reliability rows — reported as gates, not benefits:**

| Check | Result reported as |
|---|---|
| N-1 / N-1-1 performance | Pass / fail. **Passes:** no new overload at any node, in the snapshot or the constructed export hour (§4, Stage 3). The local 70–115 kV system needs PG&E's model |
| Δ LOLE, Δ EUE | Unchanged or better — adequacy not degraded. **Passes:** +0.0004 days/yr, +1.4 MWh/yr (§4, Stage 3) |

Say plainly which numbers the model produced and which are estimates. CO₂ and diesel
PM co-benefits, if included, are post-processing estimates — not model outputs.

---

## 6. Test system, tools, data

**Network: WECC240** — `data/raw/wecc240[4].m`, supplied by the professor. A reduced
243-bus model of the Western Interconnection, converted from PSS/E by MATPOWER 5.1.
451 branches, 230 generators. **Area 2 is California**: 142 buses, 45.1 GW.

All three candidate pockets are distinct, correctly named buses, and **Path 15 is
explicitly modelled** as Los Banos ↔ Gates ↔ Midway:

**Pockets are defined by name stem** — one substation, every voltage. The three the
outage screen picked are carried as the contrast case:

| Pocket | Buses in WECC240 | Rated export lines |
|---|---|---|
| **`TESLA`** (Altamont, outage rank 1) | 3903, 3923, 3933 | 14 |
| **`MIDWAY`** (Westside Kern, rank 2) | 3803, 3805, 3835, 3892–3897 | 6 |
| **`LOSBANOS`** (Pacheco, rank 3) | 3901, 3917 | 6 |
| **`METCALF`** (status quo) | 3301, 3303, 3333 | 8 |

Path 15 is explicitly modelled as Los Banos ↔ Gates ↔ Midway.

**The live shortlist is the ten economic-curtailment nodes**, mapped to buses in
`screening/econ_nodes_screen_complete.ipynb`: Avenal→`GATES`, Dairyland→`WILSON`,
Newhall→`WILSON`, Little Bear→`PANOCHE`, Westlands→`PANOCHE`, Q526C2→`PANOCHE`,
Tejon→`MIDWAY`, Sun Harvest→`PANOCHE`, San Bernard→`MIDWAY`, Adobe Solar→`MIDWAY`
(corrected 2026-11-24 and 11-28). Each mapping is now marked `verified`, `weak` or `untested`
from a congestion-price check (§4, Stage 2). Four collapse onto `PANOCHE` 230 and three onto
`MIDWAY` 230, so they are pockets, not separate results.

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
| Economic curtailment, congestion | CAISO OASIS real-time 15-min nodal LMPs via `gridstatus` — **done**, `data/CAISO LMP - *.ipynb` → `data/economic_curtailment_nodes.xlsx`. Ranked on 24 sample days (mixing 2025 and 2026); **re-run on all of 2025** (`data/raw/caiso_oasis_lmp_2025/`, 2026-11-24). Levels moved by under 2 MWh/day, so the sample bias was small |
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

Roles as of **2026-11-29**, both columns. Roles have shifted since the pitch deck, where
Alice led modelling and Kelsey led geospatial siting.

| | Kelsey | Alice |
|---|---|---|
| **Now** | Poster: the story, which results go on it, figures, layout | Current Wilson anchor node (to test Dairyland's mapping); PVWatts solar profiles |
| **Next** | L12 study framing; mock run-through | Revenue line (fleet charging price, LCFS, retail EV tariff) |
| **Done** | **Network screen (Q1):** WECC240 reader, shift factors, LODFs validated by brute force, distributed slack proven slack-invariant, name-stem pockets, Pacheco corridor, parallel-circuit fix, first N-1 sweep, the negative result that retired the constructed snapshot, siting-relief and hosting-capacity figures (392–4,104 MW). **Charging profile:** 8,760-hour food-delivery and warehouse profiles, including the dwell-gate fix that set the 9.9 MW peak every later result uses. **Framing decisions:** anchor moved to economic curtailment; the status-quo argument (`METCALF` +0.096); on-site solar dropped on the 17:00-peak evidence (later confirmed by the co-optimisation). **11/29:** FAF5 freight gate (drops Little Bear, Newhall, Sun Harvest, Dairyland) and Westlands as the Q2 Panoche case; poster figure set (`poster_figures.py`), colour-checked for accessibility; **adequacy gate** (`stage3_adequacy.ipynb`, passes); **duty-cycle sensitivity** (warehouse and beverage profiles, `stage2_profile_sensitivity.ipynb`). **Also:** repo, OUTLINE upkeep through 11/20, 6-bus mechanism figure, curtailment trend, econ screen re-run at 9.9 MW | Pocket ranking, freight overlay, Appendix A cross-check, workbook, OASIS pull and economic-curtailment screen, node locations + freight access, full-year 2025 prices, Q2 storage sizing (14 nodes), bus-mapping price check, **site-selection rule (Rankings A and B), solar + storage + connection co-optimisation, line-flow congestion metric, N-1 security check**, **CAISO binding-constraint check and relief on the confirmed lines, N-1 in a constructed export hour, scaling against transmission-induced and economic curtailment, wind-value Ranking B, siting vs status quo, FAF5 freight flows** |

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

**Duty cycle: food delivery, with warehouse and beverage delivery as sensitivities.** Of the
three archetypes in the NREL data, food delivery is the one that looks like corridor
freight — 130 miles/day against 76 and 82, runs to 437 miles, departures from 03:35,
so a round-the-clock regional operation rather than a nine-to-five depot. It is also
the conservative pick for the connection: it has the lowest peak and the best load factor of the
three. For curtailment it is the *favourable* case, because it charges at midday — the duty-cycle
sensitivity (§4, Stage 2) measures how much that matters. Warehouse delivery is the other plausible read
of a Tracy hub (regional runs out of a distribution centre); beverage delivery, the third NREL archetype,
was added as a second sensitivity on 2026-11-29 (`charging_profile_8760_beverage.csv`).

**First result, and it contradicts the pitch.** At 350 kW a truck replaces a day's
driving in well under an hour, so dwell length barely constrains anything — the
profile is the distribution of *when trucks are parked*, not an overnight charge.
250 trucks/day:

| | Food (primary) | Warehouse (sensitivity) | Beverage (sensitivity) |
|---|---|---|---|
| Peak | **9.9 MW** at 17:00 | 18.5 MW at 17:00 | 15.1 MW at 18:00 |
| Load factor | **25.8%** | 8.7% | 9.9% |
| Energy per weekday | 70.8 MWh (1.8× NACFE's largest depot) | 44.8 MWh | 41.5 MWh |
| Energy 10:00–15:00 | **39.6%** | 4.4% | 12.4% |
| Energy 22:00–06:00 | 1.9% | 0.1% | 1.6% |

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
better load factor the peak-to-average gap is large, and that gap is what a battery
closes. The hub is peak-constrained, not energy-constrained, so reaching
20–40 MW needs more trucks or faster chargers, not more energy.

Two things decide the shape:

- **Duty cycle mix.** Drayage dwells and charges overnight; regional haul takes midday
  top-ups. The mix decides whether the hub's draw lines up with the pocket's surplus.
- **Whether the anchor pocket is solar or wind — ~~settled: wind~~ re-settled 2026-11-19: solar** (§2). Hour-matching
  turns out not to be where the value is, so the profile does not need to chase a
  particular hour.

### Alice — siting, sizing and network checks

**Done — the OASIS pull and the economic-curtailment screen.** 12 Colab notebooks
(`data/CAISO LMP - *.ipynb`) pulling CAISO real-time 15-minute LMPs for every pricing
node, ranked on negative-price persistence →
`data/economic_curtailment_nodes.xlsx` → `screening/econ_nodes_screen_complete.ipynb`,
which runs all ten through the shift-factor machinery and a battery absorption model.
All ten relieve their own corridor; the status-quo site does not. Storage shows a knee
at 5 MW / 10 MWh.

**Open on this work:**
- ~~The 24 sample days **mix two years**.~~ **Re-run on all of 2025, 2026-11-24.** Curtailment
  levels moved by under 2 MWh/day at every node, so the bias was small; the ranking among
  the top five tightened (Little Bear first, Avenal fifth).
- ~~Absorption numbers run against the old 11.5 MW load shape.~~ **Re-run 2026-11-20
  on the 9.9 MW profile.** Prices reproduced exactly; ranking unchanged. `HUB_MW` is
  now read from the profile. The notebook's summary now records the three Q2 nodes.
- ~~Bus mappings all marked `VERIFY`.~~ **Checked 2026-11-28** against congestion prices:
  three verified, two remapped (Q526C2 → `PANOCHE`, Newhall → `WILSON`), the rest weak or
  untested (§4, Stage 2). Still open: a current Wilson anchor node, and a better bus
  for Kern-south.
- Node locations, freight distances and trading hubs: `data/processed/nodes_master.csv`.

**Done since 2026-11-24** (details in §4):
- **Node locations and freight access** — `screening/nodes_master.ipynb` → `nodes_master.csv`: lat/lon for 14
  nodes, km to the nearest route with ≥ 2,000 five-axle trucks/day, trading hub. It corrected five node labels
  (Newhall, San Bernard, Adobe Solar, Q526C2, Sun Harvest).
- **Q2 storage sizing at 14 nodes** — `stage2_storage_sizing.ipynb`, `stage2_storage_value.ipynb`,
  `stage2_congestion_pockets.ipynb`: knee about 6 MW / 18 MWh everywhere. Avenal leads in dollars, Little Bear in
  MWh. The transmission pockets come last.
- **Bus-mapping price check** — econ notebook Step 7b: three verified, two remapped, the rest weak or untested.
- **Site-selection rule** — `site_selection.ipynb`: three gates, then a rank, one site per pocket. Ranking A
  (before costs): Avenal, San Bernard, Westlands, Los Banos. Ranking B (with costs): Adobe Solar, Avenal, Q526C2,
  Los Banos (FAF5 freight gate, 2026-11-29).
- **Solar + storage + connection co-optimisation** — `stage3_cooptimisation.ipynb`, `cooptimize.py`, on NREL ATB
  2025 costs: no solar in any curtailment pocket; storage pays only at Adobe Solar and Avenal, with the ITC.
- **Line-flow congestion metric and N-1 check** — `stage3_network.ipynb`, `network.py`: 11–17.5 MWh/day of relief
  on the key export line (N-1) at the econ nodes; no caused N-1 violation at any node; hosting capacity
  405–2,844 MW per bus.

- **FAF5 freight flows** — `freight_faf5.ipynb`, `freight.py`: I-5 and Kern nodes need 6–8% of passing CU trucks for
  9.9 MW; the SR-33 nodes (Little Bear, Newhall, Sun Harvest) have ~100–145 CU trucks/day within 10 miles.

**Open:** a current Wilson anchor node; PVWatts solar (now a clear-sky placeholder); the revenue line.

### Working agreement

- The repo is the shared source of truth. The workbook is binary — **one editor at a
  time**.
- Branch for anything that touches another person's files.

---

## 9. Open questions

1. ~~**Is the anchor pocket wind or solar?**~~ ~~Settled 2026-11-15: wind.~~
   **Re-settled 2026-11-19: solar.** The wind answer described Altamont, and Altamont
   is no longer the anchor — it does not appear in the economic-curtailment top ten.
   All ten nodes that do are daytime-negative. See §2.
2. ~~**Does the constraint show up in WECC240 in a belly hour?**~~ **Dropped.** The
   screen assumes no operating hour at all: flow direction comes from the definition
   of an export-constrained pocket, and the unknown loading level is a swept x-axis.
3. ~~**Do the pocket rankings survive economic curtailment?**~~ **Answered
   2026-11-19: no.** Altamont ranked first on outage GWh and is absent from the
   economic ranking. The anchor moved. This is the project's main finding, not a
   setback — the two screens measure different things and only their product sites a
   hub.
4. ~~**Which two or three nodes go into Q2?**~~ **Answered; revised 2026-11-29.** Avenal
   (`GATES`) primary, Westlands (`PANOCHE`) Panoche case, Adobe Solar (`MIDWAY`)
   contrast. Little Bear dropped: it fails the FAF5 freight gate. See §4, Stage 2.
5. ~~**Solar + storage mix?**~~ **Answered 2026-11-29: no on-site solar.** The co-optimisation with
   costs never builds solar inside a curtailment pocket (§4, Stage 2), confirming the 2026-11-20 decision.
6. **Adequacy or security?** Which reliability check the professor wants emphasized.
   We carry both as gates; they run on different systems (§4, Stage 3).
7. **Report or poster only** for the final deliverable?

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
- ~~**Early Nov**~~ — pocket screening, freight overlay, Appendix A check, repo. **Done.**
- ~~**11/13–11/18**~~ — WECC240 reader and ISF port; 8,760-hour charging profile;
  OASIS pull and economic-curtailment screen. **Done.**
- ~~**11/18–11/19**~~ — Stage 1 screen documented; distributed slack verified
  slack-invariant; pockets moved to the name-stem rule; anchor moved to economic
  curtailment. **Done.**
- **11/20** — econ screen re-run on the 9.9 MW profile; Q2 nodes picked; on-site solar
  dropped. **Done.**
- ~~**11/20–11/28**~~ — node locations and freight access (`nodes_master.csv`); four bus
  mappings corrected; full-year 2025 prices; Q2 sizing at all 14 nodes (storage knee,
  connection trade-off, LMP value); bus mappings checked against congestion prices. **Done.**
- ~~**11/29**~~ — solar + storage + connection co-optimisation (Ranking B); line-flow congestion metric; N-1 check. **Done.**
- ~~**11/29**~~ — siting vs status quo; scaling against CAISO transmission-induced and economic curtailment; wind-value Ranking B; key lines checked against CAISO binding constraints; N-1 in a constructed midday export hour. **Done.**
- ~~**11/29**~~ — FAF5 freight flows at each node; demand-based hub size. **Done.**
- ~~**11/29**~~ — FAF5 freight gate; poster figures; adequacy gate (passes); duty-cycle sensitivity. **Done** (Kelsey).
- **11/30–12/03** — poster layout and mock run-through. Four figures (`figures/poster/`): `relief_study_pockets` (why it works), `site_screen` (where), `headline_table` (what happens), `battery_cost_cases` (what to build); duty-cycle robustness as a one-line callout. PVWatts solar (Alice).
- **12/4** — poster session, 1:30–2:50 PM.

Every gate has run. What's left is the poster.
