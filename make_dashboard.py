"""Render the one-page travel dashboard PNG from outputs/ written by analysis.py."""
from __future__ import annotations

import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Rectangle

NAVY, BLUE, LIGHT, ORANGE, GREY = "#1f3864", "#2e75b6", "#8faadc", "#c55a11", "#595959"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "axes.edgecolor": "#c9c9c9",
    "axes.labelcolor": "#404040", "axes.labelsize": 8.5, "axes.titlesize": 10,
    "axes.titleweight": "bold", "axes.titlecolor": NAVY, "axes.titlepad": 6,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": "#ececec", "grid.linewidth": 0.8, "xtick.color": "#595959",
    "ytick.color": "#595959", "xtick.labelsize": 8, "ytick.labelsize": 8,
})

OUT = "outputs"
k = json.load(open(f"{OUT}/kpis.json"))
airports = pd.read_csv(f"{OUT}/top_airports.csv")
airlines = pd.read_csv(f"{OUT}/top_airlines.csv")
countries = pd.read_csv(f"{OUT}/country_domestic_share.csv")
region = pd.read_csv(f"{OUT}/region_split.csv")
bands = pd.read_csv(f"{OUT}/distance_bands.csv")
conc = pd.read_csv(f"{OUT}/hub_concentration.csv")

fig = plt.figure(figsize=(17, 10.5), dpi=150)
fig.patch.set_facecolor("white")
fig.add_artist(Rectangle((0, 0.902), 1, 0.098, transform=fig.transFigure,
                         facecolor=NAVY, edgecolor="none"))
fig.text(0.028, 0.955, "GLOBAL TRAVEL NETWORK PERFORMANCE", color="white", fontsize=23,
         fontweight="bold", va="center")
fig.text(0.028, 0.921, "Airline routes, airports and carriers worldwide   |   "
         "public dataset: OpenFlights (ODbL 1.0)", color="#c9d6ea", fontsize=10.5, va="center")
fig.text(0.972, 0.938, "Data analysis portfolio project", color="#c9d6ea", fontsize=10,
         ha="right", va="center")

cards = [
    ("Routes analysed", f"{k['routes']:,}"),
    ("Airports served", f"{k['airports_served']:,}"),
    ("Airlines", f"{k['airlines']:,}"),
    ("Median route", f"{k['median_distance_km']:,.0f} km"),
    ("Domestic routes", f"{k['domestic_share']*100:.0f}%"),
]
left, width, gap = 0.028, 0.18, 0.009
for i, (label, value) in enumerate(cards):
    x = left + i * (width + gap)
    fig.add_artist(Rectangle((x, 0.782), width, 0.09, transform=fig.transFigure,
                             facecolor="#f2f6fb", edgecolor="#d7e2f0"))
    fig.text(x + 0.012, 0.853, label.upper(), color=GREY, fontsize=8.2, va="center")
    fig.text(x + 0.012, 0.807, value, color=NAVY, fontsize=16.5, fontweight="bold", va="center")

gs = fig.add_gridspec(4, 2, left=0.132, right=0.678, top=0.755, bottom=0.075,
                      height_ratios=[1.15, 1, 1, 0.85], hspace=0.85, wspace=0.46)

ax = fig.add_subplot(gs[0, :])
t = airports.head(12)
ax.bar(t["label"], t["route_ends"], color=BLUE)
ax.set_title("The busiest airports: Atlanta leads, then Chicago and Beijing")
ax.set_ylabel("Route ends")
ax.tick_params(axis="x", rotation=32, labelsize=7.6)

ax = fig.add_subplot(gs[1, 0])
a = airlines.head(8).iloc[::-1]
ax.barh([n[:19] for n in a["name"]], a["routes"], color=ORANGE)
ax.set_title("Airlines with the widest route networks")
ax.set_xlabel("Routes operated")

ax = fig.add_subplot(gs[1, 1])
ax.bar(bands["band"], bands["routes"], color=LIGHT, edgecolor=BLUE, linewidth=0.5)
ax.set_title("Route length mix")
ax.set_ylabel("Routes")
ax.tick_params(axis="x", rotation=25, labelsize=7.4)

ax = fig.add_subplot(gs[2, 0])
cum = conc["route_ends"].cumsum() / conc["route_ends"].sum() * 100
ax.plot(range(1, len(cum) + 1), cum.values, color=NAVY, linewidth=2)
ax.axhline(50, color=ORANGE, linestyle="--", linewidth=1.2)
ax.set_xscale("log")
ax.set_title("Network concentration: 148 airports carry half of all traffic")
ax.set_xlabel("Airports ranked by connections (log scale)")
ax.set_ylabel("Cumulative % of route ends")

ax = fig.add_subplot(gs[2, 1])
c = countries.sort_values("routes", ascending=False).head(8).iloc[::-1]
ax.barh(c["src_country"], c["domestic_share"] * 100, color=BLUE)
ax.set_title("Domestic share of routes, busiest countries")
ax.set_xlabel("% of routes staying inside the country")
ax.set_xlim(0, 105)

ax = fig.add_subplot(gs[3, :])
r = region.sort_values("route_ends", ascending=False).head(7)
ax.bar(r["region"], r["route_ends"], color=BLUE)
ax.set_title("Where the route ends are: region split (airport timezone region)")
ax.set_ylabel("Route ends")

fig.add_artist(Rectangle((0.712, 0.075), 0.26, 0.68, transform=fig.transFigure,
                         facecolor="#f7f9fc", edgecolor="#dbe4f0"))
fig.text(0.727, 0.727, "WHAT THE NUMBERS SAY", color=NAVY, fontsize=11.5,
         fontweight="bold", va="center")
notes = [
    ("1,826 route ends",
     "Atlanta is the single best\nconnected airport in the dataset,\n"
     "ahead of Chicago O'Hare and\nBeijing Capital."),
    ("8% in ten airports",
     "The ten busiest airports hold only\n8% of all route ends, so demand\n"
     "is spread across thousands of\nsecondary airports."),
    ("48% domestic",
     "Almost half of all routes stay\ninside one country: short-haul\n"
     "and regional travel is the\nvolume business."),
    ("10% long haul",
     "Only one route in ten runs past\n4,000 km, which is where the\n"
     "highest ticket values sit."),
    ("Ryanair 2,484",
     "Low-cost carriers dominate route\ncounts: Ryanair, easyJet and\n"
     "Southwest all sit in the top ten\nby number of routes."),
]
y = 0.685
for head, text in notes:
    fig.text(0.727, y, head, color=ORANGE, fontsize=10, fontweight="bold", va="top")
    fig.text(0.727, y - 0.028, text, color="#333333", fontsize=8.6, va="top", linespacing=1.45)
    y -= 0.128

fig.text(0.028, 0.028, "Source: OpenFlights route, airport and airline tables (ODbL 1.0), a public "
         "snapshot of the world route network. Code, charts and wording are original. Figures "
         "describe public data, not any employer's booking results.", color=GREY, fontsize=8)

fig.savefig("dashboard/travel_network_dashboard.png", facecolor="white")
print("saved dashboard/travel_network_dashboard.png")
