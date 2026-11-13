# Handoff prompt — visuals and metrics

*Copy everything below the line into a new chat.*

---

I'm a graduate student in ENERGY 176/276 (Electric System Planning with Emerging
Generation Technologies and Large Loads), Stanford, Fall 2026. I need help building
**plots, visuals, and metrics** for a project presentation. I do not need help
redesigning the project — the plan below is settled. Please work inside it.

**A note on how I learn:** please write and explain things in simple, concise
language. Short sentences. I'd rather have a clear answer than a thorough one.

## The project

Siting electric freight charging hubs (delivery trucks, not personal vehicles) inside
export-constrained pockets of the grid, so their load absorbs renewable energy that
would otherwise be curtailed.

Two research questions:

1. **Where** along a freight corridor should charging hubs go, so their load lands
   inside export-constrained pockets and absorbs energy that would otherwise be
   curtailed?
2. **What to build there** — how can co-located solar and battery storage at a hub
   reduce peak demand and interconnection needs, while maintaining grid reliability?

**The mechanism.** A 1 MW injection at node *n* changes flow on line *l* by the shift
factor ψ(l,n); a 1 MW withdrawal changes it by −ψ(l,n). A well-sited generator can
relieve a constraint; the mirror image is that a well-sited *load* relieves one too. So
the siting rule is: where the shift factor on the binding line has the sign that unloads
it, during the hours it binds, near real freight demand.

**The hub is three parts:** charging load (not flexible — trucks don't wait), on-site
solar (not flexible, reduces grid draw), and a battery (the flexible part, decouples grid
draw from truck demand).

**The trade-off worth showing:** shrinking the interconnection means minimizing grid
draw, but absorbing curtailment means maximizing grid draw during the midday belly. The
answer is a small but well-timed grid draw — low peak, high load factor, concentrated in
the belly.

## Approach (three stages)

1. **Screen** — narrow a corridor to 3–4 candidate nodes using curtailment exposure
   (CAISO OASIS), shift factor sign on binding lines, thermal headroom under N-1 (LODF),
   freight demand (FAF5 × Caltrans truck AADT), and siteability. Include one status-quo
   node picked on freight demand alone, as a baseline that can lose.
2. **Simulate** — PyPSA, chronological hourly dispatch. Place a 20–40 MW hub at each
   candidate, sweep solar MW × battery MW/MWh, and record required interconnection MW,
   peak grid draw, load factor, curtailment absorbed, solar self-consumption, and flows
   on target lines. Then re-run the Stage 1 headroom screen across every corridor node at
   the reduced connection size — how many more nodes pass measures how much the solar and
   battery widen the siting set.
3. **Check reliability** — N-1 / N-1-1 (no post-contingency overload) and ΔLOLE / ΔEUE
   (adequacy not degraded).

## Rules to follow

- **Reliability is a constraint, not a benefit.** We are *maintaining* reliability, not
  improving it. Reliability results are pass/fail gates, never headline numbers. The
  benefits are about interconnection, peak demand, and capital.
- **Say "export-constrained," never "LCA."** A Local Capacity Area is *import*-constrained
  — the opposite of what we study. Using the term would invert the thesis.
- **Keep two mechanisms separate.** Curtailment absorbed = battery charging *from the
  grid* during belly hours. Interconnection reduced = on-site solar + battery buffering.
  On-site solar does not absorb grid curtailment.
- **Do not cite ACF or ACT.** The California fleet mandates have largely unwound (CARB
  withdrew the ACF waiver request Jan 2025; Congress revoked the ACT waiver by CRA in
  2025). Use the South Coast AQMD warehouse Indirect Source Rule, port lease
  requirements, EPA Clean Ports funding, and operating-cost economics instead.
- **Out of scope, don't reintroduce:** truck charging flexibility, ELCC, a MILP siting
  optimization, production cost modeling / adjusted production cost, NQC unlock.

## What I already have

Paths below are relative to my course folder,
`Documents/School/Stanford/Fall 2026/CEE 276D/`.

| Thing | Where |
|---|---|
| Full project outline | `Project/OUTLINE.md` |
| DC power flow notebook (builds Y-bus, inverts reduced B-matrix, solves flows) | `Power Flow Lab/ENERGY276-DCPF-simple.ipynb` |
| 6-bus test network data | `Power Flow Lab/6BusCase_networkdata.xlsx` |
| Working COPT → LOLP → LOLE code | `PSETS/PSET 2 - Reliability/PSET2_Reliability.ipynb` |
| NREL ATB cost data | `PSETS/PSET 1 - Capacity Expansion/ATB2024_LCOE_2022-2040.csv` |
| My lecture notes (L1–L11) | `Study/*.md` |

Shift factors are not published anywhere — ISF and LODF matrices get built from branch
reactances and topology. The DCPF notebook already does the hard part (inverting the
reduced B-matrix).

Planned test systems: the 6-bus case for quick demonstrations, RTS-GMLC (73 buses, bus
coordinates, full-year hourly wind/solar/load) for the poster.

## What I need

**For the 5-minute presentation:**

1. **Curtailment trend** — monthly California curtailment, with April 2026 flagged
   (1,460 GWh in one month, more than all of 2014–2018 combined at 1,410 GWh; 2024 full
   year was 3.4 TWh, 93% solar). Tell me where to pull the series and help me plot it.
2. **The mechanism, drawn** — an export-constrained pocket with a hub inside versus
   outside, built on the 6-bus case. The payoff numbers are post-contingency loading on
   the binding line, base versus each placement, as % of emergency rating.
3. **The hub's daily shape** — one representative day showing charging load, on-site
   solar, battery charge/discharge, and grid draw stacked, so the belly-hour draw and the
   shaved peak are both visible.
4. **Interconnection versus charging power** — a bar chart across candidates showing how
   much smaller the grid connection is than the hub's nameplate charging power.

**For the poster (Dec 4):**

5. Screening results on real geography — candidate nodes scored across the five layers.
6. Sizing sweep — solar MW × battery MW/MWh against required interconnection MW.
7. Curtailment absorbed per candidate, against the status-quo baseline.

Start by telling me which of these I can actually build with the data I have versus what
I need to go fetch, and roughly how long each takes. Then let's build them one at a time,
starting with whichever is most load-bearing for the presentation.
