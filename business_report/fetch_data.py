"""Save the public World Bank figures used by the business report (same API and indicators as the loader)."""
import csv, json, urllib.request

API = "https://api.worldbank.org/v2"


def get(url):
    with urllib.request.urlopen(url, timeout=90) as r:
        return json.load(r)[1]


countries = {c["id"]: c for c in get(f"{API}/country?format=json&per_page=400") if c["region"]["id"] != "NA"}
values = {}
for code, col in (("NY.GDP.MKTP.CD", "gdp"), ("SP.POP.TOTL", "pop")):
    for r in get(f"{API}/country/all/indicator/{code}?format=json&date=2010:2025&per_page=20000"):
        iso = r["countryiso3code"]
        if iso in countries and r["value"] is not None:
            values.setdefault((iso, int(r["date"])), {})[col] = r["value"]
with open("business_report/data.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["iso3", "country", "region", "year", "gdp_usd", "population"])
    for (iso, year), v in sorted(values.items()):
        c = countries[iso]
        w.writerow([iso, c["name"], c["region"]["value"].strip(), year, v.get("gdp", ""), v.get("pop", "")])
print(len(countries), "countries,", len(values), "country-years")
