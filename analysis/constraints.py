"""Check the model's 'key export lines' against the constraints CAISO actually binds.

CAISO OASIS publishes shadow prices for every transmission constraint (branch, nomogram or flowgate) that binds
in a market run, and for branches the contingency it bound under. A constraint appears in the data only when it
binds, so "hours present with a non-zero shadow price" = binding hours.

OASIS constraint names usually spell out the branch, e.g.
    30515_WARNERVL_230_30800_WILSON_A_230_BR_1 _1      (from-bus no. _ name _ kV _ to-bus no. _ name _ kV _ BR _ circuit)
or name a nomogram / path, e.g.  PATH15_S-N,  7820_TL 230S_OVERLOAD_NG.
Matching is by substation-name tokens, so each model line has a list of spellings to look for.
"""
from __future__ import annotations

import io
import re
import time
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

OASIS = "https://oasis.caiso.com/oasisapi/SingleZip"

# Report names documented in CAISO's OASIS interface specifications (2016-17). Tried in order; if none
# returns data, paste a template URL from the OASIS UI into TEMPLATE_URL in the notebook instead.
CANDIDATE_QUERIES = [
    {"queryname": "PRC_NOMOGRAM", "market_run_id": "DAM", "version": "1", "nomogram_id": "ALL"},
    {"queryname": "PRC_RTM_NOMOGRAM", "market_run_id": "RTM", "version": "1", "nomogram_id": "ALL"},
    {"queryname": "PRC_RTPD_NOMOGRAM", "market_run_id": "RTPD", "version": "1", "nomogram_id": "ALL"},
]

# Substation spellings that appear in CAISO constraint names (8-character bus names, abbreviations)
ALIASES = {
    "MIDWAY": ["MIDWAY"], "GATES": ["GATES"], "PANOCHE": ["PANOCHE", "PANOCHE"], "MOSSLAND": ["MOSSLAND", "MOSSLND", "MOSLND", "MOSS LND", "MOSS_L"],
    "WILSON": ["WILSON"], "BELLOTA": ["BELLOTA", "BELLOTTA"], "LOSBANOS": ["LOSBANOS", "LOS BANO", "LOSBNS", "LOSBANS", "LOS_BAN"],
    "TESLA": ["TESLA"], "NEWARK": ["NEWARK"], "METCALF": ["METCALF"], "GREGG": ["GREGG"], "MORROBAY": ["MORROBAY", "MORRO"],
    "GOLDHILL": ["GOLDHILL", "GOLD HIL"], "VINCENT": ["VINCENT"], "MCCALL": ["MCCALL", "MC CALL"],
}


# Key lines that are elements of a named WECC path; CAISO often binds the path nomogram, whose name has no
# substations (e.g. PATH15_S-N). Only Midway-Los Banos 500 is listed as certain. Midway-Gates 500 and
# Panoche-Los Banos 230 sit beside Path 15 but may not be counted in its flow; add them here only after
# checking CAISO/WECC path definitions.
PATHS = {frozenset({"MIDWAY", "LOSBANOS"}): "PATH15"}


def match_path(cons: pd.DataFrame, end_a: str, end_b: str) -> pd.DataFrame:
    path = PATHS.get(frozenset({end_a, end_b}))
    if not path:
        return cons.iloc[:0]
    pat = path.replace("PATH", r"PATH[\s_-]?")
    return cons[cons.constraint.str.upper().str.contains(pat, regex=True)]


def _fmt(ts: pd.Timestamp) -> str:
    return ts.tz_convert("UTC").strftime("%Y%m%dT%H:%M-0000")


def fetch_month(start: pd.Timestamp, end: pd.Timestamp, query: dict, out_dir: Path, sleep=6.0, template=None):
    """Download one window (≤ 31 days) as CSV into out_dir. Returns the list of CSV paths written."""
    import requests
    if template:
        url = re.sub(r"startdatetime=[^&]+", f"startdatetime={_fmt(start)}", template)
        url = re.sub(r"enddatetime=[^&]+", f"enddatetime={_fmt(end)}", url)
        url = re.sub(r"resultformat=\d", "resultformat=6", url)
        r = requests.get(url, timeout=180)
    else:
        params = {**query, "resultformat": "6", "startdatetime": _fmt(start), "enddatetime": _fmt(end)}
        r = requests.get(OASIS, params=params, timeout=180)
    time.sleep(sleep)                                      # OASIS rate limit
    r.raise_for_status()
    z = zipfile.ZipFile(io.BytesIO(r.content))
    written = []
    for name in z.namelist():
        data = z.read(name)
        if name.lower().endswith(".xml") or b"<ERROR" in data[:500].upper():
            raise RuntimeError(f"OASIS returned an error file: {data[:300]!r}")
        p = out_dir / f"{query.get('queryname', 'TEMPLATE')}_{start:%Y%m}_{name}"
        p.write_bytes(data); written.append(p)
    return written


def load_constraints(folder: Path) -> pd.DataFrame:
    """Read every cached CSV and normalise to: start (UTC), constraint, contingency, shadow, market."""
    frames = []
    for p in sorted(Path(folder).glob("*.csv")):
        df = pd.read_csv(p)
        cols = {c.upper(): c for c in df.columns}
        pick = lambda *names: next((cols[n] for n in names if n in cols), None)
        t = pick("INTERVALSTARTTIME_GMT", "INTERVAL_START_GMT", "STARTTIME_GMT")
        name = pick("NOMOGRAM_ID", "CONSTRAINT_ID", "CONSTRAINT_NAME", "NOMOGRAM_ID_XML", "TI_ID", "FLOWGATE_ID")
        val = pick("SHADOW_PRC", "PRC", "MW", "VALUE")
        cont = pick("CONSTRAINT_CAUSE", "CONTINGENCY", "CONTINGENCY_ID", "REASON", "CONT_ID")
        mkt = pick("MARKET_RUN_ID")
        if not (t and name and val):
            raise KeyError(f"{p.name}: can't find time/name/value columns in {list(df.columns)}")
        item = pick("XML_DATA_ITEM", "DATA_ITEM")
        if item:                                           # keep the shadow-price rows if several items are present
            items = df[item].astype(str).str.upper()
            if items.str.contains("SHADOW|PRC").any():
                df = df[items.str.contains("SHADOW|PRC")]
        frames.append(pd.DataFrame({
            "start": pd.to_datetime(df[t], utc=True), "constraint": df[name].astype(str).str.strip(),
            "contingency": df[cont].astype(str) if cont else "", "shadow": pd.to_numeric(df[val], errors="coerce"),
            "market": df[mkt].astype(str) if mkt else p.name.split("_")[0]}))
    out = pd.concat(frames, ignore_index=True).dropna(subset=["shadow"])
    return out[out.shadow.abs() > 1e-6].drop_duplicates()


def tokens_present(name: str, key: str) -> bool:
    n = name.upper().replace("-", "_")
    return any(a.replace(" ", "") in n.replace(" ", "") for a in ALIASES.get(key, [key]))


def match_line(cons: pd.DataFrame, end_a: str, end_b: str) -> pd.DataFrame:
    """Binding records whose constraint name contains both end substations of a model line."""
    m = cons.constraint.map(lambda s: tokens_present(s, end_a) and tokens_present(s, end_b))
    return cons[m]


def match_any(cons: pd.DataFrame, sub: str) -> pd.DataFrame:
    """Binding records whose constraint name mentions a substation at all (the pocket's real constraints)."""
    return cons[cons.constraint.map(lambda s: tokens_present(s, sub))]


def binding_hours(df: pd.DataFrame) -> pd.DatetimeIndex:
    return pd.DatetimeIndex(df.start.dt.tz_convert("US/Pacific").dt.tz_localize(None).dt.floor("h").unique())
