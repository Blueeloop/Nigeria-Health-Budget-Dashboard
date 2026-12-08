"""Fetch public health-financing data from the World Bank WDI API.

WHO GHED indicators are republished by the World Bank (WDI) and fetched here
through the stable WDI API. Raw responses are cached in data/raw/ as JSON so the
build step is reproducible and does not depend on the network.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

BASE = "https://api.worldbank.org/v2"
COUNTRIES = ["NGA", "GHA", "KEN", "ZAF", "EGY", "IND", "VNM", "SEN", "CIV"]

# WHO GHED (via WDI) health-financing indicators.
HEALTH_INDICATORS = {
    "SH.XPD.OOPC.CH.ZS": "Out-of-pocket health spending (% of current health expenditure)",
    "SH.XPD.GHED.CH.ZS": "Domestic general government health spending (% of current health expenditure)",
    "SH.XPD.CHEX.GD.ZS": "Current health expenditure (% of GDP)",
    "SH.XPD.CHEX.PC.CD": "Current health expenditure per capita (current US$)",
}

MACRO_INDICATORS = {
    "FP.CPI.TOTL": "Consumer price index (2010 = 100) - deflator",
    "SP.POP.TOTL": "Population, total",
}


def get_json(url: str, tries: int = 4, pause: float = 2.0) -> list:
    last_err = None
    for attempt in range(tries):
        try:
            resp = requests.get(url, timeout=45)
            resp.raise_for_status()
            payload = resp.json()
            if isinstance(payload, list) and len(payload) >= 1:
                return payload
            last_err = ValueError(f"Unexpected payload: {str(payload)[:120]}")
        except Exception as exc:  # noqa: BLE001
            last_err = exc
            time.sleep(pause * (attempt + 1))
    raise RuntimeError(f"Failed to fetch {url}: {last_err}")


def wdi_url(indicator: str, countries: list[str], date_range: str) -> str:
    codes = ";".join(countries)
    return (
        f"{BASE}/country/{codes}/indicator/{indicator}"
        f"?format=json&per_page=1000&date={date_range}"
    )


def fetch(indicator: str, countries: list[str], date_range: str, scope: str) -> list:
    url = wdi_url(indicator, countries, date_range)
    payload = get_json(url)
    RAW.mkdir(parents=True, exist_ok=True)
    out = RAW / f"wdi_{indicator}_{scope}.json"
    out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    rows = payload[1] if len(payload) > 1 else []
    n = sum(1 for r in rows if r.get("value") is not None)
    print(f"  {indicator} [{scope}] -> {len(rows)} rows, {n} non-null")
    return payload


def main() -> None:
    print("Fetching WHO-GHED health-financing indicators (via WDI)...")
    for ind in HEALTH_INDICATORS:
        fetch(ind, COUNTRIES, "2015:2024", "peers")

    print("Fetching Nigeria macro indicators (deflator, population)...")
    for ind in MACRO_INDICATORS:
        fetch(ind, ["NGA"], "2015:2025", "NGA")

    print("Done. Raw JSON cached in data/raw/.")


if __name__ == "__main__":
    main()
