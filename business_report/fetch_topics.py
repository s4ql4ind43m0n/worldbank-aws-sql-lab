"""Save World Bank regional figures for the trade, health and digital pages."""
import csv, json, time, urllib.request

CODES = {"exports": "NE.EXP.GNFS.ZS", "imports": "NE.IMP.GNFS.ZS", "life": "SP.DYN.LE00.IN",
         "health": "SH.XPD.CHEX.GD.ZS", "internet": "IT.NET.USER.ZS", "electricity": "EG.ELC.ACCS.ZS"}
REGIONS = "NAC;EAS;ECS;LCN;MEA;SAS;SSF"

with open("business_report/topics.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["measure", "indicator", "region", "year", "value"])
    for name, code in CODES.items():
        url = f"https://api.worldbank.org/v2/country/{REGIONS}/indicator/{code}?format=json&date=2010:2025&per_page=500"
        for attempt in range(5):
            try:
                with urllib.request.urlopen(url, timeout=90) as r:
                    data = json.load(r)[1]
                break
            except OSError:
                if attempt == 4:
                    raise
                time.sleep(5)
        got = [d for d in data if d["value"] is not None]
        for d in sorted(got, key=lambda d: (d["country"]["value"], d["date"])):
            w.writerow([name, code, d["country"]["value"], d["date"], d["value"]])
        years = sorted({d["date"] for d in got if sum(x["date"] == d["date"] for x in got) == 7})
        print(name, len(got), "full years", years[:1], years[-1:], sorted({d["country"]["value"] for d in got}))
