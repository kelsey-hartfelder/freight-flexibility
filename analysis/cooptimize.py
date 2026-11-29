"""Step 3: co-optimise solar, battery and grid connection at each node.

One annual hourly LP per node chooses

    S  solar, MW_ac          P  battery power, MW
    E  battery energy, MWh   G  grid connection, MW

and the hourly dispatch, to minimise total annual cost:

    sum_t LMP_t * g_t  +  aS*S + aP*P + aE*E + aG*G          ($/yr)

where a* are annualised capital + fixed O&M (capital recovery factor x capex + FOM).

Hourly variables: g (grid draw), u (solar -> trucks), cs (solar -> battery),
cg (grid -> battery), d (battery -> trucks), soc.

    g + u + d - cg = L            trucks are always served (fixed load, no waiting)
    u + cs        <= cf * S       solar available; the rest is curtailed on site
    cg + cs       <= P            charge power
    d             <= P, d <= L    discharge power; battery serves only the trucks
    d = 0 in negative-price hours (no burning energy through losses for negative prices),
      except, under a connection cap, the part of the truck load above the cap
    soc_t = soc_{t-1} + eta (cg + cs) - d / eta,   0 <= soc <= E,   cyclic
    0 <= g <= G <= G_cap          no export; optional cap on the connection

Reference case: trucks only, no solar or battery, connection = the trucks' own peak.
Net benefit = reference cost - optimal cost.

Curtailment absorbed counts only grid energy drawn in negative-price hours that ends up
in a truck (directly, or via the battery's negative-price pool). Solar energy never counts:
on-site solar *displaces* grid draw, so in a negative-price hour it reduces absorption.
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, eye, hstack, vstack

from storage_sizing import negative_share_delivered

ETA = 0.92


def crf(rate: float, years: int) -> float:
    return rate * (1 + rate) ** years / ((1 + rate) ** years - 1)


# Consumer price index ratios, approximate (BLS CPI-U annual averages)
CPI_2023_TO_2025 = 1.057
CPI_2020_TO_2025 = 1.244


@dataclass
class Costs:
    """Capital and fixed O&M costs, converted to 2025 $ to match the 2025 LMPs.

    Defaults: NREL ATB 2025 (base and dollar year 2023), Moderate scenario, cost year 2025
    (workbook `2025_v2_Workbook_11-11-2026.xlsx`, sheets Summary_CAPEX and Summary_FOM).

    solar_capex / solar_fom    Utility PV (any resource class): $1,465/kW_ac, $23.9/kW_ac-yr
    batt_energy / batt_power   from ATB's 2 h and 4 h CAPEX ($936, $1,397/kW): cost rises by exactly
                               $230/kWh per hour of duration, leaving $476/kW for power
    batt_fom_energy / _power   same split of fixed O&M: $8.9/kWh-yr + $14.3/kW-yr
    intercon                   $400/kW (GridLab/E3 2021, 2020 $) weighted-average distribution upgrade
    rate                       real discount rate
    itc                        investment tax credit fraction on solar + battery capex (sensitivity)
    """
    solar_capex: float = 1465.5 * CPI_2023_TO_2025
    solar_fom: float = 23.91 * CPI_2023_TO_2025
    solar_life: int = 30
    batt_energy: float = 230.18 * CPI_2023_TO_2025
    batt_power: float = 476.0 * CPI_2023_TO_2025
    batt_fom_energy: float = 8.905 * CPI_2023_TO_2025
    batt_fom_power: float = 14.25 * CPI_2023_TO_2025
    batt_life: int = 15
    intercon: float = 400.0 * CPI_2020_TO_2025
    intercon_life: int = 40
    rate: float = 0.07
    itc: float = 0.0

    @classmethod
    def atb2035(cls, **kw):
        """ATB 2025 Moderate, cost year 2035 (2035 CAPEX: PV $1,000/kW_ac; battery 2 h $764, 4 h $1,084/kW)."""
        c = CPI_2023_TO_2025
        base = dict(solar_capex=1000.0 * c, solar_fom=18.96 * c,
                    batt_energy=159.75 * c, batt_power=444.8 * c,
                    batt_fom_energy=6.185 * c, batt_fom_power=13.03 * c)
        return cls(**(base | kw))

    def annual(self) -> dict:
        """Annualised $/MW-yr (or $/MWh-yr for energy)."""
        k = 1000.0
        cb, cs, cg = crf(self.rate, self.batt_life), crf(self.rate, self.solar_life), crf(self.rate, self.intercon_life)
        f = 1 - self.itc
        return {
            "S": k * (self.solar_capex * f * cs + self.solar_fom),
            "P": k * (self.batt_power * f * cb + self.batt_fom_power),
            "E": k * (self.batt_energy * f * cb + self.batt_fom_energy),
            "G": k * self.intercon * cg,
        }


def _soc_shift(T):
    I = eye(T, format="csr")
    return I - csr_matrix((np.ones(T), (np.arange(T), (np.arange(T) - 1) % T)), shape=(T, T))


def solve(L, lmp, cf, costs: Costs, G_cap=None, allow_solar=True, allow_battery=True,
          credit=None, credit_cap=None):
    """Return dict of sizes, dispatch arrays and cost terms.

    credit / credit_cap (optional, arrays of length T): a value in $/MWh for grid energy the hub draws
    while the pocket's renewables are being curtailed, up to credit_cap MW in each hour (the curtailment
    there). Used to value absorbed transmission-induced wind curtailment, which LMPs don't always show.
    In hours with credit_cap > 0 the battery may charge but not discharge, so it can't cycle energy
    through losses to collect the credit.
    """
    T = len(L)
    a = costs.annual()
    I = eye(T, format="csr"); Z = csr_matrix((T, T)); D = _soc_shift(T)
    col = lambda v: csr_matrix(np.asarray(v, float).reshape(-1, 1))
    zc = csr_matrix((T, 1))
    # variable order: [g, u, cs, cg, d, soc] (each T), then S, P, E, G
    nT = 6 * T
    rows_eq = [
        hstack([I, I, Z, -I, I, Z, zc, zc, zc, zc]),                          # balance = L
        hstack([Z, Z, -ETA * I, -ETA * I, I / ETA, D, zc, zc, zc, zc]),       # soc = 0
    ]
    b_eq = np.r_[L, np.zeros(T)]
    rows_ub = [
        hstack([Z, I, I, Z, Z, Z, col(-cf), zc, zc, zc]),                     # u + cs <= cf S
        hstack([Z, Z, I, I, Z, Z, zc, col(-np.ones(T)), zc, zc]),             # cg + cs <= P
        hstack([Z, Z, Z, Z, I, Z, zc, col(-np.ones(T)), zc, zc]),             # d <= P
        hstack([Z, Z, Z, Z, Z, I, zc, zc, col(-np.ones(T)), zc]),             # soc <= E
        hstack([I, Z, Z, Z, Z, Z, zc, zc, zc, col(-np.ones(T))]),             # g <= G
    ]
    A_eq, A_ub = vstack(rows_eq, format="csr"), vstack(rows_ub, format="csr")
    b_ub = np.zeros(5 * T)
    neg = lmp < 0
    # No discharge in negative hours (it would only burn energy through losses), except
    # what a connection cap forces: the part of the truck load above the cap.
    neg_allow = np.zeros(T) if G_cap is None else np.clip(L - G_cap, 0, None)
    d_ub = np.where(neg, neg_allow, L) if allow_battery else np.zeros(T)
    if credit is not None:
        d_ub = np.where(np.asarray(credit_cap) > 0, np.minimum(d_ub, neg_allow), d_ub)
    bounds = ([(0, None)] * T + [(0, None)] * T + [(0, None)] * T + [(0, None)] * T
              + [(0, u) for u in d_ub] + [(0, None)] * T
              + [(0, None if allow_solar else 0.0),
                 (0, None if allow_battery else 0.0),
                 (0, None if allow_battery else 0.0),
                 (0, G_cap)])
    obj = np.r_[lmp, np.zeros(5 * T), a["S"], a["P"], a["E"], a["G"]]
    if credit is not None:                                   # extra variables: absorbed curtailment, MW
        A_eq = hstack([A_eq, csr_matrix((2 * T, T))], format="csr")
        A_ub = vstack([hstack([A_ub, csr_matrix((5 * T, T))]),
                       hstack([-I, Z, Z, Z, Z, Z, zc, zc, zc, zc, I])], format="csr")   # absorbed <= g
        b_ub = np.r_[b_ub, np.zeros(T)]
        bounds += [(0, float(c)) for c in credit_cap]
        obj = np.r_[obj, -np.asarray(credit, float)]
    r = linprog(obj, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=bounds, method="highs")
    if r.status != 0:
        return {"status": r.message}
    x = r.x
    g, u, cs, cg, d, soc = (x[k * T:(k + 1) * T] for k in range(6))
    S, P, E, G = x[nT:nT + 4]
    out = {"status": "ok", "S": S, "P": P, "E": E, "G": G, "g": g, "u": u, "cs": cs, "cg": cg, "d": d,
           "energy_cost": float(lmp @ g),
           "capital_cost": float(a["S"] * S + a["P"] * P + a["E"] * E + a["G"] * G),
           "total_cost": float(r.fun)}
    if credit is not None:
        ab = x[nT + 4:]
        out.update({"absorbed_credit": ab, "credit_value": float(np.asarray(credit) @ ab)})
    return out


def metrics(res, L, lmp, cong, relief_per_mw, redispatch=1.0):
    neg, binding = lmp < 0, cong < 0
    days = len(L) / 24
    g, d, cg = res["g"], res["d"], res["cg"]
    grid_to_trucks_neg = (g - cg)[neg].sum()            # = L - solar - battery, in negative hours
    absorbed = (grid_to_trucks_neg + negative_share_delivered(cg, d, neg)) * redispatch
    return {
        "absorbed_MWh_day": absorbed / days,
        "relief_MWh_day": relief_per_mw * g[binding].sum() / days,
        "solar_used_MWh_day": (res["u"] + res["cs"]).sum() / days,
        "grid_MWh_day": g.sum() / days,
        "peak_grid_MW": g.max(),
    }


def run_node(node, L, lmp, cong, cf, relief_per_mw, costs: Costs, G_cap=None, redispatch=1.0):
    ref = solve(L, lmp, cf, costs, G_cap=None, allow_solar=False, allow_battery=False)
    opt = solve(L, lmp, cf, costs, G_cap=G_cap)
    if opt["status"] != "ok":
        return {"node": node, "status": opt["status"]}
    m_ref = metrics(ref, L, lmp, cong, relief_per_mw, redispatch)
    m = metrics(opt, L, lmp, cong, relief_per_mw, redispatch)
    return {
        "node": node, "status": "ok",
        "solar_MW": opt["S"], "battery_MW": opt["P"], "battery_MWh": opt["E"],
        "hours": opt["E"] / opt["P"] if opt["P"] > 1e-6 else 0.0, "connection_MW": opt["G"],
        "energy_cost_k$": opt["energy_cost"] / 1e3, "capital_cost_k$": opt["capital_cost"] / 1e3,
        "total_cost_k$": opt["total_cost"] / 1e3, "ref_cost_k$": ref["total_cost"] / 1e3,
        "net_benefit_k$": (ref["total_cost"] - opt["total_cost"]) / 1e3,
        **m,
        "absorbed_gain_MWh_day": m["absorbed_MWh_day"] - m_ref["absorbed_MWh_day"],
        "relief_gain_MWh_day": m["relief_MWh_day"] - m_ref["relief_MWh_day"],
    }


# ------------------------------------------------------------------ solar ----
def solar_cf_placeholder(lat, lon, index, annual_cf=0.28):
    """PLACEHOLDER hourly AC capacity factor: clear-sky single-axis tracker (pvlib),
    ILR 1.34, scaled so the annual AC capacity factor equals `annual_cf`.
    Clear-sky keeps the daily and seasonal shape but has no clouds or tule fog;
    replace with PVWatts/NSRDB (load_pvwatts) before quoting results."""
    import pvlib
    times = pd.DatetimeIndex(index).tz_localize("Etc/GMT+8") + pd.Timedelta(minutes=30)   # PST, mid-hour
    loc = pvlib.location.Location(lat, lon)
    sp = loc.get_solarposition(times)
    cs = loc.get_clearsky(times, solar_position=sp)
    trk = pvlib.tracking.singleaxis(sp.apparent_zenith, sp.azimuth, max_angle=60, backtrack=True, gcr=0.35)
    poa = pvlib.irradiance.get_total_irradiance(trk.surface_tilt.fillna(0), trk.surface_azimuth.fillna(180),
                                                sp.apparent_zenith, sp.azimuth, cs.dni, cs.ghi, cs.dhi)
    dc = (poa.poa_global.fillna(0) / 1000.0).clip(lower=0)          # per kW_dc, before losses
    ac = np.minimum(dc * 1.34, 1.0)                                  # ILR 1.34, clip at inverter
    ac = ac * (annual_cf / ac.mean())
    return np.clip(ac.to_numpy(), 0, 1)


def load_pvwatts(csv: Path) -> np.ndarray:
    """Hourly AC output (W) from a PVWatts v8 hourly CSV for 1 kW_ac, as capacity factor."""
    df = pd.read_csv(csv)
    col = [c for c in df.columns if c.lower().startswith("ac")][0]
    return (df[col].to_numpy() / 1000.0).clip(0, 1)[:8760]
