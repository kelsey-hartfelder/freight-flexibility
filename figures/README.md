# Figures

Two kinds live here. **Use `poster/` for the poster.** Everything else is the full
analysis record: every node, drawn by the notebook that produced it, and re-written
whenever that notebook runs, so nothing in it should be moved or renamed by hand.

Each figure is saved three ways: `.svg` (drop into PowerPoint, stays sharp), `.png`
(400 dpi fallback) and `.pdf`.

## `poster/` — the poster set

The four figures on the poster, made by `analysis/poster_figures.py` from the saved results (it
re-solves nothing). Each is 13 × 7 in on a white background for printing, with no title: the
poster layout carries the titles. They show every node that passes all three site-selection gates
(`site_selection.csv`) plus the status-quo site, with Avenal, Westlands and Adobe Solar highlighted.
Change the gates, re-run `site_selection.ipynb`, re-run the script.

| File | Role | Shows |
|---|---|---|
| `relief_study_pockets` | Why it works | Shift-factor relief on the Gates, Panoche, Midway and Metcalf corridors: the hub helps only inside its own pocket |
| `site_screen` | Where | All 14 nodes: which pass the three gates and why the rest fail |
| `headline_table` | What happens | Every passing site and Metcalf on every test. Data: `data/processed/poster_headline_table.csv` |
| `battery_cost_cases` | What to build | The co-optimisation's economic battery size and net benefit under 2025 costs, 2025 + 30% tax credit, and 2035 + credit |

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
