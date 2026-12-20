# Global Travel Network Analysis: routes, airports and airlines

An analysis of the world airline route network, written to answer the questions
a travel business asks before it decides where to sell: which airports and
airlines matter, how concentrated the network is, how much of it is short-haul,
and where the demand sits by region.

**Dataset:** [OpenFlights route, airport and airline tables](https://openflights.org/data.html)
**Licence:** Open Database License (ODbL) 1.0 - attribution and share-alike
**Snapshot:** the OpenFlights tables are a public snapshot of the route network
and are no longer updated. Treat the figures as the network as recorded in that
snapshot, not as today's schedule.

This is an analysis of a public dataset. It is not the booking data of any
company, and the figures describe that dataset, not any employer's results.

![Travel network dashboard](dashboard/travel_network_dashboard.png)

## The questions

1. How big is the network, and how concentrated are its hubs?
2. Which airports and which airlines operate the widest networks?
3. How far does a typical route fly, and what share is long-haul?
4. How much of the network is domestic versus international?
5. Where are the route ends concentrated by region?

## What the data says

| Headline | Value |
| --- | --- |
| Routes analysed | **66,770** |
| Airports served | **3,214** |
| Airlines | **546** |
| Countries in the airport table | **237** |
| Median route length | **1,199 km** |
| Domestic routes | **48%** |
| Routes longer than 4,000 km | **10%** |
| Ten busiest airports' share of route ends | **8.1%** |

- **Atlanta is the best-connected airport in the data** with 1,826 route ends,
  ahead of Chicago O'Hare (1,108), Beijing Capital (1,061), London Heathrow
  (1,047) and Paris Charles de Gaulle (1,041).
- **The network is broad, not hub-locked.** The ten busiest airports carry only
  8.1% of all route ends, and it takes 148 airports to reach half of them. A
  travel business cannot win by covering only the top ten.
- **Short-haul is the volume business.** The median route is 1,199 km, 60% of
  routes are under 1,500 km, and only one route in ten runs past 4,000 km.
- **Almost half of all routes are domestic** (48%). Domestic share is highest in
  the large single-market countries: China 85%, Brazil 86%, the United States
  81%, against the United Kingdom at 12% and Germany at 9%, which are built for
  international traffic.
- **Low-cost carriers dominate route counts.** Ryanair operates the most routes
  (2,484), followed by American Airlines (2,352), United (2,178), Delta (1,981)
  and US Airways (1,960); easyJet and Southwest also sit in the top ten.
- **Route ends by region** are almost even across Asia (40,476), the Americas
  (40,212) and Europe (39,874), with Africa (6,143) and Oceania far behind.

## Charts

| File | What it shows |
| --- | --- |
| `charts/top_airports.png` | Busiest airports by connections |
| `charts/top_airlines.png` | Airlines with the widest networks |
| `charts/distance_distribution.png` | Route length distribution |
| `charts/hub_concentration.png` | Cumulative share of route ends by airport rank |
| `charts/domestic_share.png` | Domestic share for the busiest countries |
| `charts/region_split.png` | Route ends by region |
| `dashboard/travel_network_dashboard.png` | One-page dashboard with KPIs and six charts |

## Method

1. **Load** the three pipe-delimited OpenFlights tables and drop airports that
   are not of type `airport` (closed airports, rail stations, heliports).
2. **Clean:** drop routes whose airport IDs are missing or not in the airport
   table, drop self-loops, and join airport country and coordinates onto both
   ends of every route.
3. **Derive:** great-circle distance per route, domestic flag (same country on
   both ends), and a regional grouping from the airport timezone region.
4. **Analyse:** route ends per airport (each route counted once at each end,
   which is how a traveller experiences a hub), routes per airline, distance
   bands, domestic share per country, and the cumulative concentration curve.
5. **Present:** one PNG per question plus a dashboard page.

## Run it

```bash
pip install -r requirements.txt
python prepare_data.py     # refreshes data/*.dat from the OpenFlights repository
python analysis.py         # writes outputs/*.csv, outputs/kpis.json and charts/*.png
python make_dashboard.py   # writes dashboard/travel_network_dashboard.png
```

## Files

```
prepare_data.py     download the public tables
analysis.py         cleaning, metrics, result tables, charts
make_dashboard.py   one-page dashboard renderer
data/               the three OpenFlights tables (small, committed for reproducibility)
outputs/            tidy result tables and kpis.json
charts/             one PNG per chart
dashboard/          the dashboard page
```

## Credit

Data: OpenFlights airport, airline and route databases, published under the Open
Database License (ODbL) 1.0. All code, charts and wording in this repository are
original work written for this project.

Author: Mohamed Abdelmjeed
