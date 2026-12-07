"""Load World Bank countries and indicator values into the WorldBank database.

Run on the SQL server as a Windows admin:  python load_worldbank.py
Needs: python -m pip install requests pyodbc
Reruns are safe: rows are updated or inserted, never duplicated.
"""
import logging
import time

import pyodbc
import requests

API = "https://api.worldbank.org/v2"
INDICATORS = ["NY.GDP.MKTP.CD", "SP.POP.TOTL"]
YEARS = "2000:2025"
CONN = ("DRIVER={ODBC Driver 18 for SQL Server};SERVER=localhost;DATABASE=WorldBank;"
        "Trusted_Connection=yes;TrustServerCertificate=yes")

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                    handlers=[logging.StreamHandler(), logging.FileHandler("ingestion.log")])


def fetch(path, **params):
    """Return every record from a paginated API endpoint, retrying failures."""
    rows, page = [], 1
    while True:
        for attempt in range(1, 5):
            try:
                r = requests.get(f"{API}/{path}", timeout=60,
                                 params={**params, "format": "json", "per_page": 1000, "page": page})
                r.raise_for_status()
                meta, data = r.json()
                break
            except (requests.RequestException, ValueError) as exc:
                if attempt == 4:
                    raise
                logging.warning("%s page %s failed (%s), retrying", path, page, exc)
                time.sleep(2 ** attempt)
        rows.extend(data or [])
        if page >= int(meta["pages"]):
            return rows
        page += 1


def upsert(cur, table, keys, cols, row):
    values = dict(zip(keys + cols, row))
    where = " AND ".join(f"{k} = ?" for k in keys)
    cur.execute(f"UPDATE {table} SET {', '.join(f'{c} = ?' for c in cols)} WHERE {where}",
                [values[c] for c in cols] + [values[k] for k in keys])
    if cur.rowcount == 0:
        names = keys + cols
        cur.execute(f"INSERT INTO {table} ({', '.join(names)}) VALUES ({', '.join('?' * len(names))})",
                    list(row))


def main():
    # Aggregates ("World", "South Asia", ...) have region id NA and are excluded.
    countries = {c["id"]: c for c in fetch("country") if c["region"]["id"] != "NA"}
    with pyodbc.connect(CONN, autocommit=False) as cn:
        cur = cn.cursor()
        for iso3, c in countries.items():
            upsert(cur, "wb.country", ["iso3"],
                   ["iso2", "country_name", "region", "income_level", "capital_city"],
                   (iso3, c["iso2Code"], c["name"].strip(), c["region"]["value"].strip(),
                    c["incomeLevel"]["value"].strip(), c["capitalCity"].strip() or None))
        logging.info("countries loaded: %s", len(countries))
        for code in INDICATORS:
            meta = fetch(f"indicator/{code}")[0]
            upsert(cur, "wb.indicator", ["indicator_code"], ["indicator_name"], (code, meta["name"]))
            loaded = skipped = 0
            for v in fetch(f"country/all/indicator/{code}", date=YEARS):
                if v["countryiso3code"] not in countries or v["value"] is None:
                    skipped += 1
                    continue
                upsert(cur, "wb.indicator_value", ["iso3", "indicator_code", "data_year"], ["value"],
                       (v["countryiso3code"], code, int(v["date"]), float(v["value"])))
                loaded += 1
            logging.info("%s: loaded %s, skipped %s (aggregate or missing)", code, loaded, skipped)
        cn.commit()
        for table in ("wb.country", "wb.indicator", "wb.indicator_value"):
            logging.info("%s rows: %s", table, cur.execute(f"SELECT COUNT(*) FROM {table}").fetchval())


if __name__ == "__main__":
    main()
