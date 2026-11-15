# Data sources

Raw downloads live in `data/raw/` and are gitignored. Cleaned outputs go in
`data/processed/` and are committed.

| File | Source | Notes |
|---|---|---|
| `raw/wecc240[4].m` | Professor (PSERC project M21, converted from PSS/E by MATPOWER 5.1) | **The network we use.** Reduced 243-bus WECC; area 2 is California. Preliminary draft, research only — cite it that way. See OUTLINE.md §6. |
| `caiso_curtailment_monthly.csv` | CAISO monthly Production and Curtailments | System-wide wind+solar totals, 2014–2026. Motivation chart only — not nodal. |
| CAISO transmission-induced outage report | CAISO | 772k rows. GWh figures are capacity-unavailable x hours, an **upper bound**, not delivered energy. |
| Caltrans truck AADT | Caltrans traffic census | Count years vary by station, mostly 2012–2022. |
| CEC transmission line / substation layer | California Energy Commission | Copy used dates to ~2019; newer lines missing. |
| CAISO Transmission Plan, Appendix A | CAISO | RAS schemes and near-term rating upgrades. In-service dates come from the Jan-2025 Transmission Development Forum and may have slipped. |
| `elec_s75_c33_ec_lv1.0_REM-3h_E_v2.nc` | PyPSA-USA | 33-bus WECC, 2024 weather, 3-hourly. Transport model — rejected, see OUTLINE.md §6. |
| `raw/hdev-depot-charging-2021/` | [NREL GitHub](https://github.com/NREL/hdev-depot-charging-2021), BSD-3, archived | **Charging profile generator** for Borlaug et al. (2021), *Nature Energy* 6, 673–682. Ships the code and real fleet schedules; `data/outputs/` is empty, so profiles are generated not downloaded. Cloned 2026-11-15. |

## Still needed

Nodal **economic** curtailment and LMP congestion components from CAISO OASIS. The
outage report measures capacity forced offline, not energy the market backed down.
The pocket ranking rests on the outage figures and needs validating against the
economic data before the anchor pocket is locked.
