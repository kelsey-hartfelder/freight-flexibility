"""FAF5 truck flows near each candidate node, and a hub size based on freight demand.

Data (both FHWA / BTS, kept in data/raw/faf5/, gitignored):
    Freight_Analysis_Framework_(FAF5)_Network_Links.shp      NTAD FAF5 network links (geometry, ID)
    FAF5 Total CU Truck Flows by Commodity_2022.csv          2022 assignment, combination-unit trucks
    FAF5 Total Truck Flows by Commodity_2022.csv             2022 assignment, all trucks

Units (FAF5 Assignment Flow Tables data dictionary): trips are DAILY truck trips, tons are ANNUAL
thousand tons. "TOT" columns are both directions. CU = combination units, FHWA classes 8-13 (the
tractor-trailers a corridor charging hub serves); SU = single units, classes 5-7.

FAF5 counts only freight trucks moving between FAF zones (long-haul and regional freight), not local
service or construction trucks, so it should sit below Caltrans' 5-axle AADT on the same road.

Per node, within `radius_km` (default 10 miles, the freight gate):
    cu_trips_max    busiest single link: the corridor a hub would draw from
    route_max       that link's signed route (or road name)
    km_to_max       distance from the node to that link

Hub size: the Kelsey load profile is 250 trucks/day -> 9.9 MW peak (food-delivery duty cycle). Holding
that shape, a hub serving N trucks/day peaks at 9.9 * N / 250 MW. N = capture x cu_trips_max, where
capture is the share of passing CU trucks that are electric AND stop at this hub. It is an assumption,
so it is carried as a range.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

PROFILE_TRUCKS = 250          # trucks/day behind charging_profile_8760.csv
PROFILE_PEAK_MW = 9.9
RADIUS_KM = 16.09             # 10 miles, same as the freight gate
CAPTURE = {"low": 0.01, "central": 0.025, "high": 0.05}

LINK_COLS = ["ID", "Road_Name", "Sign_Rte", "Class_Desc", "NHFN", "County_Nam", "STATE"]


def load_links(shp: Path, bbox=(-122.2, 34.7, -118.5, 38.0)):
    """FAF5 links inside bbox (lon_min, lat_min, lon_max, lat_max), projected to California Albers (m)."""
    import pyogrio
    g = pyogrio.read_dataframe(shp, bbox=bbox, columns=LINK_COLS[1:])
    if "ID" not in g.columns:                                   # ID is read as a column, keep both cases
        g = pyogrio.read_dataframe(shp, bbox=bbox)[LINK_COLS + ["geometry"]]
    return g.to_crs(3310)


def load_flows(csv: Path, ids, kind: str = "CU") -> pd.DataFrame:
    """ID, daily trips (both directions) and annual kilotons, for the given link IDs."""
    trips, tons = f"TOT Trips_22 {kind}", f"TOT Tons_22 {kind}"
    df = pd.read_csv(csv, usecols=["ID", trips, tons])
    df = df[df.ID.isin(set(ids))]
    return df.rename(columns={trips: f"{kind.lower()}_trips", tons: f"{kind.lower()}_ktons"})


def node_flows(master: pd.DataFrame, links, radius_km=RADIUS_KM) -> pd.DataFrame:
    """Busiest FAF5 link within radius of each node. master: index = node, columns lat, lon."""
    import geopandas as gpd
    pts = gpd.GeoSeries(gpd.points_from_xy(master.lon, master.lat), index=master.index, crs=4326).to_crs(3310)
    out = []
    for node, p in pts.items():
        d = links.distance(p) / 1000
        near = links[d <= radius_km].assign(km=d[d <= radius_km])
        if near.empty or near.cu_trips.max() <= 0:
            out.append(dict(node=node)); continue
        top = near.loc[near.cu_trips.idxmax()]
        nearest = links.loc[d.idxmin()]
        out.append(dict(
            node=node,
            faf_link_id=int(top.ID),
            route_max=top.Sign_Rte if isinstance(top.Sign_Rte, str) and top.Sign_Rte else top.Road_Name,
            km_to_max=round(top.km, 1),
            cu_trips_max=round(top.cu_trips),
            all_trips_max=round(top.all_trips),
            cu_ktons_max=round(top.cu_ktons),
            nhfn=int(top.NHFN),
            cu_trips_nearest=round(nearest.cu_trips),
            route_nearest=nearest.Sign_Rte if isinstance(nearest.Sign_Rte, str) and nearest.Sign_Rte
            else nearest.Road_Name,
            km_to_nearest=round(d.min(), 2),
        ))
    return pd.DataFrame(out).set_index("node")


def hub_size(cu_trips, capture):
    """Trucks/day and peak MW at a given capture share, holding the 250-truck profile's shape."""
    trucks = np.asarray(cu_trips, dtype=float) * capture
    return trucks, trucks / PROFILE_TRUCKS * PROFILE_PEAK_MW
