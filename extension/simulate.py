"""Simulate three extra fact tables and draw concept dashboards. Standard library only.

Every number is SYNTHETIC. It is not World Bank data and has not been loaded into any server.
Run from the repository root:  python3 extension/simulate.py
"""
import csv
import random
from pathlib import Path

SEED = 42
YEARS = range(2010, 2026)
REGIONS = ["North America", "East Asia & Pacific", "Europe & Central Asia", "Latin America & Caribbean",
           "Middle East group", "South Asia", "Sub-Saharan Africa"]
# measure: (start value per region, yearly change per region, noise)
FACTS = {
    "fact_trade": {
        "exports_pct_gdp": ([12, 30, 40, 22, 38, 18, 26], [0.0, -0.2, 0.4, 0.2, 0.1, 0.2, -0.1], 1.2),
        "imports_pct_gdp": ([16, 28, 38, 23, 32, 24, 30], [-0.1, -0.2, 0.3, 0.2, 0.2, 0.1, -0.1], 1.2),
    },
    "fact_health": {
        "life_expectancy_years": ([78.5, 74, 76, 74, 71, 66, 57], [0.05, 0.22, 0.12, 0.10, 0.18, 0.35, 0.40], 0.25),
        "health_spend_pct_gdp": ([16, 6, 9, 7.5, 5, 3.4, 5.2], [0.08, 0.07, 0.03, 0.06, 0.04, 0.03, -0.01], 0.2),
    },
    "fact_digital": {
        "internet_users_pct": ([74, 36, 58, 35, 28, 8, 7], [1.4, 2.9, 2.0, 2.8, 3.1, 3.0, 2.1], 1.0),
        "electricity_access_pct": ([100, 95, 99.5, 94, 91, 74, 33], [0, 0.32, 0.03, 0.3, 0.35, 1.5, 1.3], 0.3),
    },
}


def simulate():
    rng = random.Random(SEED)
    out = {}
    for table, measures in FACTS.items():
        rows = []
        for r, region in enumerate(REGIONS):
            for year in YEARS:
                row = {"region": region, "data_year": year}
                for name, (start, step, noise) in measures.items():
                    v = start[r] + step[r] * (year - 2010) + rng.gauss(0, noise)
                    if name.endswith(("_users_pct", "_access_pct")):
                        v = min(v, 100)
                    row[name] = round(v, 2)
                row["is_simulated"] = 1
                rows.append(row)
        out[table] = rows
        with open(f"extension/data/{table}.csv", "w", newline="") as f:
            w = csv.DictWriter(f, rows[0])
            w.writeheader()
            w.writerows(rows)
    return out


COLOURS = ["#2a78d6", "#0f766e", "#6d28d9", "#b45309", "#be123c", "#15803d", "#475569"]


def t(x, y, s, size=13, fill="#1f2328", weight=400, anchor="start"):
    s = s.replace("&", "&amp;")
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">{s}</text>'


def box(x, y, w, h):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#fff" stroke="#d0d7de"/>'


def dashboard(file, title, rows, cards, trend, bar):
    latest = {r["region"]: r for r in rows if r["data_year"] == 2025}
    first = {r["region"]: r for r in rows if r["data_year"] == 2010}
    avg = lambda d, m: sum(v[m] for v in d.values()) / len(d)
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="720" viewBox="0 0 1200 720" font-family="Segoe UI, Helvetica, Arial, sans-serif">',
         f'<title>{title} (concept, simulated data)</title><rect width="1200" height="720" fill="#f3f4f6"/>',
         t(30, 46, title, 24, weight=700), t(30, 70, "Concept dashboard · year 2025 · simple average of seven regions", 13, "#57606a"),
         '<rect x="930" y="26" width="240" height="34" rx="17" fill="#fef3c7" stroke="#b45309"/>',
         t(1050, 48, "SIMULATED DATA", 14, "#92400e", 700, "middle")]
    for i, (label, measure, unit) in enumerate(cards):
        x = 30 + i * 288
        now, was = avg(latest, measure), avg(first, measure)
        o += [box(x, 92, 276, 108), t(x + 18, 122, label, 13, "#57606a"),
              t(x + 18, 164, f"{now:.1f}{unit}", 32, weight=700),
              t(x + 18, 188, f"{now - was:+.1f} since 2010", 12, "#57606a")]
    # trend lines
    measure, label = trend
    vals = [r[measure] for r in rows]
    lo, hi = min(vals), max(vals)
    px = lambda y: 80 + (y - 2010) * 40
    py = lambda v: 600 - (v - lo) / (hi - lo) * 330
    o += [box(30, 216, 700, 484), t(50, 246, label, 15, weight=600)]
    for k in range(5):
        v = lo + (hi - lo) * k / 4
        o += [f'<path d="M80 {py(v):.1f}H680" stroke="#eaeef2"/>', t(70, round(py(v) + 4, 1), f"{v:.0f}", 11, "#8c959f", anchor="end")]
    for y in (2010, 2015, 2020, 2025):
        o.append(t(px(y), 622, str(y), 11, "#8c959f", anchor="middle"))
    for i, region in enumerate(REGIONS):
        pts = " ".join(f"{px(r['data_year'])},{py(r[measure]):.1f}" for r in rows if r["region"] == region)
        o.append(f'<polyline points="{pts}" fill="none" stroke="{COLOURS[i]}" stroke-width="2.2"/>')
        lx, ly = 50 + (i % 4) * 170, 654 + (i // 4) * 22
        o += [f'<rect x="{lx}" y="{ly - 9}" width="10" height="10" rx="2" fill="{COLOURS[i]}"/>', t(lx + 16, ly, region, 11)]
    # bars
    measure, label = bar
    o += [box(746, 216, 424, 484), t(766, 246, label, 15, weight=600)]
    top = max(v[measure] for v in latest.values())
    for i, (region, r) in enumerate(sorted(latest.items(), key=lambda kv: -kv[1][measure])):
        y = 276 + i * 58
        o += [t(766, y, region, 12), f'<rect x="766" y="{y + 8}" width="{r[measure] / top * 320:.1f}" height="18" rx="4" fill="{COLOURS[REGIONS.index(region)]}"/>',
              t(1150, y + 22, f"{r[measure]:.1f}", 12, "#57606a", anchor="end")]
    o.append("</svg>")
    Path(f"docs/concept/{file}.svg").write_text("".join(o))


def main():
    d = simulate()
    dashboard("trade", "Trade openness", d["fact_trade"],
              [("Exports, % of GDP", "exports_pct_gdp", "%"), ("Imports, % of GDP", "imports_pct_gdp", "%")],
              ("exports_pct_gdp", "Exports, % of GDP, 2010-2025"), ("imports_pct_gdp", "Imports, % of GDP, 2025"))
    dashboard("health", "Health outcomes and spending", d["fact_health"],
              [("Life expectancy, years", "life_expectancy_years", ""), ("Health spending, % of GDP", "health_spend_pct_gdp", "%")],
              ("life_expectancy_years", "Life expectancy, 2010-2025"), ("health_spend_pct_gdp", "Health spending, % of GDP, 2025"))
    dashboard("digital", "Digital and energy access", d["fact_digital"],
              [("Internet users, % of people", "internet_users_pct", "%"), ("Electricity access, % of people", "electricity_access_pct", "%")],
              ("internet_users_pct", "Internet users, % of people, 2010-2025"), ("electricity_access_pct", "Electricity access, %, 2025"))
    print({k: len(v) for k, v in d.items()})


if __name__ == "__main__":
    main()
