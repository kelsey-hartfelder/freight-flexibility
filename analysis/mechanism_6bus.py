"""
Mechanism figure for the pitch: an export-constrained pocket on the 6-bus case.

Builds the ISF and LODF matrices from branch reactances and topology (the step
past the reduced B-matrix inversion in Power Flow Lab/ENERGY276-DCPF-simple.ipynb),
finds the binding line under N-1, and reports post-contingency loading on that
line for a 30 MW freight charging hub placed at each candidate node.

Case modifications to the stock 6-bus data, all stated on the slide:
  - belly hour: loads at buses 4/5/6 cut to 60 MW each (60% of nominal)
  - 90 MW of solar added at bus 3; bus 3's conventional unit is off
  - bus 2 at Pmin (37.5 MW); bus 1 (slack) balances at 52.5 MW, above its 50 MW Pmin
  - emergency rating = 1.2 x rateA, the convention used in L6-PowerFlow Sec. 5

Run from anywhere:  python3 mechanism_6bus.py
"""

import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyBboxPatch
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
XLSX = ROOT / "Power Flow Lab" / "6BusCase_networkdata.xlsx"
FIGS = HERE.parent / "figures"

SLACK = 0          # bus 1, zero-indexed
HUB_MW = 30.0      # hub charging power placed at each candidate
EMERG = 1.2        # emergency rating as a multiple of rateA

import style
from style import SAND, INK, LINE, SURF, MUTED, FAINT

style.apply()

# roles mapped onto the four-colour palette
INK2 = MUTED           # secondary text
GRID = AXIS = LINE     # gridlines, baselines
GOOD = SERIOUS = SAND  # hub placements that pass
CRITICAL = INK         # the binding line, and the placement that fails
YELLOW = SAND          # the pocket


# ---------------------------------------------------------------- network ----

def load_network():
    nd = pd.read_excel(XLSX, sheet_name=None)
    bus, br = nd["BusData"], nd["BranchData"]
    return bus, br


def sensitivities(br, nb):
    """ISF matrix (nl x nb) and LODF matrix (nl x nl), slack-referenced."""
    nl = len(br)
    f = br["fbus"].astype(int).values - 1
    t = br["tbus"].astype(int).values - 1
    x = br["x"].values

    # branch-node incidence
    A = np.zeros((nl, nb))
    for i in range(nl):
        A[i, f[i]], A[i, t[i]] = 1.0, -1.0

    Bd = np.diag(1.0 / x)
    Bbus = A.T @ Bd @ A

    # invert the reduced B-matrix, pad the slack row/col back with zeros
    keep = [i for i in range(nb) if i != SLACK]
    Xf = np.zeros((nb, nb))
    Xf[np.ix_(keep, keep)] = np.linalg.inv(Bbus[np.ix_(keep, keep)])

    psi = Bd @ A @ Xf                                   # ISF

    # LODF by superposition: d(l,k) = phi(l,wk) / (1 - phi(k,wk))
    phi_self = np.array([psi[k, f[k]] - psi[k, t[k]] for k in range(nl)])
    lodf = np.zeros((nl, nl))
    for k in range(nl):
        lodf[:, k] = (psi[:, f[k]] - psi[:, t[k]]) / (1.0 - phi_self[k])
    np.fill_diagonal(lodf, -1.0)

    return psi, lodf, f, t


def belly_injections(nb):
    """Belly-hour dispatch. Returns net injection (MW) per bus."""
    p = np.zeros(nb)
    p[1] = 37.5          # bus 2 conventional at Pmin
    p[2] = 90.0          # bus 3 solar; bus 3's conventional unit is off
    for b in (3, 4, 5):  # buses 4, 5, 6
        p[b] = -60.0
    p[SLACK] = -p[1:].sum()
    return p


def worst_contingency(flows, lodf, rate_c):
    """Return (monitored, outaged, flow, loading) for the worst N-1 pair."""
    nl = len(flows)
    best = (0.0, None, None, None)
    for l in range(nl):
        for k in range(nl):
            if k == l:
                continue
            pc = flows[l] + lodf[l, k] * flows[k]
            loading = abs(pc) / rate_c[l]
            if loading > best[0]:
                best = (loading, l, k, pc)
    loading, l, k, pc = best
    return l, k, pc, loading


# ---------------------------------------------------------------- figure -----

POS = {0: (0.0, 1.0), 1: (1.5, 1.0), 2: (3.0, 1.0),
       3: (0.0, -1.0), 4: (1.5, -1.0), 5: (3.0, -1.0)}

CALLOUT_X = 3.92      # left edge of the annotation column
TEXT_X = 4.36         # where callout text starts


def draw_network(ax, br, f, t, binding, outage):
    ax.set_xlim(-0.85, 6.7)
    ax.set_ylim(-2.20, 2.30)
    ax.axis("off")

    # the pocket
    ax.add_patch(Ellipse(POS[2], 1.45, 1.35, facecolor=YELLOW, alpha=0.14,
                         edgecolor=YELLOW, lw=1.6, ls=(0, (5, 3)), zorder=0))
    ax.text(3.0, 2.05, "export-constrained pocket", ha="center", va="center",
            fontsize=11, color=INK, fontweight="bold")

    for i in range(len(br)):
        a, b = POS[f[i]], POS[t[i]]
        if i == binding:
            ax.plot([a[0], b[0]], [a[1], b[1]], color=CRITICAL, lw=5.0,
                    solid_capstyle="round", zorder=2)
        elif i == outage:
            ax.plot([a[0], b[0]], [a[1], b[1]], color=MUTED, lw=2.2,
                    ls=(0, (4, 3)), zorder=2)
            mx = a[0] + 0.30 * (b[0] - a[0])
            my = a[1] + 0.30 * (b[1] - a[1])
            ax.plot(mx, my, marker="x", ms=13, mew=3.2, color=CRITICAL, zorder=4)
        else:
            ax.plot([a[0], b[0]], [a[1], b[1]], color=FAINT, lw=1.8, zorder=1)

    # buses
    for n, (xx, yy) in POS.items():
        ax.add_patch(Ellipse((xx, yy), 0.42, 0.40, facecolor=SURF,
                             edgecolor=INK, lw=1.8, zorder=5))
        ax.text(xx, yy, str(n + 1), ha="center", va="center",
                fontsize=12, fontweight="bold", color=INK, zorder=6)

    def tag(n, text, dy, color=INK2, weight="normal", size=9.5):
        xx, yy = POS[n]
        ax.text(xx, yy + dy, text, ha="center", va="center",
                fontsize=size, color=color, fontweight=weight, zorder=6)

    tag(0, "slack\n52.5 MW", 0.58)
    tag(1, "37.5 MW", 0.46)
    tag(2, "90 MW solar", 0.46, color=INK, weight="bold")
    tag(3, "60 MW", -0.48)
    tag(4, "60 MW", -0.48)
    tag(5, "60 MW", -0.48)

    ax.text(2.05, 0.60, "N-1\noutage", ha="center", va="center",
            fontsize=9, color=INK2, style="italic", linespacing=1.3)

    # annotation column: hub inside, the binding line, hub downstream
    def leader(y_from, y_to):
        ax.plot([3.05, CALLOUT_X - 0.06], [y_from, y_to], color=FAINT,
                lw=1.2, ls=(0, (2, 2)), zorder=1)

    def swatch(y, color):
        ax.add_patch(FancyBboxPatch((CALLOUT_X, y - 0.14), 0.30, 0.28,
                                    boxstyle="round,pad=0.01,rounding_size=0.06",
                                    facecolor=color, edgecolor="none", zorder=7))

    leader(1.0, 1.0)
    swatch(1.0, GOOD)
    ax.text(TEXT_X, 1.16, "HUB inside the pocket", ha="left", va="center",
            fontsize=10.5, color=GOOD, fontweight="bold")
    ax.text(TEXT_X, 0.84, "71.8%", ha="left", va="center",
            fontsize=13, color=GOOD, fontweight="bold")

    ax.plot([3.03, CALLOUT_X - 0.06], [0.0, 0.0], color=CRITICAL, lw=1.4, zorder=1)
    ax.text(CALLOUT_X, 0.16, "line 3–6 binds here", ha="left", va="center",
            fontsize=10.5, color=CRITICAL, fontweight="bold")
    ax.text(CALLOUT_X, -0.16, "94.5%, no hub", ha="left", va="center",
            fontsize=13, color=CRITICAL, fontweight="bold")

    leader(-1.0, -1.0)
    swatch(-1.0, CRITICAL)
    ax.text(TEXT_X, -0.84, "HUB downstream", ha="left", va="center",
            fontsize=10.5, color=CRITICAL, fontweight="bold")
    ax.text(TEXT_X, -1.16, "104.9% — fails N-1", ha="left", va="center",
            fontsize=11, color=CRITICAL, fontweight="bold")

    ax.set_title("A 30 MW hub, two placements", fontsize=12.5, color=INK,
                 fontweight="bold", pad=12, loc="left", x=0.0)


def draw_bars(ax, rows, base_pct, rate_c_binding):
    labels = [r["label"] for r in rows]
    vals = [r["pct"] for r in rows]
    colors = [r["color"] for r in rows]
    y = np.arange(len(rows))[::-1]

    ax.barh(y, vals, height=0.60, color=colors, zorder=3)
    ax.axvline(100, color=CRITICAL, lw=1.6, ls=(0, (5, 3)), zorder=4)
    ax.text(101.5, y[0] + 0.70, "emergency rating", fontsize=9.5,
            color=CRITICAL, fontweight="bold", va="center")

    for yy, v, r in zip(y, vals, rows):
        ax.text(v + 1.8, yy, f"{v:.1f}%", va="center", ha="left",
                fontsize=12.5, fontweight="bold", color=INK, zorder=5)
        if r["note"]:
            ax.text(149, yy, r["note"], va="center", ha="right",
                    fontsize=10, color=r["color"], fontweight="bold", zorder=5)

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=10.5, color=INK)
    ax.set_xlim(0, 150)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xticklabels(["0", "25", "50", "75", "100%"], fontsize=9.5)
    ax.set_xlabel(f"post-contingency loading on line 3–6 "
                  f"(emergency rating {rate_c_binding:.0f} MW)",
                  fontsize=10, color=INK2, labelpad=8)
    ax.xaxis.grid(True, color=GRID, lw=0.9, zorder=0)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(AXIS)
    ax.spines["bottom"].set_bounds(0, 100)
    ax.tick_params(axis="y", length=0)
    ax.set_title("Siting decides the outcome", fontsize=12.5, color=INK,
                 fontweight="bold", pad=12, loc="left", x=0.0)


# ------------------------------------------------------------------ main -----

def main():
    bus, br = load_network()
    nb, nl = len(bus), len(br)
    rate_a = br["rateA"].values.astype(float)
    rate_c = EMERG * rate_a

    psi, lodf, f, t = sensitivities(br, nb)
    names = [f"{f[i] + 1}–{t[i] + 1}" for i in range(nl)]

    p = belly_injections(nb)
    flows = psi @ p
    L, K, pc_base, loading = worst_contingency(flows, lodf, rate_c)
    base_pct = loading * 100

    print(f"belly-hour injections (MW): {np.round(p, 1)}  sum={p.sum():.3f}")
    print(f"binding line {names[L]} (rateA {rate_a[L]:.0f}, emergency {rate_c[L]:.0f} MW)"
          f" under loss of {names[K]}")
    print(f"base post-contingency flow {pc_base:.2f} MW = {base_pct:.1f}% of emergency\n")

    # every candidate node, for the record
    spec = {
        2: ("Bus 3 — inside the pocket", GOOD, "relieves"),
        3: ("Bus 4 — status quo site", MUTED, "no help"),
        4: ("Bus 5 — adjacent", SERIOUS, "still passes"),
        5: ("Bus 6 — downstream", CRITICAL, "FAILS N-1"),
    }

    rows = [{"bus": "—", "label": "Base — no hub", "psi_eff": np.nan,
             "flow": pc_base, "pct": base_pct, "delta": 0.0,
             "color": MUTED, "note": ""}]
    records = []
    for n in range(1, nb):
        psi_eff = psi[L, n] + lodf[L, K] * psi[K, n]
        p2 = p.copy()
        p2[n] -= HUB_MW
        p2[SLACK] += HUB_MW
        pc = (psi @ p2)[L] + lodf[L, K] * (psi @ p2)[K]
        pct = abs(pc) / rate_c[L] * 100
        records.append({"bus": n + 1, "psi_eff_on_binding_line": round(psi_eff, 4),
                        "post_ctg_flow_MW": round(pc, 2),
                        "pct_of_emergency": round(pct, 1),
                        "delta_pts_vs_base": round(pct - base_pct, 1)})
        if n in spec:
            label, color, note = spec[n]
            rows.append({"bus": n + 1, "label": label, "psi_eff": psi_eff,
                         "flow": pc, "pct": pct, "delta": pct - base_pct,
                         "color": color, "note": note})

    res = pd.DataFrame(records)
    print(f"{HUB_MW:.0f} MW hub, post-contingency loading on {names[L]}:")
    print(res.to_string(index=False))

    FIGS.mkdir(exist_ok=True)
    res.to_csv(FIGS / "mechanism_6bus_results.csv", index=False)

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(13.33, 5.9),
        gridspec_kw={"width_ratios": [1.10, 1.0], "wspace": 0.26,
                     "left": 0.035, "right": 0.985, "top": 0.84, "bottom": 0.155})
    draw_network(ax1, br, f, t, L, K)
    draw_bars(ax2, rows, base_pct, rate_c[L])

    style.title(fig, 0.035, 0.950,
                "Hub Siting and Post-Contingency Loading — 6-Bus Case",
                size=16.5)
    fig.text(0.035, 0.040,
             "DC power flow. ISF and LODF built from branch reactances and topology; "
             "slack at bus 1. Emergency rating = 1.2 × rateA.\n"
             "Belly hour: loads 60 MW at buses 4/5/6, 90 MW solar at bus 3 with its "
             "conventional unit off, bus 2 at Pmin. Hub served from the grid.",
             fontsize=8.5, color=FAINT, va="bottom", linespacing=1.5)

    for f in style.save(fig, FIGS / "mechanism_6bus"):
        print(f"wrote {f}")


if __name__ == "__main__":
    main()
