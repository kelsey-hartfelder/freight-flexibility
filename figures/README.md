# Figures

Two kinds live here. **Use `poster/` for the poster.** Everything else is the full
analysis record: every node, drawn by the notebook that produced it, and re-written
whenever that notebook runs, so nothing in it should be moved or renamed by hand.

Each figure is saved three ways: `.svg` (drop into PowerPoint, stays sharp), `.png`
(400 dpi fallback) and `.pdf`.

## `poster/` — the poster set

**On the poster (4):** `relief_study_pockets` (why), `site_screen` (where), `headline_table` (what happens), `battery_cost_cases` (what to build). The rest are for the report or a handout.

Made by `analysis/poster_figures.py` from the saved results; it re-solves nothing.
Shows only nodes that pass all three site-selection gates (`site_selection.csv`), economic or outage-report,
plus the status-quo site. The three Stage 2 sites — Avenal, Westlands, Adobe Solar —
are highlighted. Change the gates, re-run `site_selection.ipynb`, re-run the script. White background for printing; the full-record figures keep the warm `style.SURF` surface.

| File | Shows |
|---|---|
| `site_screen` | All 14 nodes: which pass the three gates and why the rest fail |
| `relief_study_pockets` | Shift-factor relief on the Gates, Panoche, Midway and Metcalf corridors: the hub helps only inside its own pocket |
| `storage_absorbed` | Curtailment absorbed vs battery size; the 6 MW / 18 MWh knee |
| `connection_tradeoff` | Curtailment absorbed as the grid connection is capped from 9.9 to 6 MW |
| `battery_value` | Bill saving from a 6 MW / 18 MWh battery, split into congestion and energy |
| `headline_table` | Every passing site and Metcalf on every test: relief, trucks needed, curtailment absorbed, battery value before cost, relief value on CAISO-binding lines, N-1. Data: `data/processed/poster_headline_table.csv` |
| `battery_cost_cases` | The co-optimisation's economic battery size and net benefit under 2025 costs, 2025 + 30% tax credit, and 2035 + credit: only Avenal and Adobe Solar build one, growing as costs fall; no solar in any pocket |

## Full record

| File | Made by | Shows |
|---|---|---|
| `mechanism_6bus` | `analysis/mechanism_6bus.py` | The 6-bus case: siting decides the sign |
| `curtailment_trend` | `analysis/curtailment_trend.py` | CAISO curtailment by year |
| `siting_relief` | `network_screen.ipynb` | Relief on the outage-report pockets (Tesla, Midway, Los Banos) and Metcalf. Superseded on the poster by `poster/relief_study_pockets` |
| `hosting_capacity` | `network_screen.ipynb` | Hub size each pocket can host vs starting line loading |
| `econ_nodes_relief`, `econ_nodes_absorption` | `screening/econ_nodes_screen_complete.ipynb` | The ten economic-curtailment nodes: relief and curtailment absorbed |
| `storage_knee`, `storage_tradeoff` | `stage2_storage_sizing.ipynb` | Battery sizing and connection trade-off, all ten econ nodes |
| `storage_value` | `stage2_storage_value.ipynb` | Battery value, all ten econ nodes |
| `storage_all_nodes` | `stage2_congestion_pockets.ipynb` | All 14 nodes side by side |
