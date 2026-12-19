"""Travel network analysis - OpenFlights route, airport and airline data (ODbL).

The dataset is a snapshot of the world airline route network: which airline
flies which airport pair, plus airport coordinates and country. The questions
below are the ones a travel business asks before it decides where to sell.

Run:  python analysis.py --data-dir data --out-dir outputs
"""
from __future__ import annotations

import argparse
import json
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

PALETTE = ["#1f4e79", "#2e75b6", "#8faadc", "#c55a11", "#f4b183", "#548235"]
plt.rcParams.update({
    "figure.dpi": 130, "font.size": 9, "axes.titlesize": 10,
    "axes.titleweight": "bold", "axes.edgecolor": "#bbbbbb",
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.7,
})

ROUTE_COLS = ["airline", "airline_id", "src", "src_id", "dst", "dst_id",
              "codeshare", "stops", "equipment"]
AIRPORT_COLS = ["airport_id", "name", "city", "country", "iata", "icao",
                "lat", "lon", "alt", "tz", "dst", "tzname", "type", "source"]
AIRLINE_COLS = ["airline_id", "name", "alias", "iata", "icao", "callsign", "country", "active"]


def read_dat(path: str, cols: list[str]) -> pd.DataFrame:
    return pd.read_csv(path, header=None, names=cols, quotechar='"', na_values=["\\N"])


def haversine(lat1, lon1, lat2, lon2):
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def load(data_dir: str):
    routes = read_dat(os.path.join(data_dir, "routes.dat"), ROUTE_COLS)
    airports = read_dat(os.path.join(data_dir, "airports.dat"), AIRPORT_COLS)
    airlines = read_dat(os.path.join(data_dir, "airlines.dat"), AIRLINE_COLS)

    airports = airports[airports["type"].isin(["airport"])].copy()
    airports["airport_id"] = pd.to_numeric(airports["airport_id"], errors="coerce")
    airports["lat"] = pd.to_numeric(airports["lat"], errors="coerce")
    airports["lon"] = pd.to_numeric(airports["lon"], errors="coerce")
    airports = airports.dropna(subset=["airport_id", "lat", "lon"])
    airports["airport_id"] = airports["airport_id"].astype(int)
    airports["region"] = airports["tzname"].fillna("Unknown").str.split("/").str[0]

    routes["src_id"] = pd.to_numeric(routes["src_id"], errors="coerce")
    routes["dst_id"] = pd.to_numeric(routes["dst_id"], errors="coerce")
    routes = routes.dropna(subset=["src_id", "dst_id"]).copy()
    routes[["src_id", "dst_id"]] = routes[["src_id", "dst_id"]].astype(int)
    routes = routes[routes["src_id"] != routes["dst_id"]]
    routes = routes.merge(airports[["airport_id", "country", "lat", "lon", "region"]],
                          left_on="src_id", right_on="airport_id")
    routes = routes.rename(columns={"country": "src_country", "lat": "src_lat",
                                    "lon": "src_lon", "region": "src_region"}).drop(columns=["airport_id"])
    routes = routes.merge(airports[["airport_id", "country", "lat", "lon", "region"]],
                          left_on="dst_id", right_on="airport_id")
    routes = routes.rename(columns={"country": "dst_country", "lat": "dst_lat",
                                    "lon": "dst_lon", "region": "dst_region"}).drop(columns=["airport_id"])
    routes["distance_km"] = [haversine(a, b, c, d) for a, b, c, d in
                             zip(routes["src_lat"], routes["src_lon"],
                                 routes["dst_lat"], routes["dst_lon"])]
    routes["domestic"] = routes["src_country"] == routes["dst_country"]
    return routes, airports, airlines


def analyse(routes, airports, airlines, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    names = (airports.drop_duplicates("airport_id")
             .set_index("airport_id")[["name", "city", "country", "iata"]])

    ends = pd.concat([
        routes[["src_id"]].rename(columns={"src_id": "airport_id"}),
        routes[["dst_id"]].rename(columns={"dst_id": "airport_id"}),
    ])["airport_id"].value_counts()

    hubs = ends.rename_axis("airport_id").reset_index(name="route_ends")
    hubs = hubs.join(names, on="airport_id")
    hubs["label"] = (hubs["city"].fillna(hubs["iata"]).astype(str) + " ("
                     + hubs["iata"].fillna("?").astype(str) + ")")
    top_airports = hubs.head(15).copy()
    total_ends = int(ends.sum())
    top10_share = float(ends.head(10).sum() / total_ends)
    hub_count_for_half = int((ends.cumsum() / total_ends < 0.5).sum() + 1)

    airlines["airline_id"] = pd.to_numeric(airlines["airline_id"], errors="coerce")
    airline_names = (airlines.dropna(subset=["airline_id"]).drop_duplicates("airline_id")
                     .set_index("airline_id")["name"])
    routes["airline_id"] = pd.to_numeric(routes["airline_id"], errors="coerce")
    code_of = routes.dropna(subset=["airline_id"]).groupby("airline_id")["airline"].first()
    airline_counts = routes.dropna(subset=["airline_id"]).groupby("airline_id").size()
    airline_counts.index = airline_counts.index.astype(int)
    top_airlines = (airline_counts.sort_values(ascending=False).head(15)
                    .rename("routes").reset_index())
    top_airlines["code"] = top_airlines["airline_id"].map(code_of)
    top_airlines["name"] = top_airlines["airline_id"].map(airline_names)
    top_airlines["name"] = top_airlines["name"].fillna(
        top_airlines["code"].astype(str) + " (unnamed in source)")

    domestic = routes.groupby("src_country").agg(
        routes=("src", "size"), domestic=("domestic", "sum")).reset_index()
    domestic["international"] = domestic["routes"] - domestic["domestic"]
    domestic["domestic_share"] = domestic["domestic"] / domestic["routes"]
    top_countries = domestic.sort_values("routes", ascending=False).head(12)

    region = pd.concat([
        routes[["src_region"]].rename(columns={"src_region": "region"}),
        routes[["dst_region"]].rename(columns={"dst_region": "region"}),
    ])["region"].value_counts().rename_axis("region").reset_index(name="route_ends")
    region = region[~region["region"].isin(["Unknown", "Etc"])].head(8)

    dist = routes["distance_km"]
    bands = pd.cut(dist, [0, 500, 1500, 4000, 8000, 20000],
                   labels=["< 500 km", "500-1,500 km", "1,500-4,000 km",
                           "4,000-8,000 km", "> 8,000 km"])
    dist_bands = bands.value_counts().sort_index().rename_axis("band").reset_index(name="routes")

    kpis = {
        "routes": int(len(routes)),
        "airports_served": int(hubs.shape[0]),
        "airlines": int(airline_counts.shape[0]),
        "countries": int(airports["country"].nunique()),
        "median_distance_km": float(dist.median()),
        "long_haul_share": float((dist > 4000).mean()),
        "domestic_share": float(routes["domestic"].mean()),
        "top10_hub_share": top10_share,
        "hubs_for_half_of_traffic": hub_count_for_half,
        "busiest_airport": str(top_airports.iloc[0]["label"]),
        "largest_airline": str(top_airlines.iloc[0]["name"]),
        "largest_airline_routes": int(top_airlines.iloc[0]["routes"]),
    }

    top_airports.to_csv(os.path.join(out_dir, "top_airports.csv"), index=False)
    top_airlines.to_csv(os.path.join(out_dir, "top_airlines.csv"), index=False)
    domestic.to_csv(os.path.join(out_dir, "country_domestic_share.csv"), index=False)
    region.to_csv(os.path.join(out_dir, "region_split.csv"), index=False)
    dist_bands.to_csv(os.path.join(out_dir, "distance_bands.csv"), index=False)
    pd.DataFrame({"route_ends": ends.values}).to_csv(
        os.path.join(out_dir, "hub_concentration.csv"), index=False)
    with open(os.path.join(out_dir, "kpis.json"), "w") as fh:
        json.dump(kpis, fh, indent=2)

    return {"kpis": kpis, "hubs": hubs, "top_airports": top_airports,
            "top_airlines": top_airlines, "domestic": domestic,
            "top_countries": top_countries, "region": region,
            "dist_bands": dist_bands, "dist": dist, "ends": ends}


def charts(res, chart_dir):
    os.makedirs(chart_dir, exist_ok=True)

    fig, ax = plt.subplots(figsize=(6, 4))
    t = res["top_airports"].head(10).iloc[::-1]
    ax.barh(t["label"], t["route_ends"], color=PALETTE[1])
    ax.set_title("Busiest airports by number of route connections")
    ax.set_xlabel("Route ends served")
    fig.tight_layout(); fig.savefig(f"{chart_dir}/top_airports.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    a = res["top_airlines"].head(10).iloc[::-1]
    ax.barh([n[:30] for n in a["name"]], a["routes"], color=PALETTE[3])
    ax.set_title("Airlines operating the most routes")
    ax.set_xlabel("Routes operated")
    fig.tight_layout(); fig.savefig(f"{chart_dir}/top_airlines.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.hist(res["dist"].clip(upper=15000), bins=50, color=PALETTE[1], edgecolor="white")
    ax.axvline(res["kpis"]["median_distance_km"], color=PALETTE[3], linestyle="--")
    ax.set_title("Route length distribution")
    ax.set_xlabel("Great-circle distance (km)"); ax.set_ylabel("Routes")
    fig.tight_layout(); fig.savefig(f"{chart_dir}/distance_distribution.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(5.5, 4))
    ends = res["ends"]
    cum = ends.cumsum() / ends.sum() * 100
    ax.plot(range(1, len(cum) + 1), cum.values, color=PALETTE[0], linewidth=1.8)
    ax.axhline(50, color=PALETTE[3], linestyle="--", linewidth=1)
    ax.set_xscale("log")
    ax.set_title("How concentrated the network is")
    ax.set_xlabel("Airports ranked by connections (log scale)")
    ax.set_ylabel("Cumulative % of route ends")
    fig.tight_layout(); fig.savefig(f"{chart_dir}/hub_concentration.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    c = res["top_countries"].iloc[::-1]
    ax.barh(c["src_country"], c["domestic_share"] * 100, color=PALETTE[1])
    ax.set_title("Domestic share of routes, busiest countries")
    ax.set_xlabel("% of routes that stay inside the country")
    fig.tight_layout(); fig.savefig(f"{chart_dir}/domestic_share.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(5.5, 4))
    r = res["region"]
    ax.barh(r["region"].iloc[::-1], r["route_ends"].iloc[::-1], color=PALETTE[2])
    ax.set_title("Route ends by world region")
    ax.set_xlabel("Route ends")
    fig.tight_layout(); fig.savefig(f"{chart_dir}/region_split.png"); plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default="data")
    ap.add_argument("--out-dir", default="outputs")
    ap.add_argument("--chart-dir", default="charts")
    args = ap.parse_args()
    routes, airports, airlines = load(args.data_dir)
    print(f"{len(routes):,} routes, {airports.shape[0]:,} airports, {airlines.shape[0]:,} airlines")
    res = analyse(routes, airports, airlines, args.out_dir)
    charts(res, args.chart_dir)
    print(json.dumps(res["kpis"], indent=2))
    print(res["top_airports"].head(10)[["label", "route_ends"]].to_string(index=False))
    print(res["top_airlines"].head(10)[["name", "routes"]].to_string(index=False))


if __name__ == "__main__":
    main()
