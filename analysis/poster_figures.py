"""
Poster figures, drawn from the saved results. Nothing here re-solves a model.

    python analysis/poster_figures.py        ->  figures/poster/*.svg|png|pdf

Which nodes appear is decided in one place: every node that passes all three
site-selection gates (`site_selection.csv`, column "passes all"), economic or
outage-report pocket alike, plus the status-quo site as the baseline. Change the gates in `site_selection.ipynb`,
re-run it, re-run this, and the figures follow. The three Stage 2 nodes are
highlighted; the other passing nodes are drawn faint.

The full-record figures in `figures/` (every node, from the analysis
notebooks) are left alone.

Inputs (all in data/processed/ unless noted):
    site_selection.csv                  which nodes pass, and why the rest fail
    storage_all_nodes.csv               absorption with no battery, all 14 nodes
    storage_sweep[_congestion_pockets]  study 2 battery sweeps
    storage_tradeoff.csv                connection cap vs curtailment absorbed
    storage_value_knee[_congestion_pockets]  study 3 bill saving, floored at -$150
    data/raw/wecc240[4].m               for the relief figure (gitignored)
"""
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import style
from network import Network

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/processed"
FIGS = ROOT / "figures/poster"
CASE = ROOT / "data/raw/wecc240[4].m"

# ---- accessible colours (checked 2026-11-29) -------------------------------------
# style.MUTED (INK at 60%) is 3.5:1 on the surface, below WCAG AA's 4.5:1 for small
# text, and too close to SAND for the three highlighted series to stay apart under
# colour-vision deficiency. These replace it on the poster only:
TEXT_MUTED = "#585c5e"   # INK at 80%: 6.8:1 on the white poster background; secondary text, ticks
CONTEXT = "#c5c4c4"      # INK at 25%: recessive lines for the non-highlighted nodes
BLUE = "#3b5f8a"         # third highlight; OKLab ΔE >= 16 from INK, SAND and CONTEXT under
                         # normal, protan, deutan and tritan vision; 6.6:1 on white
# Every highlighted line is also direct-labelled, so identity never rests on colour alone.
PAPER = "#ffffff"        # poster background: white, for printing

# ---- the node set -------------------------------------------------------------
Q2 = {                                   # Stage 2 nodes, OUTLINE §4 (revised 2026-11-29)
    "AVENAL_6_GN001": "Avenal",
    "PANOCHE_2_N055": "Westlands",
    "S621AC_7_N001": "Adobe Solar",
}
Q2_COLOUR = {"AVENAL_6_GN001": style.INK, "PANOCHE_2_N055": style.SAND, "S621AC_7_N001": BLUE}
BASELINE = "METCALF_1_N018"
SHORT = {
    "AVENAL_6_GN001": "Avenal", "Q526C2_7_N006": "Huron", "PANOCHE_2_N055": "Westlands",
    "LTBERA03_7_N001": "Little Bear", "NEWHALL_1_N002": "Newhall", "SUNHRVST_7_N001": "Sun Harvest",
    "DAIRYLND_1_N001": "Dairyland", "S621AC_7_N001": "Adobe Solar", "SNBRNRD_6_N001": "San Bernard",
    "TEJON_6_N001": "Tejon", "MIDWAY_1_N002": "Westside Kern", "VASCO_6_N001": "Altamont",
    "LOSBANOS_5_B1": "Los Banos", "METCALF_1_N018": "Metcalf (status quo)",
}

sel = pd.read_csv(OUT / "site_selection.csv").set_index("node")
PASSING = list(sel.index[sel["passes all"]])
SHOW = PASSING + [BASELINE]


def tidy(ax, keep_left=False):
    for s in ("top", "right") + (() if keep_left else ("left",)):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(style.LINE)


def subtitle(fig, y, text):
    fig.text(0.02, y, text, fontsize=9.5, color=TEXT_MUTED, va="top", linespacing=1.4)


def line_style(n):
    if n in Q2:
        return dict(color=Q2_COLOUR[n], lw=2.6, zorder=3)
    if n == BASELINE:
        return dict(color=style.INK, lw=1.4, ls=(0, (4, 3)), zorder=2)
    return dict(color=CONTEXT, lw=1.2, zorder=1)


OUTAGE = set(sel.index[sel.set == "congestion"])     # pockets from the CAISO outage report


def end_label(ax, x, y, n):
    if n in OUTAGE:
        ax.text(x, y, "  " + SHORT[n] + " (outage pocket)", va="center", fontsize=9, color=TEXT_MUTED)
    if n in Q2 or n == BASELINE:
        ax.text(x, y, "  " + SHORT[n], va="center", fontsize=9.5,
                color=style.INK, fontweight="bold" if n in Q2 else "normal")


# ---- 1. relief on the study pockets --------------------------------------------
def fig_relief():
    net = Network(CASE)
    buses = {"GATES": "GATES 230", "PANOCHE": "PANOCHE 230", "MIDWAY": "MIDWAY 230", "METCALF": "METCALF 230"}
    who = {"GATES": "Avenal", "PANOCHE": "Westlands", "MIDWAY": "Adobe Solar, Kern-south", "METCALF": "status-quo site"}
    num = {k: net.bus_of(v) for k, v in buses.items()}

    def relief(corridor, hub):
        ex = net.export_lines(net.pocket_of(num[corridor]))
        rc = np.array([net.rate[k] for k, _ in ex])
        r = np.array([s * net.psi_d[k, net.idx[num[hub]]] for k, s in ex])
        return float((r * rc).sum() / rc.sum()), len(ex)

    fig, axes = plt.subplots(2, 2, figsize=(11, 7.2))
    for ax, corridor in zip(axes.flat, buses):
        vals = {hub: relief(corridor, hub)[0] for hub in buses}
        n_lines = relief(corridor, corridor)[1]
        order = [corridor] + sorted((h for h in buses if h != corridor), key=lambda h: -vals[h])
        y = np.arange(len(order))[::-1]
        for yi, hub in zip(y, order):
            inside = hub == corridor
            ax.barh(yi, vals[hub], 0.62, color=style.SAND if inside else style.LINE,
                    edgecolor=style.INK, lw=0.6)
            txt = "0.000" if abs(vals[hub]) < 5e-4 else f"{vals[hub]:+.3f}"
            ax.text(vals[hub] + (0.004 if vals[hub] >= 0 else -0.004), yi, txt,
                    va="center", ha="left" if vals[hub] >= 0 else "right", fontsize=9, color=style.INK)
        ax.set_yticks(y, [buses[h] for h in order], fontsize=9.5)
        ax.axvline(0, color=style.INK, lw=1)
        lo = min(min(vals.values()), 0) - 0.04
        ax.set_xlim(lo, max(vals.values()) + 0.06)
        ax.xaxis.set_major_locator(plt.MultipleLocator(0.05))
        ax.set_title(f"{corridor}  ({who[corridor]})  ·  {n_lines} export lines", loc="left",
                     fontsize=10.5, color=style.INK)
        ax.set_xlabel("relief per MW of hub load  (+ unloads the corridor)", fontsize=9)
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="x", lw=0.6)
        tidy(ax)
    style.title(fig, 0.02, 0.955, "Put the load inside the pocket it is meant to help")
    subtitle(fig, 0.935, "Each panel holds one pocket's export corridor fixed and moves the 9.9 MW hub. "
                         "Sand = the hub inside that pocket.\nWECC240 DC shift factors, distributed slack. "
                         "Relief rises as the line count falls, so read down a panel, not across.")
    fig.subplots_adjust(top=0.83, bottom=0.08, left=0.12, right=0.98, hspace=0.55, wspace=0.42)
    return fig, "relief_study_pockets"


# ---- 2. curtailment absorbed vs battery size -------------------------------------
def fig_storage():
    s2 = pd.read_csv(OUT / "storage_sweep.csv")
    cp = pd.read_csv(OUT / "storage_sweep_congestion_pockets.csv")
    cp = cp[cp.study == 2]
    sw = pd.concat([s2, cp], ignore_index=True)
    sw = sw[(sw["pass"] == "energy") & sw.node.isin(SHOW)]
    knee = pd.concat([pd.read_csv(OUT / "storage_knee.csv"),
                      pd.read_csv(OUT / "storage_knee_congestion_pockets.csv")]).set_index("node")

    fig, ax = plt.subplots(figsize=(9.5, 6))
    order = [n for n in SHOW if n not in Q2] + list(Q2)          # highlighted lines on top
    for n in order:
        d = sw[sw.node == n].sort_values("E_MWh")
        if d.empty:
            continue
        ax.plot(d.E_MWh, d.absorbed_MWh_day, **line_style(n))
        k = knee.loc[n]
        if n in Q2:
            ax.plot(k.E_MWh, k.absorbed_MWh_day, "o", color=Q2_COLOUR[n], ms=7, zorder=4)
        end_label(ax, d.E_MWh.iloc[-1], d.absorbed_MWh_day.iloc[-1], n)
    ax.set_xlabel("battery energy, MWh  (at 6 MW)", fontsize=10)
    ax.set_ylabel("curtailment absorbed, MWh/day", fontsize=10)
    ax.set_ylim(0, None)
    ax.grid(axis="y", lw=0.6)
    tidy(ax, keep_left=True)
    style.title(fig, 0.02, 0.94, "One battery size fits every site; the site sets the payoff")
    subtitle(fig, 0.905, "Dots: the knee, 6 MW / 18 MWh (3 h). Faint: other nodes that pass all three "
                         "gates. Dashed: status quo.\nAll of 2025, hourly LP with perfect "
                         "foresight, so an upper bound.")
    fig.subplots_adjust(top=0.79, bottom=0.11, left=0.09, right=0.84)
    return fig, "storage_absorbed"


# ---- 3. connection size vs curtailment absorbed ---------------------------------
def fig_tradeoff():
    tr = pd.read_csv(OUT / "storage_tradeoff.csv")
    tr = tr[tr.node.isin(SHOW) & tr.feasible]
    base = pd.read_csv(OUT / "storage_all_nodes.csv").set_index("node")["absorbed, no batt"]

    fig, ax = plt.subplots(figsize=(9.5, 6))
    for n in [n for n in SHOW if n not in Q2] + list(Q2):
        d = tr[tr.node == n].sort_values("connection_MW")
        if d.empty:
            continue
        ax.plot(d.connection_MW, d.absorbed_MWh_day, marker="o", ms=3.5, **line_style(n))
        if n in Q2:
            ax.axhline(base[n], color=Q2_COLOUR[n], lw=0.8, ls=":", zorder=1)
            end_label(ax, d.connection_MW.iloc[0], d.absorbed_MWh_day.iloc[0], n)
    ax.set_xlim(10.05, 5.3)
    ax.set_xlabel("grid connection, MW  (the trucks peak at 9.9)", fontsize=10)
    ax.set_ylabel("curtailment absorbed, MWh/day", fontsize=10)
    ax.grid(axis="y", lw=0.6)
    tidy(ax, keep_left=True)
    style.title(fig, 0.02, 0.94, "The first megawatt off the connection is nearly free")
    subtitle(fig, 0.905, "Knee-size battery (6 MW / 18 MWh), connection capped from 9.9 down to 6 MW. "
                         "Dotted: the same node with no battery.\n9 MW keeps 87–91% of the battery's "
                         "curtailment gain; at 6 MW it is all spent on the 17:00 peak.")
    fig.subplots_adjust(top=0.79, bottom=0.11, left=0.09, right=0.84)
    return fig, "connection_tradeoff"


# ---- 4. what the battery is worth -------------------------------------------------
def battery_value_618():
    """Study 3 bill saving with the 6 MW / 18 MWh battery at every node, prices floored at -$150."""
    a = pd.read_csv(OUT / "storage_value_sweep.csv")
    b = pd.read_csv(OUT / "storage_sweep_congestion_pockets.csv")
    b = b[b.study == 3]
    v = pd.concat([a, b], ignore_index=True)
    v = v[(v.P_MW == 6) & (v.E_MWh == 18) & (v["pass"] == "energy") & (v.case == "floor -150")]
    return v.drop_duplicates("node").set_index("node")


def fig_value():
    v = battery_value_618()
    v = v[v.index.isin(SHOW)].sort_values("saving_k$")

    fig, ax = plt.subplots(figsize=(9.5, 0.5 * len(v) + 2.4))
    y = np.arange(len(v))
    cong = v["saving_congestion_k$"].clip(lower=0)
    rest = v["saving_k$"] - cong
    ax.barh(y, cong, 0.62, color=style.SAND, edgecolor=style.INK, lw=0.5, label="congestion")
    ax.barh(y, rest, 0.62, left=cong, color=style.LINE, edgecolor=style.INK, lw=0.5, label="energy and losses")
    for yi, (n, r) in zip(y, v.iterrows()):
        ax.text(r["saving_k$"] + 8, yi, f"\\${r['saving_k$']:.0f}k", va="center", fontsize=9)
    labels = [SHORT[n] + ("  (outage pocket)" if n in OUTAGE else "") for n in v.index]
    ax.set_yticks(y, labels, fontsize=10)
    for t, n in zip(ax.get_yticklabels(), v.index):
        if n in Q2:
            t.set_fontweight("bold"); t.set_color(style.INK)
    ax.set_xlabel("bill saving from a 6 MW / 18 MWh battery, \\$k/yr  (nodal LMP, floored at −\\$150)", fontsize=10)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", lw=0.6)
    ax.legend(frameon=False, fontsize=9, loc="lower right")
    tidy(ax)
    style.title(fig, 0.02, 0.95, "Most of what the battery earns is congestion relief")
    subtitle(fig, 0.915, "Bill-minimising dispatch, all of 2025, perfect foresight. Wholesale value at "
                         "nodal prices, not a utility tariff,\nand before the battery's cost — with "
                         "costs, only Avenal and Adobe Solar build one, and only with the 30% ITC.")
    fig.subplots_adjust(top=0.8, bottom=0.1, left=0.27, right=0.95)
    return fig, "battery_value"


# ---- 5. the screen: fourteen nodes in, which pass ---------------------------------
def fig_screen():
    a = pd.read_csv(OUT / "storage_all_nodes.csv").set_index("node")["absorbed, no batt"]
    t = sel.assign(absorbed=a).sort_values("absorbed")

    def reason(n, r):
        if n == BASELINE:
            return "status-quo baseline"
        if r["passes all"]:
            return "passes" + (" — Stage 2 site" if n in Q2 else "")
        out = []
        if not r["gate mapping"]:
            out.append(f"mapping {r.bus_mapping}")
        if not r["gate freight"]:
            out.append(f"{r['FAF5 trucks/day']:,.0f} trucks/day on {r['FAF5 road']}")
        if not r["gate network"]:
            out.append("no relief")
        return "fails: " + "; ".join(out)

    fig, ax = plt.subplots(figsize=(10.5, 0.46 * len(t) + 2.3))
    y = np.arange(len(t))
    for yi, (n, r) in zip(y, t.iterrows()):
        ok = bool(r["passes all"])
        colour = style.SAND if ok else (style.SURF if n == BASELINE else style.LINE)
        ax.barh(yi, r.absorbed, 0.64, color=colour, edgecolor=style.INK,
                lw=1.4 if n in Q2 else 0.5, hatch="///" if n == BASELINE else None)
        ax.text(r.absorbed + 0.6, yi, reason(n, r), va="center", fontsize=8.8,
                color=style.INK if ok or n == BASELINE else TEXT_MUTED,
                fontweight="bold" if n in Q2 else "normal")
    ax.set_yticks(y, [SHORT[n] for n in t.index], fontsize=10)
    for tl, n in zip(ax.get_yticklabels(), t.index):
        if n in Q2:
            tl.set_fontweight("bold"); tl.set_color(style.INK)
    ax.set_xlim(0, t.absorbed.max() * 1.75)
    ax.set_xlabel("curtailment the trucks absorb on their own, MWh/day  (no battery, 2025)", fontsize=10)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", lw=0.6)
    tidy(ax)
    style.title(fig, 0.02, 0.955, "Fourteen nodes in; the best grid sites are not where the trucks are")
    subtitle(fig, 0.92, "Sand: passes all three gates — the hub relieves its pocket's export lines, the "
                        "bus mapping is supported by CAISO prices,\nand enough trucks pass that a 9.9 MW "
                        "hub needs at most 10% of them (FHWA FAF5). Grey: fails a gate.")
    fig.subplots_adjust(top=0.82, bottom=0.08, left=0.17, right=0.98)
    return fig, "site_screen"


# ---- 7. what is worth building: the co-optimisation cost cases ---------------------
def fig_costcases():
    """Economic battery size and net benefit under three cost cases (stage3_cooptimisation.ipynb)."""
    cases = [("atb2025", "2025 costs"), ("atb2025_itc", "2025 costs\n+ 30% tax credit"),
             ("atb2035_itc", "2035 costs\n+ 30% tax credit")]
    d = pd.read_csv(OUT / "cooptimisation_all_cases.csv")
    d = d[d.node.isin(SHOW) & d.case.isin([c for c, _ in cases])].copy()
    for col in ("battery_MW", "battery_MWh", "net_benefit_k$", "solar_MW"):
        d[col] = d[col].clip(lower=0).round(2)
    x = np.arange(len(cases))
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.6))
    builders = [n for n in SHOW if d[d.node == n].battery_MWh.max() > 2]     # sites that build a real battery
    # label offsets (points) for the middle case, so the two labels clear each other and the lines
    mid = {"battery_MWh": {"AVENAL_6_GN001": ((-10, 4), "right"), "S621AC_7_N001": ((10, -14), "left")},
           "net_benefit_k$": {"S621AC_7_N001": ((-10, 4), "right"), "AVENAL_6_GN001": ((10, -14), "left")}}
    for ax, col, ylab in [(axes[0], "battery_MWh", "economic battery size, MWh"),
                          (axes[1], "net_benefit_k$", "net benefit, \\$k/yr  (after equipment cost)")]:
        for n in SHOW:
            v = d[d.node == n].set_index("case").reindex([c for c, _ in cases])[col].fillna(0).to_numpy()
            if n in builders:
                c = Q2_COLOUR.get(n, style.INK)
                ax.plot(x, v, marker="o", ms=7, lw=2.6, color=c, zorder=3)
                ax.text(x[-1] + 0.08, v[-1], SHORT[n], va="center", fontsize=10, fontweight="bold", color=style.INK)
                for xi, (cs, _) in zip(x, cases):
                    r = d[(d.node == n) & (d.case == cs)].iloc[0]
                    if r[col] > 0.05:
                        lab = (f"{r.battery_MW + 1e-9:.1f} MW / {r.battery_MWh + 1e-9:.1f} MWh"
                               if col == "battery_MWh" else f"\\${r[col]:.0f}k")
                        off, ha = mid[col].get(n, ((0, 9), "center")) if xi == 1 else ((0, 9), "center")
                        ax.annotate(lab, (xi, r[col]), textcoords="offset points", xytext=off,
                                    ha=ha, fontsize=8.5, color=style.INK)
            else:
                ax.plot(x, v, marker="o", ms=3.5, lw=1.0, color=CONTEXT, zorder=1)
        ax.text(x[-1] + 0.08, 0, "every other site:\nnone or almost none", va="center", fontsize=9, color=TEXT_MUTED)
        ax.set_xticks(x, [lab for _, lab in cases], fontsize=9.5)
        ax.set_xlim(-0.3, len(cases) - 0.2)
        ax.set_ylabel(ylab, fontsize=10)
        ax.set_ylim(-0.04 * d[col].max(), d[col].max() * 1.22)
        ax.grid(axis="y", lw=0.6)
        tidy(ax, keep_left=True)
    style.title(fig, 0.02, 0.94, "The siting result holds today; the battery arrives as costs fall")
    subtitle(fig, 0.905, "Least-cost solar + battery + grid connection for each 9.9 MW hub (NREL ATB, 7% real, "
                         "all of 2025, perfect foresight). No solar is built in any curtailment pocket in any\n"
                         "case (the only solar is 0.8 MW at Metcalf with 2035 costs), and no site shrinks its "
                         "connection voluntarily. San Bernard adds 0.4 MW / 1.1 MWh in 2035.")
    fig.subplots_adjust(top=0.79, bottom=0.13, left=0.07, right=0.88, wspace=0.42)
    return fig, "battery_cost_cases"


# ---- 6. the headline table: every passing site and the status quo, every test -------
GROUPS = [("Stage 2 sites", list(Q2)),
          ("Other sites that pass", ["Q526C2_7_N006", "SNBRNRD_6_N001", "TEJON_6_N001"]),
          ("Outage-report pockets that pass", ["LOSBANOS_5_B1", "MIDWAY_1_N002"]),
          ("Status quo", [BASELINE])]


def headline_table():
    """One row per site; written to data/processed/poster_headline_table.csv."""
    prof = pd.read_csv(OUT / "profile_sensitivity.csv")
    food = prof[prof.profile == "food"].set_index("node")
    n1 = pd.read_csv(OUT / "n1_security.csv").set_index("node")
    val = battery_value_618()
    rows = []
    for group, nodes in GROUPS:
        for n in nodes:
            rows.append({
                "group": group, "node": n, "site": SHORT[n].replace(" (status quo)", ""),
                "pocket (WECC240 bus)": sel.at[n, "wecc_bus"],
                "relief per MW": sel.at[n, "relief/MW"],
                "share of passing trucks needed": sel.at[n, "capture needed"],
                "absorbed, trucks only (MWh/day)": food.at[n, "absorbed, no battery"],
                "absorbed, + 6/18 battery (MWh/day)": food.at[n, "absorbed, 6/18 battery"],
                "battery value before cost ($k/yr)": val.at[n, "saving_k$"],
                "trucks' relief value on CAISO-binding lines ($k/yr)": sel.at[n, "value on CAISO-binding lines $k/yr"],
                "N-1 new overloads": int(n1.at[n, "caused, with load 9.9 MW"]),
            })
    t = pd.DataFrame(rows)
    t.round(3).to_csv(OUT / "poster_headline_table.csv", index=False)
    return t


def fig_headline_table():
    t = headline_table()
    cols = [("Site", "site", "{}"), ("Pocket", "pocket (WECC240 bus)", "{}"),
            ("Relief\nper MW", "relief per MW", "{:+.3f}"),
            ("Trucks\nneeded\u00b9", "share of passing trucks needed", "{:.0%}"),
            ("trucks\nonly", "absorbed, trucks only (MWh/day)", "{:.1f}"),
            ("+ 6 MW / 18 MWh\nbattery", "absorbed, + 6/18 battery (MWh/day)", "{:.1f}"),
            ("Battery value\nbefore cost\u00b2\n\\$k/yr", "battery value before cost ($k/yr)", "{:,.0f}"),
            ("Relief value on\nCAISO-binding\nlines\u00b3, \\$k/yr", "trucks' relief value on CAISO-binding lines ($k/yr)", "{:+,.0f}"),
            ("N-1 new\noverloads", "N-1 new overloads", "{:d}")]
    x = [0.0, 0.13, 0.27, 0.36, 0.46, 0.57, 0.69, 0.81, 0.92]       # column left edges (axes fraction)
    n_rows = len(t) + len(GROUPS)
    fig, ax = plt.subplots(figsize=(13.5, 0.36 * n_rows + 3.4))
    ax.set_axis_off(); ax.set_xlim(0, 1); ax.set_ylim(n_rows + 1.4, -0.9)
    # spanning header over the two curtailment columns
    ax.text((x[4] + x[5] + 0.14) / 2, -0.25, "Curtailment absorbed, MWh/day", ha="center", va="bottom",
            fontsize=9.5, color=style.INK, fontweight="bold")
    ax.plot([x[4] + 0.01, x[5] + 0.07], [-0.15, -0.15], color=style.INK, lw=0.6)
    for xi, (head, _, _) in zip(x, cols):
        ax.text(xi + (0 if xi < 0.3 else 0.07), 1.1, head, ha="left" if xi < 0.3 else "right",
                va="bottom", fontsize=9.5, color=style.INK, fontweight="bold", linespacing=1.25)
    ax.plot([0, 1], [1.25, 1.25], color=style.INK, lw=1.0)
    y = 1.25
    for group, nodes in GROUPS:
        y += 0.95
        ax.text(0, y, group, fontsize=9, color=TEXT_MUTED, fontstyle="italic", va="center")
        for n in nodes:
            y += 0.85
            r = t[t.node == n].iloc[0]
            bold = "bold" if n in Q2 else "normal"
            for xi, (_, key, fmt) in zip(x, cols):
                txt = fmt.format(r[key]).replace("-", "\u2212")
                ax.text(xi + (0 if xi < 0.3 else 0.07), y, txt, ha="left" if xi < 0.3 else "right",
                        va="center", fontsize=10, color=style.INK, fontweight=bold)
        ax.plot([0, 1], [y + 0.45, y + 0.45], color=style.LINE, lw=0.8)
    style.title(fig, 0.02, 0.955, "Inside a curtailment pocket, the same hub absorbs 4\u20135\u00d7 more")
    subtitle(fig, 0.915, "One 9.9 MW food-delivery hub (250 trucks/day) at every site that passes the three "
                         "site-selection gates, and at today's freight-led site.\nAll of 2025; hourly dispatch "
                         "with perfect foresight, so curtailment and value are upper bounds.")
    notes = "\n".join([
        "\u00b9 Share of the combination-unit trucks on the busiest road within 10 miles (FHWA FAF5) that a "
        "250-truck/day hub must capture.",
        "\u00b2 The hub's bill saving at nodal prices (floored at \u2212\\$150/MWh), before paying for the battery. "
        "With 2025 costs and the 30% tax credit, only Avenal (0.8 MW / 3.8 MWh) and Adobe Solar (1.3 MW / 2.3 MWh) "
        "build one; without the credit, none does.",
        "\u00b3 The trucks' effect alone, no battery, on the three 230/500 kV lines CAISO confirmed bind in 2025, at "
        "CAISO's shadow prices; negative = adds to congestion. Local 70\u2013115 kV constraints are not in WECC240.",
        "Adequacy: +0.0004 days/yr on a 0.1 days/yr loss-of-load standard (zonal, the same at every site)."])
    fig.text(0.02, 0.03, notes, fontsize=8, color=TEXT_MUTED, va="bottom", linespacing=1.5)
    fig.subplots_adjust(top=0.85, bottom=0.15, left=0.03, right=0.97)
    return fig, "headline_table"


if __name__ == "__main__":
    style.apply()
    # White paper for print (saves ink). style.save() fills with style.SURF, so point it at white too.
    style.SURF = PAPER
    mpl.rcParams.update({"xtick.color": TEXT_MUTED, "ytick.color": TEXT_MUTED,
                         "xtick.labelcolor": TEXT_MUTED, "ytick.labelcolor": TEXT_MUTED,
                         "figure.facecolor": PAPER, "savefig.facecolor": PAPER, "axes.facecolor": PAPER})
    for make in (fig_screen, fig_relief, fig_storage, fig_tradeoff, fig_value, fig_headline_table, fig_costcases):
        fig, name = make()
        for p in style.save(fig, FIGS / name):
            print("wrote", p.relative_to(ROOT))
        plt.close(fig)
