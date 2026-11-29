"""Scaling: how many MW of freight charging it takes to absorb a pocket's curtailment.

Kept separate from the single-hub results (storage_sizing, cooptimize, network): it asks how much hub
capacity a pocket needs, not what one 9.9 MW hub does.

Denominator — CAISO "Curtailed and Non-Operational Generator" daily reports, rows with
NATURE OF WORK = TRANSMISSION_INDUCED (generators held back because the network couldn't take their
output). CAISO reports *capacity offline x hours*, an upper bound. Here each curtailment is turned into
energy actually lost, hour by hour:

    lost_t = max(0, avail_t * Pmax - (Pmax - curtailed MW))

i.e. energy is lost only when the plant could have produced more than its curtailed limit allows.
avail_t: solar = clear-sky tracker profile at the pocket (placeholder, as in cooptimize.py);
wind = flat 35% (no hourly wind data). Storage and conventional/hydro resources are excluded: the
question is renewable energy a hub could absorb.

Only solar and wind resources that can be located and placed in one of the project's pockets count.
"""
from __future__ import annotations

import glob
import re
from pathlib import Path

import numpy as np
import pandas as pd

WIND_CF = 0.35
POCKET_RADIUS_KM = 30.0


# ------------------------------------------------------------------ parse --
def parse_reports(folder: Path) -> pd.DataFrame:
    """All rows of every daily report (slow: ~1.5 min for a year). Use load_ti() for the cached TI rows."""
    import openpyxl
    rows = []
    for p in sorted(glob.glob(str(Path(folder) / "*.xlsx"))):
        wb = openpyxl.load_workbook(p, read_only=True, data_only=True); ws = wb.worksheets[0]
        hdr, trade = None, None
        for r in ws.iter_rows(values_only=True):
            cells = [c for c in r if c is not None]
            if not cells:
                continue
            if str(cells[0]).startswith("Trade Date:"):
                trade = str(cells[0]).split(":", 1)[1].strip()
            if "OUTAGE MRID" in r:
                hdr = list(r); continue
            if hdr:
                rec = dict(zip(hdr, r)); rec.pop(None, None)
                if rec.get("RESOURCE ID"):
                    rec["trade_date"] = trade; rows.append(rec)
        wb.close()
    return pd.DataFrame(rows)


def transmission_induced(df: pd.DataFrame) -> pd.DataFrame:
    """TI rows, each clipped to its own trade date (long outages repeat on every daily report)."""
    ti = df[df["NATURE OF WORK"] == "TRANSMISSION_INDUCED"].copy()
    ti["trade_date"] = pd.to_datetime(ti.trade_date)
    s = pd.to_datetime(ti["CURTAILMENT START DATE TIME"]); e = pd.to_datetime(ti["CURTAILMENT END DATE TIME"])
    d0 = ti.trade_date; d1 = d0 + pd.Timedelta(days=1)
    ti["s"] = s.where(s > d0, d0)
    e = e.fillna(d1); ti["e"] = e.where(e < d1, d1)
    ti = ti[ti.e > ti.s].copy()
    ti["MW"] = pd.to_numeric(ti["CURTAILMENT MW"]); ti["Pmax"] = pd.to_numeric(ti["RESOURCE PMAX MW"])
    ti["hours"] = (ti.e - ti.s).dt.total_seconds() / 3600
    ti["MWh_capacity"] = ti.MW * ti.hours
    nm = ti["RESOURCE NAME"].str.upper()
    ti["type"] = np.select(
        [nm.str.contains("BESS|STORAGE|BATTERY") & ~nm.str.contains("PV|SOLAR"),
         nm.str.contains(r"\bPV\b|SOLAR|\bSOL\b"), nm.str.contains(r"WIND|\bWND\b")],
        ["storage", "solar", "wind"], "other")
    ti["stem"] = ti["RESOURCE ID"].str.split("_").str[0]
    return ti


# ---------------------------------------------------------------- locate --
def _hav(a, b, c, d):
    a, b, c, d = map(np.radians, [a, b, c, d])
    return 6371 * 2 * np.arcsin(np.sqrt(np.sin((c - a) / 2) ** 2 + np.cos(a) * np.cos(c) * np.sin((d - b) / 2) ** 2))


def locate_stems(stems, pnode_csv: Path, substations, extra: dict | None = None) -> pd.DataFrame:
    """Stem -> (lat, lon, source). Order: hand-placed `extra` (the project's own node coordinates, then the
    cleaned outage workbook's pocket table), CAISO price-map pnodes sharing the stem, then a CEC substation
    name match that is unambiguous (all matches within 25 km)."""
    loc = pd.read_csv(pnode_csv); loc["stem"] = loc.name.str.split("_").str[0]
    pn = loc.groupby("stem")[["latitude", "longitude"]].mean()
    subs = substations[substations.STATE == "CA"].copy()
    subs["norm"] = subs.Name.fillna("").str.upper().str.replace(r"[^A-Z0-9]", "", regex=True)
    out = []
    for st in pd.unique(stems):
        if extra and st in extra:
            out.append((st, *extra[st][:2], extra[st][2])); continue
        if st in pn.index:
            out.append((st, pn.at[st, "latitude"], pn.at[st, "longitude"], "CAISO price map")); continue
        key = re.sub(r"\d+$", "", st)
        hit = subs[subs.norm.str.startswith(key)] if len(key) >= 4 else subs.iloc[:0]
        if not hit.empty:
            la, lo = hit.Lat.astype(float), hit.Lon.astype(float)
            if _hav(la.min(), lo.min(), la.max(), lo.max()) <= 25:
                out.append((st, la.mean(), lo.mean(), f"CEC substation name ({hit.Name.iloc[0]})")); continue
        out.append((st, np.nan, np.nan, "not located"))
    return pd.DataFrame(out, columns=["stem", "lat", "lon", "loc_source"]).set_index("stem")


def assign_pockets(loc: pd.DataFrame, master: pd.DataFrame, radius_km=POCKET_RADIUS_KM) -> pd.DataFrame:
    """Nearest project node within radius -> that node's pocket (WECC240 bus)."""
    loc = loc.copy()
    ok = loc.lat.notna()
    D = np.array([[_hav(r.lat, r.lon, master.at[n, "lat"], master.at[n, "lon"]) for n in master.index]
                  for r in loc[ok].itertuples()])
    loc.loc[ok, "nearest_node"] = [master.index[i] for i in D.argmin(1)]
    loc.loc[ok, "km_to_node"] = D.min(1)
    loc["pocket"] = np.where(loc.km_to_node <= radius_km, loc.nearest_node.map(master.pocket_group), None)
    return loc


# ----------------------------------------------------------- lost energy --
def hourly_lost(ti: pd.DataFrame, index: pd.DatetimeIndex, solar_cf: dict) -> pd.DataFrame:
    """Hourly MW of renewable energy lost per pocket. solar_cf: {pocket: array on `index`}."""
    pos = {t: i for i, t in enumerate(index)}
    out = {p: np.zeros(len(index)) for p in solar_cf}
    for r in ti.itertuples():
        if r.pocket not in out:
            continue
        h0, h1 = r.s.floor("h"), r.e.ceil("h")
        for h in pd.date_range(h0, h1, freq="h", inclusive="left"):
            i = pos.get(h)
            if i is None:
                continue
            frac = (min(r.e, h + pd.Timedelta(hours=1)) - max(r.s, h)).total_seconds() / 3600
            avail = solar_cf[r.pocket][i] if r.type == "solar" else WIND_CF
            out[r.pocket][i] += frac * max(0.0, avail * r.Pmax - (r.Pmax - r.MW))
    return pd.DataFrame(out, index=index)


# ---------------------------------------------------------------- scaling --
def absorbed(H, L, surplus, ref_mw=9.9, battery=None, eta=0.92):
    """MWh absorbed over the year by H MW of hubs (profile L scaled by H / ref_mw).
    battery: None, or (P_per_MW_hub, E_per_MW_hub), a greedy battery charging only from surplus."""
    load = L * (H / ref_mw)
    direct = np.minimum(load, surplus)
    if battery is None:
        return direct.sum()
    P, E = battery[0] * H, battery[1] * H
    soc, extra = 0.0, 0.0
    for l, s, dr in zip(load, surplus, direct):
        spare = s - dr
        if spare > 0:
            c = min(P, spare, (E - soc) / eta); soc += c * eta; extra += c
        need = l - dr
        if need > 0 and soc > 0:
            d = min(P, soc, need); soc -= d
    return direct.sum() + extra


def size_for_share(share, L, surplus, battery=None, hi=20000.0):
    """Smallest H (MW) absorbing `share` of annual surplus, or NaN if not reachable by hi."""
    target = share * surplus.sum()
    if target <= 0 or absorbed(hi, L, surplus, battery=battery) < target:
        return np.nan
    lo, up = 0.0, hi
    for _ in range(40):
        mid = (lo + up) / 2
        if absorbed(mid, L, surplus, battery=battery) >= target:
            up = mid
        else:
            lo = mid
    return up


def max_share(L, surplus, H=20000.0, battery=None):
    return absorbed(H, L, surplus, battery=battery) / surplus.sum() if surplus.sum() > 0 else np.nan
