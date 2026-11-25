"""Stage 2 storage sizing: per-node battery sweep and knee detection.

For each node and battery size, a one-year hourly LP finds the dispatch that
absorbs the most curtailment, with perfect foresight (an upper bound on what a
real controller would get):

    charge   c_t  only in hours where the node's LMP is negative
    discharge d_t only in other hours, never more than the trucks draw
    grid draw  L_t + c_t <= GRID_CAP_MW   (default: the trucks' own peak)
    SOC        s_t = s_{t-1} + eta*c_t - d_t/eta,  0 <= s_t <= E,  cyclic

    maximise  sum_t d_t

Curtailment absorbed = truck energy served by negative-price power
                     = sum(L_t over negative hours) + sum(d_t),  x redispatch ratio.
Energy the battery stores but never delivers is not counted (same rule as the
econ screen), and charging only in negative hours rules out burning energy
through round-trip losses.

A second LP per size finds the smallest grid connection that size makes
possible (charge at any hour, minimise peak grid draw). It depends only on the
charging profile, so it is the same at every node.

Sizing is sequential: sweep power with ample energy (POWER_SWEEP_HOURS) to find
the power knee, then sweep duration at that power to find the energy knee.
Knees use the Kneedle rule: the point of a concave increasing curve farthest
above the straight line joining its ends, after scaling both axes to [0, 1].
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.sparse import eye, hstack, vstack, csr_matrix

ETA = 0.92                       # one-way efficiency, same as the econ screen
P_GRID = [0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 15]       # MW, power sweep
POWER_SWEEP_HOURS = 8            # ample energy while sweeping power
H_GRID = [0.5, 1, 1.5, 2, 3, 4, 5, 6, 8]               # h, duration sweep at the power knee


# ---------------------------------------------------------------- inputs ----
def load_prices(lmp_dir: Path, nodes) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Hourly mean LMP and congestion component, Pacific local time, 8,760 rows."""
    cols = ["Interval Start", "Location", "LMP", "Congestion"]
    raw = pd.concat([pd.read_csv(f, usecols=cols) for f in sorted(Path(lmp_dir).glob("*.csv"))],
                    ignore_index=True)
    raw = raw[raw.Location.isin(nodes)].drop_duplicates(["Interval Start", "Location"])
    t = pd.to_datetime(raw["Interval Start"], utc=True).dt.tz_convert("US/Pacific").dt.tz_localize(None)
    raw = raw.assign(hour=t.dt.floor("h"))
    full = pd.date_range("2025-01-01 00:00", "2025-12-31 23:00", freq="h")
    out = []
    for col in ("LMP", "Congestion"):
        h = raw.groupby(["hour", "Location"])[col].mean().unstack("Location")
        out.append(h.reindex(full).ffill().bfill())   # DST gap / fall-back repeat
    return out[0], out[1]


def load_profile(profile_csv: Path, index: pd.DatetimeIndex) -> np.ndarray:
    """Hub load (MW) on each hour of `index`, matched on month-day-hour."""
    p = pd.read_csv(profile_csv, parse_dates=["datetime"]).set_index("datetime").mw
    key = lambda ts: ts.strftime("%m-%d %H")
    lookup = dict(zip(p.index.map(key), p.values))
    v = pd.Series([lookup.get(key(ts), np.nan) for ts in index], index=index)
    return v.ffill().bfill().to_numpy()


# ------------------------------------------------------------------ LPs -----
def _soc_rows(T: int):
    """Equality rows for s_t - s_{t-1} - eta c_t + d_t/eta = 0, cyclic."""
    I = eye(T, format="csr")
    shift = csr_matrix((np.ones(T), (np.arange(T), (np.arange(T) - 1) % T)), shape=(T, T))
    return I, I - shift


def dispatch_max_absorb(L, neg, P, E, grid_cap=None):
    """Max-curtailment dispatch. Returns (charge, discharge) arrays."""
    T = len(L)
    if P <= 0 or E <= 0:
        return np.zeros(T), np.zeros(T)
    cap = L.max() if grid_cap is None else grid_cap
    I, D = _soc_rows(T)
    # variables x = [c (T), d (T), s (T)]
    A_eq = hstack([-ETA * I, I / ETA, D], format="csr")
    b_eq = np.zeros(T)
    c_ub = np.where(neg, np.clip(np.minimum(P, cap - L), 0, None), 0.0)
    d_ub = np.where(neg, 0.0, np.minimum(P, L))
    bounds = ([(0, u) for u in c_ub] + [(0, u) for u in d_ub] + [(0, E)] * T)
    obj = np.r_[np.zeros(T), -np.ones(T), np.zeros(T)]
    r = linprog(obj, A_eq=A_eq, b_eq=b_eq, bounds=bounds, method="highs")
    if r.status != 0:
        raise RuntimeError(f"max-absorb LP failed (P={P}, E={E}): {r.message}")
    return r.x[:T], r.x[T:2 * T]


def min_connection(L, P, E):
    """Smallest peak grid draw (MW) reachable with this battery, any-hour charging."""
    T = len(L)
    if P <= 0 or E <= 0:
        return float(L.max())
    I, D = _soc_rows(T)
    # variables x = [c (T), d (T), s (T), G (1)]
    z = csr_matrix((T, 1))
    A_eq = hstack([-ETA * I, I / ETA, D, z], format="csr")
    # L + c - d <= G   ->   c - d - G <= -L
    A_ub = hstack([I, -I, csr_matrix((T, T)), csr_matrix(-np.ones((T, 1)))], format="csr")
    bounds = ([(0, P)] * T + [(0, min(P, l)) for l in L] + [(0, E)] * T + [(0, None)])
    obj = np.r_[np.zeros(3 * T), 1.0]
    r = linprog(obj, A_ub=A_ub, b_ub=-L, A_eq=A_eq, b_eq=np.zeros(T), bounds=bounds, method="highs")
    if r.status != 0:
        raise RuntimeError(f"min-connection LP failed (P={P}, E={E}): {r.message}")
    return float(r.x[-1])


def dispatch_joint(L, neg, P, E, G):
    """Max curtailment absorbed with grid draw capped at G (MW) in every hour.

    Peak shaving needs a charged battery at 17:00 even on days with no negative
    prices, so here the battery may also charge from positive-price power. Energy is
    tracked in two pools so only negative-price energy counts as absorbed:
      pool 1: charged in negative hours (c1), discharged as d1  -> counts
      pool 2: charged in any hour (c2),       discharged as d2  -> does not
    Returns (absorbed MWh over the year excluding the trucks' own negative-hour draw,
    grid draw array) or (None, None) if G is infeasible for this battery.
    """
    T = len(L)
    I, D = _soc_rows(T)
    Z = csr_matrix((T, T))
    # variables x = [c1, c2, d1, d2, s1, s2]  (each T)
    A_eq = vstack([hstack([-ETA * I, Z, I / ETA, Z, D, Z]),      # pool 1 SOC
                   hstack([Z, -ETA * I, Z, I / ETA, Z, D])],     # pool 2 SOC
                  format="csr")
    A_ub = vstack([
        hstack([I, I, -I, -I, Z, Z]),          # L + c - d <= G
        hstack([I, I, Z, Z, Z, Z]),            # c1 + c2 <= P
        hstack([Z, Z, I, I, Z, Z]),            # d1 + d2 <= min(P, L)
        hstack([Z, Z, Z, Z, I, I]),            # s1 + s2 <= E
    ], format="csr")
    b_ub = np.r_[G - L, np.full(T, P), np.minimum(P, L), np.full(T, E)]
    c1_ub = np.where(neg, P, 0.0)                       # pool 1 fills only from negative power
    d1_ub = np.where(neg, 0.0, np.minimum(P, L))        # ... and is spent outside negative hours
    d2_ub = np.minimum(P, L)                            # pool 2 can shave any hour
    bounds = ([(0, u) for u in c1_ub] + [(0, P)] * T + [(0, u) for u in d1_ub]
              + [(0, u) for u in d2_ub] + [(0, E)] * (2 * T))
    # absorbed = sum_neg (L - d2) + sum d1 : pool-2 energy serving trucks in a negative
    # hour displaces negative-price grid draw, so it is subtracted, not double counted.
    eps = 1e-4                                          # discourage pointless pool-2 cycling
    obj = np.r_[np.zeros(T), np.full(T, eps), -np.ones(T), np.where(neg, 1.0, 0.0),
                np.zeros(2 * T)]
    r = linprog(obj, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=np.zeros(2 * T),
                bounds=bounds, method="highs")
    if r.status != 0:
        return None, None
    c1, c2, d1, d2 = (r.x[k * T:(k + 1) * T] for k in range(4))
    return d1.sum() - d2[neg].sum(), L + c1 + c2 - d1 - d2


def tradeoff(L, lmp, P, E, caps, redispatch=1.0):
    """Curtailment absorbed (MWh/day) at each grid-connection cap, for one battery."""
    neg = lmp < 0
    days = len(L) / 24
    out = []
    for G in caps:
        d1, g = dispatch_joint(L, neg, P, E, G)
        out.append({"P_MW": P, "E_MWh": E, "connection_MW": G,
                    "absorbed_MWh_day": None if d1 is None else (L[neg].sum() + d1) * redispatch / days,
                    "feasible": d1 is not None})
    return pd.DataFrame(out)


# -------------------------------------------------------------- metrics -----
def evaluate(L, lmp, cong, P, E, relief_per_mw, redispatch=1.0, grid_cap=None):
    neg = lmp < 0
    binding = cong < 0          # export constraint binding at this node
    c, d = dispatch_max_absorb(L, neg, P, E, grid_cap)
    g = L + c - d
    days = len(L) / 24
    absorbed = (L[neg].sum() + d.sum()) * redispatch
    return {
        "P_MW": P, "E_MWh": E, "hours": E / P if P else 0.0,
        "absorbed_MWh_day": absorbed / days,
        "share_neg": absorbed / redispatch / L.sum(),
        "grid_MWh_binding_day": g[binding].sum() / days,
        "relief_MWh_day": relief_per_mw * g[binding].sum() / days,   # corridor MWh unloaded
        "peak_MW": g.max(),
        "cycles_per_year": d.sum() / E if E else 0.0,
    }


# ===================================================== study 3: LMP value ==
def load_components(lmp_dir: Path, nodes) -> dict[str, pd.DataFrame]:
    """Hourly mean LMP and its Energy / Congestion / Loss parts ($/MWh), 8,760 rows each."""
    cols = ["Interval Start", "Location", "LMP", "Energy", "Congestion", "Loss"]
    raw = pd.concat([pd.read_csv(f, usecols=cols) for f in sorted(Path(lmp_dir).glob("*.csv"))],
                    ignore_index=True)
    raw = raw[raw.Location.isin(nodes)].drop_duplicates(["Interval Start", "Location"])
    t = pd.to_datetime(raw["Interval Start"], utc=True).dt.tz_convert("US/Pacific").dt.tz_localize(None)
    raw = raw.assign(hour=t.dt.floor("h"))
    full = pd.date_range("2025-01-01 00:00", "2025-12-31 23:00", freq="h")
    return {c: raw.groupby(["hour", "Location"])[c].mean().unstack("Location").reindex(full).ffill().bfill()
            for c in cols[2:]}


def dispatch_min_cost(L, price, P, E, grid_cap=None):
    """Battery dispatch that minimises the hub's energy bill at nodal LMP.

    Charges in any hour; discharges only to the trucks (no export) and never in a
    negative-price hour (charging and discharging at once would just burn energy
    through losses to collect negative prices). Returns (charge, discharge).
    """
    T = len(L)
    if P <= 0 or E <= 0:
        return np.zeros(T), np.zeros(T)
    cap = L.max() if grid_cap is None else grid_cap
    I, D = _soc_rows(T)
    A_eq = hstack([-ETA * I, I / ETA, D], format="csr")
    A_ub = hstack([I, -I, csr_matrix((T, T))], format="csr")          # L + c - d <= cap
    neg = price < 0
    bounds = ([(0, P)] * T + [(0, 0.0 if n else min(P, l)) for n, l in zip(neg, L)] + [(0, E)] * T)
    obj = np.r_[price, -price, np.zeros(T)]
    r = linprog(obj, A_ub=A_ub, b_ub=cap - L, A_eq=A_eq, b_eq=np.zeros(T), bounds=bounds, method="highs")
    if r.status != 0:
        raise RuntimeError(f"min-cost LP failed (P={P}, E={E}): {r.message}")
    return r.x[:T], r.x[T:2 * T]


def negative_share_delivered(c, d, neg):
    """Battery energy delivered that came from negative-price charging (proportional pools)."""
    s_neg = s_pos = 0.0
    out = 0.0
    for ct, dt, nt in zip(c, d, neg):
        if nt:
            s_neg += ETA * ct
        else:
            s_pos += ETA * ct
        tot = s_neg + s_pos
        if dt > 0 and tot > 0:
            take = dt / ETA
            f = s_neg / tot
            out += dt * f
            s_neg -= take * f
            s_pos -= take * (1 - f)
            s_neg, s_pos = max(s_neg, 0.0), max(s_pos, 0.0)
    return out


def evaluate_value(L, comp, P, E, relief_per_mw, redispatch=1.0, grid_cap=None):
    """Study 3 metrics for one node and battery size, under min-cost dispatch."""
    lmp, cong = comp["LMP"], comp["Congestion"]
    c, d = dispatch_min_cost(L, lmp, P, E, grid_cap)
    g = L + c - d
    neg, binding = lmp < 0, cong < 0
    days = len(L) / 24
    dg = g - L                                          # change in grid draw from the battery
    absorbed = (L[neg].sum() - d[neg].sum() + negative_share_delivered(c, d, neg)) * redispatch
    return {
        "P_MW": P, "E_MWh": E, "hours": E / P if P else 0.0,
        "bill_k$": (lmp * g).sum() / 1e3,
        "saving_k$": -(lmp * dg).sum() / 1e3,
        "saving_energy_k$": -(comp["Energy"] * dg).sum() / 1e3,
        "saving_congestion_k$": -(cong * dg).sum() / 1e3,
        "saving_loss_k$": -(comp["Loss"] * dg).sum() / 1e3,
        "avg_price_paid": (lmp * g).sum() / g.sum(),
        "absorbed_MWh_day": absorbed / days,
        "drawn_neg_MWh_day": g[neg].sum() / days,
        "relief_MWh_day": relief_per_mw * g[binding].sum() / days,
        "peak_MW": g.max(),
        "cycles_per_year": d.sum() / E if E else 0.0,
    }


def size_node_value(node, L, comp, relief_per_mw, redispatch=1.0, grid_cap=None,
                    p_grid=P_GRID, h_grid=H_GRID, power_hours=POWER_SWEEP_HOURS):
    """Two-pass knee sweep on bill savings ($). Returns (sweep rows, knee row)."""
    rows = [{"node": node, "pass": "power",
             **evaluate_value(L, comp, P, P * power_hours, relief_per_mw, redispatch, grid_cap)}
            for P in p_grid]
    pw = pd.DataFrame(rows)
    P_star = knee(pw.P_MW, pw["saving_k$"])
    en = [{"node": node, "pass": "energy",
           **evaluate_value(L, comp, P_star, P_star * h, relief_per_mw, redispatch, grid_cap)}
          for h in h_grid]
    rows += en
    en = pd.DataFrame(en)
    E_star = knee(np.r_[0, en.E_MWh], np.r_[0.0, en["saving_k$"]])
    best = evaluate_value(L, comp, P_star, E_star, relief_per_mw, redispatch, grid_cap)
    base = pw.iloc[0]
    best.update({"node": node,
                 "absorbed_gain_MWh_day": best["absorbed_MWh_day"] - base.absorbed_MWh_day,
                 "relief_gain_MWh_day": best["relief_MWh_day"] - base.relief_MWh_day,
                 "saving_$_per_kWh_yr": best["saving_k$"] / E_star if E_star else 0.0})
    return pd.DataFrame(rows), best


def knee(x, y):
    """Kneedle knee of a concave increasing curve. Returns the x at the knee."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    if len(x) < 3 or np.ptp(y) <= 1e-9:
        return x[0]
    xn, yn = (x - x.min()) / np.ptp(x), (y - y.min()) / np.ptp(y)
    return x[int(np.argmax(yn - xn))]


# --------------------------------------------------------------- driver -----
def size_node(node, L, lmp, cong, relief_per_mw, redispatch=1.0, grid_cap=None,
              p_grid=P_GRID, h_grid=H_GRID, power_hours=POWER_SWEEP_HOURS):
    """Two-pass sweep for one node. Returns (sweep rows, knee row)."""
    rows = []
    for P in p_grid:
        r = evaluate(L, lmp, cong, P, P * power_hours, relief_per_mw, redispatch, grid_cap)
        rows.append({"node": node, "pass": "power", **r})
    pw = pd.DataFrame(rows)
    P_star = knee(pw.P_MW, pw.absorbed_MWh_day)

    for h in h_grid:
        r = evaluate(L, lmp, cong, P_star, P_star * h, relief_per_mw, redispatch, grid_cap)
        rows.append({"node": node, "pass": "energy", **r})
    en = pd.DataFrame(rows[len(pw):])
    E_star = knee(np.r_[0, en.E_MWh], np.r_[pw.absorbed_MWh_day.iloc[0], en.absorbed_MWh_day])

    best = evaluate(L, lmp, cong, P_star, E_star, relief_per_mw, redispatch, grid_cap)
    base = pw.iloc[0]
    best.update({
        "node": node,
        "gain_MWh_day": best["absorbed_MWh_day"] - base.absorbed_MWh_day,
        "relief_gain_MWh_day": best["relief_MWh_day"] - base.relief_MWh_day,
        "min_connection_MW": min_connection_cached(tuple(np.round(L, 6)), P_star, E_star),
    })
    return pd.DataFrame(rows), best


@lru_cache(maxsize=None)
def min_connection_cached(L_tuple, P, E):
    return min_connection(np.array(L_tuple), P, E)


def run_all(nodes, L, lmp, cong, relief, redispatch, grid_cap=None, progress=print):
    sweeps, best = [], []
    for n in nodes:
        s, b = size_node(n, L, lmp[n].to_numpy(), cong[n].to_numpy(),
                         relief[n], redispatch.get(n, 1.0), grid_cap)
        sweeps.append(s); best.append(b)
        progress(f"{n:16s} knee {b['P_MW']:.0f} MW / {b['E_MWh']:.1f} MWh  "
                 f"absorbed {b['absorbed_MWh_day']:.1f} MWh/day (+{b['gain_MWh_day']:.1f})")
    cols = ["node", "P_MW", "E_MWh", "hours", "absorbed_MWh_day", "gain_MWh_day", "share_neg",
            "relief_MWh_day", "relief_gain_MWh_day", "peak_MW", "min_connection_MW", "cycles_per_year"]
    return pd.concat(sweeps, ignore_index=True), pd.DataFrame(best)[cols]
