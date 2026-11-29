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
TEXT_MUTED = "#585c5e"   # INK at 80%: 6.2:1 on SURF; secondary text and tick labels
CONTEXT = "#c5c4c4"      # INK at 25%: recessive lines for the non-highlighted nodes
BLUE = "#3b5f8a"         # third highlight; OKLab ΔE >= 16 from INK, SAND and CONTEXT under
                         # normal, protan, deutan and tritan vision; 6.0:1 on SURF
# Every highlighted line is also direct-labelled, so identity never rests on colour alone.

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
def fig_value():
    v = pd.concat([pd.read_csv(OUT / "storage_value_knee.csv"),
                   pd.read_csv(OUT / "storage_value_knee_congestion_pockets.csv")], ignore_index=True)
    v = v[(v.case == "floor -150") & v.node.isin(SHOW)].set_index("node")
    v = v.sort_values("saving_k$")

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
    ax.set_xlabel("bill saving from the knee-size battery, \\$k/yr  (nodal LMP, floored at −\\$150)", fontsize=10)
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


if __name__ == "__main__":
    style.apply()
    mpl.rcParams.update({"xtick.color": TEXT_MUTED, "ytick.color": TEXT_MUTED,
                         "xtick.labelcolor": TEXT_MUTED, "ytick.labelcolor": TEXT_MUTED})
    for make in (fig_screen, fig_relief, fig_storage, fig_tradeoff, fig_value):
        fig, name = make()
        for p in style.save(fig, FIGS / name):
            print("wrote", p.relative_to(ROOT))
        plt.close(fig)
