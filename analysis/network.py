"""WECC240 network helpers: reader, DC sensitivities, pockets and export lines.

The functions are the ones in `screening/econ_nodes_screen_complete.ipynb` (Steps 2 and 4),
moved here so the congestion metric and the Stage 3 N-1 check use exactly the same machinery.

    psi_d[k, i]   flow change on branch k per MW injected at bus i, distributed slack
                  (generation-weighted by Pmax), so a hub's load is served system-wide
    lodf[k, j]    flow change on branch k per MW that was flowing on branch j, when j trips
"""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd

BUS_COLS = ["bus_i", "type", "Pd", "Qd", "Gs", "Bs", "area", "Vm", "Va",
            "baseKV", "zone", "Vmax", "Vmin"]
BRANCH_COLS = ["fbus", "tbus", "r", "x", "b", "rateA", "rateB", "rateC",
               "ratio", "angle", "status", "angmin", "angmax"]
GEN_COLS = ["bus", "Pg", "Qg", "Qmax", "Qmin", "Vg", "mBase", "status", "Pmax", "Pmin"]


def read_matpower(path: Path):
    text = Path(path).read_text(errors="ignore")

    def table(name, cols):
        block = re.search(rf"mpc\.{name}\s*=\s*\[(.*?)\n\s*\];", text, re.S).group(1)
        rows = []
        for line in block.splitlines():
            line = line.split("%")[0].strip().rstrip(";").strip()
            if line:
                rows.append([float(v) for v in line.split()])
        return pd.DataFrame(np.array(rows)[:, :len(cols)], columns=cols)

    bus, branch, gen = table("bus", BUS_COLS), table("branch", BRANCH_COLS), table("gen", GEN_COLS)
    names = re.search(r"mpc\.bus_name\s*=\s*\{(.*?)\n\s*\};", text, re.S).group(1)
    bus["name"] = [s.strip().strip("';").strip() for s in names.splitlines() if s.strip().startswith("'")]
    return bus, branch, gen


def sensitivities(bus, branch, slack_bus):
    idx = {b: i for i, b in enumerate(bus.bus_i)}
    nb, nl = len(bus), len(branch)
    f = branch.fbus.map(idx).to_numpy(); t = branch.tbus.map(idx).to_numpy()
    A = np.zeros((nl, nb)); A[np.arange(nl), f] = 1.0; A[np.arange(nl), t] = -1.0
    Bd = np.diag(1.0 / branch.x.to_numpy())
    Bbus = A.T @ Bd @ A
    s = idx[slack_bus]; keep = [i for i in range(nb) if i != s]
    Xf = np.zeros((nb, nb)); Xf[np.ix_(keep, keep)] = np.linalg.inv(Bbus[np.ix_(keep, keep)])
    psi = Bd @ A @ Xf
    phi_self = psi[np.arange(nl), f] - psi[np.arange(nl), t]
    with np.errstate(divide="ignore", invalid="ignore"):
        lodf = (psi[:, f] - psi[:, t]) / (1.0 - phi_self)
    np.fill_diagonal(lodf, -1.0)
    return psi, lodf, idx, phi_self


def distributed_isf(psi, gen, idx, nb):
    w = np.zeros(nb)
    on = gen[(gen.status > 0) & (gen.Pmax > 0)]
    for b, cap in on.groupby("bus").Pmax.sum().items():
        w[idx[b]] += cap
    w /= w.sum()
    return psi - (psi @ w)[:, None], w


class Network:
    def __init__(self, case: Path):
        self.bus, self.branch, self.gen = read_matpower(case)
        self.slack = int(self.bus[self.bus.type == 3].bus_i.iloc[0])
        self.psi, self.lodf, self.idx, self.phi_self = sensitivities(self.bus, self.branch, self.slack)
        self.psi_d, self.w = distributed_isf(self.psi, self.gen, self.idx, len(self.bus))
        self.names = dict(zip(self.bus.bus_i, self.bus.name))
        self.kv = dict(zip(self.bus.bus_i, self.bus.baseKV))
        self.rate = self.branch.rateC.to_numpy()          # emergency rating, the one populated
        self.monitored = self.rate > 0
        # an outage that islands part of the network has 1 - phi_self ~ 0: not a valid N-1 case
        self.valid_outage = (np.abs(1.0 - self.phi_self) > 1e-6) & (self.branch.status.to_numpy() > 0)

    # ---- mapping ---------------------------------------------------------
    def bus_of(self, label: str, area: int = 2):
        """'GATES 230' -> bus number: same rule as the econ notebook's resolve()."""
        name, *k = label.split()
        target = float(k[0]) if k else 230.0
        ca = self.bus[self.bus.area == area]
        hit = ca[ca.name == name]
        if hit.empty:
            hit = ca[ca.name.str.startswith(name)]
        if hit.empty:
            raise KeyError(label)
        hit = hit.assign(d=(hit.baseKV - target).abs()).sort_values("d")
        return int(hit.bus_i.iloc[0])

    def stem(self, name):
        return re.sub(r"[\d\s]+$", "", name.strip())

    def pocket_of(self, b):
        s = self.stem(self.names[b])
        return set(self.bus[self.bus.name.map(self.stem) == s].bus_i.astype(int))

    def export_lines(self, pocket, rated_only=True):
        """[(branch index, sign)] with exactly one end in the pocket; sign makes + = power leaving."""
        out = []
        for k in range(len(self.branch)):
            fi, ti = self.branch.fbus[k] in pocket, self.branch.tbus[k] in pocket
            if fi != ti and (self.rate[k] > 0 or not rated_only):
                out.append((k, 1.0 if fi else -1.0))
        return out

    def line_name(self, k):
        f, t = self.branch.fbus[k], self.branch.tbus[k]
        return f"{self.names[f]}–{self.names[t]} {self.kv[f]:.0f}"

    # ---- operating point -------------------------------------------------
    def injections(self, extra_load: dict | None = None):
        """Net MW injection per bus from the case snapshot (Pg - Pd), plus extra loads {bus: MW}."""
        p = np.zeros(len(self.bus))
        on = self.gen[self.gen.status > 0]
        for b, pg in on.groupby("bus").Pg.sum().items():
            p[self.idx[b]] += pg
        p -= self.bus.Pd.to_numpy()
        for b, mw in (extra_load or {}).items():
            p[self.idx[b]] -= mw
        return p

    # ---- constructed operating points ------------------------------------
    def spring_midday(self, load_factor=0.5, area=2):
        """CONSTRUCTED: area loads x load_factor; the area's online generators scaled down in proportion to
        their output so the area's net position (and so imports) is unchanged. Returns net injections."""
        p = self.injections()
        a = self.bus.area.to_numpy() == area
        d_load = self.bus.Pd.to_numpy() * a * (1 - load_factor)            # MW of load removed per bus
        on = self.gen[(self.gen.status > 0)]
        g = np.zeros(len(self.bus))
        for b, pg in on.groupby("bus").Pg.sum().items():
            g[self.idx[b]] += pg
        g_area = g * a
        scale = d_load.sum() / g_area.sum()
        return p + d_load - g_area * scale

    def add_balanced(self, p, bus_mw: dict, area=2, exclude=()):
        """Add injections {bus: MW} (+ = generation) and take the same total off the area's other
        generation in proportion to its output, so nothing new is left to the slack."""
        p = p.copy()
        on = self.gen[self.gen.status > 0]
        g = np.zeros(len(self.bus))
        for b, pg in on.groupby("bus").Pg.sum().items():
            g[self.idx[b]] += pg
        mask = (self.bus.area.to_numpy() == area) & (g > 0)
        for b in exclude:
            mask[self.idx[b]] = False
        w = np.where(mask, g, 0.0); w /= w.sum()
        total = 0.0
        for b, mw in bus_mw.items():
            p[self.idx[b]] += mw; total += mw
        return p - total * w

    def export_n1_loading(self, f, ex):
        """Worst post-contingency loading (% rateC) in the EXPORT direction over the pocket's export lines."""
        ks = np.array([k for k, _ in ex]); sg = np.array([s for _, s in ex])
        post = f[ks][:, None] + self.lodf[ks, :] * f[None, :]
        post[:, ~self.valid_outage] = np.nan
        for i, k in enumerate(ks):
            post[i, k] = np.nan
        out = sg[:, None] * post / self.rate[ks][:, None] * 100
        base = sg * f[ks] / self.rate[ks] * 100
        return np.nanmax(np.r_[out.ravel(), base])

    def flows(self, p):
        """DC branch flows; any injection mismatch is picked up by the distributed slack."""
        return self.psi_d @ p

    def n1_loading(self, f):
        """Post-contingency loading (% of rateC) on every monitored branch for every valid outage.
        Returns (base % array, post % matrix [monitored k, outage j]); outage j's own column is NaN."""
        post = f[:, None] + self.lodf * f[None, :]
        post[:, ~self.valid_outage] = np.nan
        np.fill_diagonal(post, np.nan)
        with np.errstate(divide="ignore", invalid="ignore"):
            pct_post = np.abs(post) / self.rate[:, None] * 100
            pct_base = np.abs(f) / self.rate * 100
        pct_post[~self.monitored, :] = np.nan
        pct_base[~self.monitored] = np.nan
        return pct_base, pct_post
