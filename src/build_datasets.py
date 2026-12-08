"""Build the cleaned datasets that power the dashboard and figures.

Inputs
------
data/reference/*.csv   Curated federal and state budget tables transcribed from
                       BudgIT (2026), Budget Office of the Federation (via The
                       Guardian) and the Hon. Minister of Health.
data/raw/*.json        WDI API responses cached by src/fetch_data.py.

Outputs
-------
data/processed/*.csv   Analysis-ready tables.
outputs/summary.json   Headline numbers used in the README and memo.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "data" / "reference"
PROC = ROOT / "data" / "processed"
RAW = ROOT / "data" / "raw"
OUT = ROOT / "outputs"

HEALTH_INDICATORS = {
    "SH.XPD.OOPC.CH.ZS": "oop_share_pct",
    "SH.XPD.GHED.CH.ZS": "govt_share_pct",
    "SH.XPD.CHEX.GD.ZS": "che_gdp_pct",
    "SH.XPD.CHEX.PC.CD": "che_pc_usd",
}

PEER_NAMES = {
    "NGA": "Nigeria",
    "GHA": "Ghana",
    "KEN": "Kenya",
    "ZAF": "South Africa",
    "EGY": "Egypt",
    "IND": "India",
    "VNM": "Vietnam",
    "SEN": "Senegal",
    "CIV": "Cote d'Ivoire",
}


def load_wdi(indicator: str, scope: str) -> pd.DataFrame:
    path = RAW / f"wdi_{indicator}_{scope}.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    rows = payload[1] if len(payload) > 1 else []
    records = [
        {
            "iso3": r["countryiso3code"],
            "country": r["country"]["value"],
            "year": int(r["date"]),
            "value": r["value"],
        }
        for r in rows
        if r.get("value") is not None
    ]
    df = pd.DataFrame.from_records(records)
    if df.empty:
        raise SystemExit(f"No data for {indicator} ({path.name})")
    return df


def build_federal_real() -> pd.DataFrame:
    fed = pd.read_csv(REF / "federal_health_budget.csv")
    cpi = load_wdi("FP.CPI.TOTL", "NGA")[["year", "value"]].rename(columns={"value": "cpi"})
    pop = load_wdi("SP.POP.TOTL", "NGA")[["year", "value"]].rename(
        columns={"value": "population"}
    )
    m = fed.merge(cpi, on="year", how="left").merge(pop, on="year", how="left")

    base_cpi = float(m.loc[m["year"] == 2024, "cpi"].iloc[0])
    last = m.loc[m["year"] == 2025].iloc[0]

    m["deflator_proxy"] = False
    for col in ("cpi", "population"):
        missing = m[col].isna()
        if missing.any():
            m.loc[missing, col] = last[col]
            m.loc[missing, "deflator_proxy"] = True

    m["real_health_bn_2024"] = m["health_budget_bn"] * base_cpi / m["cpi"]
    m["real_total_bn_2024"] = m["total_budget_bn"] * base_cpi / m["cpi"]
    m["abuja_gap_pp"] = 15.0 - m["health_share_pct"]
    m["health_per_capita_ngn"] = m["health_budget_bn"] * 1e9 / m["population"]
    m["real_health_per_capita_2024"] = m["real_health_bn_2024"] * 1e9 / m["population"]

    m = m.sort_values("year").reset_index(drop=True)
    m["real_growth_pct"] = m["real_health_bn_2024"].pct_change() * 100.0

    m.to_csv(PROC / "federal_budget_real.csv", index=False)
    return m


def build_states_2025() -> pd.DataFrame:
    df = pd.read_csv(REF / "state_health_2025.csv")
    df["performance_pct"] = df["health_expenditure_bn"] / df["health_budget_bn"] * 100.0
    df["health_share_pct"] = df["health_budget_bn"] / df["total_budget_bn"] * 100.0
    df["perf_vs_reported"] = df["performance_pct"] - df["reported_performance_pct"]
    df["share_vs_reported"] = df["health_share_pct"] - df["reported_health_share_pct"]

    max_perf = df["perf_vs_reported"].abs().max()
    max_share = df["share_vs_reported"].abs().max()
    assert max_perf < 0.02, f"Performance mismatch {max_perf:.3f} pp"
    assert max_share < 0.01, f"Share mismatch {max_share:.3f} pp"

    df = df.sort_values("performance_pct", ascending=False).reset_index(drop=True)
    df.to_csv(PROC / "state_health_2025_clean.csv", index=False)
    return df


def build_states_2026() -> pd.DataFrame:
    df = pd.read_csv(REF / "state_health_2026.csv")
    df["health_share_2026_pct"] = (
        df["health_budget_2026_bn"] / df["total_budget_2026_bn"] * 100.0
    )
    max_share = (df["health_share_2026_pct"] - df["reported_health_share_pct"]).abs().max()
    assert max_share < 0.01, f"2026 share mismatch {max_share:.3f} pp"
    df = df.sort_values("health_share_2026_pct", ascending=False).reset_index(drop=True)
    df.to_csv(PROC / "state_health_2026_clean.csv", index=False)
    return df


def build_state_compare(s25: pd.DataFrame, s26: pd.DataFrame) -> pd.DataFrame:
    a = s25[["state", "health_share_pct", "performance_pct", "health_expenditure_bn"]].rename(
        columns={
            "health_share_pct": "share_2025",
            "performance_pct": "performance_2025",
            "health_expenditure_bn": "expenditure_2025_bn",
        }
    )
    b = s26[["state", "health_budget_2026_bn", "health_share_2026_pct"]].rename(
        columns={"health_share_2026_pct": "share_2026"}
    )
    m = a.merge(b, on="state", how="inner")
    m["share_change_pp"] = m["share_2026"] - m["share_2025"]
    m = m.sort_values("share_2026", ascending=False).reset_index(drop=True)
    m.to_csv(PROC / "state_share_compare.csv", index=False)
    return m


def build_capital() -> pd.DataFrame:
    cap = pd.read_csv(REF / "federal_capital_utilisation.csv")
    computed = cap["released_bn"] / cap["allocated_bn"] * 100.0
    cap["release_rate_pct"] = cap["release_rate_pct"].fillna(computed)
    cap["utilisation_rate_pct"] = cap["utilisation_rate_pct"].fillna(
        cap["utilised_bn"] / cap["allocated_bn"] * 100.0
    )
    cap.to_csv(PROC / "capital_utilisation_clean.csv", index=False)

    rows = []
    for _, r in cap.dropna(subset=["utilised_bn"]).iterrows():
        rows.append({"year": int(r["year"]), "stage": "Allocated", "amount_bn": r["allocated_bn"]})
        rows.append({"year": int(r["year"]), "stage": "Released", "amount_bn": r["released_bn"]})
        rows.append({"year": int(r["year"]), "stage": "Utilised", "amount_bn": r["utilised_bn"]})
    funnel = pd.DataFrame(rows)
    funnel.to_csv(PROC / "capital_funnel_long.csv", index=False)
    return cap


def build_ghed() -> pd.DataFrame:
    records = []
    for ind, short in HEALTH_INDICATORS.items():
        df = load_wdi(ind, "peers")
        last = df.sort_values("year").groupby("iso3").tail(1)
        for _, r in last.iterrows():
            records.append(
                {
                    "iso3": r["iso3"],
                    "country": PEER_NAMES.get(r["iso3"], r["country"]),
                    "year": int(r["year"]),
                    "indicator": short,
                    "value": float(r["value"]),
                }
            )
    long = pd.DataFrame(records)
    wide = long.pivot_table(
        index=["iso3", "country"], columns="indicator", values="value"
    ).reset_index()
    latest = long.groupby("iso3")["year"].max().rename("latest_year")
    wide = wide.merge(latest, on="iso3")
    wide["is_nigeria"] = wide["iso3"] == "NGA"
    wide = wide.sort_values("oop_share_pct", ascending=False).reset_index(drop=True)
    wide.to_csv(PROC / "ghed_benchmark.csv", index=False)
    return wide


def main() -> None:
    PROC.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)

    fed = build_federal_real()
    s25 = build_states_2025()
    s26 = build_states_2026()
    cmp = build_state_compare(s25, s26)
    cap = build_capital()
    ghed = build_ghed()

    r25 = fed[fed["year"] == 2025].iloc[0]
    r26 = fed[fed["year"] == 2026].iloc[0]
    row25 = cap[cap["year"] == 2025].iloc[0]
    nga = ghed[ghed["iso3"] == "NGA"].iloc[0]
    peer_median = ghed.loc[ghed["iso3"] != "NGA", "oop_share_pct"].median()

    ranked = s25.sort_values("performance_pct")
    summary = {
        "federal": {
            "year": 2025,
            "health_allocation_bn": round(float(r25["health_budget_bn"]), 2),
            "total_budget_bn": round(float(r25["total_budget_bn"]), 2),
            "health_share_pct": round(float(r25["health_share_pct"]), 2),
            "abuja_gap_pp": round(float(r25["abuja_gap_pp"]), 2),
            "real_allocation_bn_2024": round(float(r25["real_health_bn_2024"]), 2),
            "real_growth_pct": round(float(r25["real_growth_pct"]), 2),
            "per_capita_ngn": round(float(r25["health_per_capita_ngn"]), 0),
            "real_per_capita_2024": round(float(r25["real_health_per_capita_2024"]), 0),
            "proposed_2026_bn": round(float(r26["health_budget_bn"]), 2),
            "proposed_2026_share_pct": round(float(r26["health_share_pct"]), 2),
            "real_2026_bn_2024prices": round(float(r26["real_health_bn_2024"]), 2),
            "real_2026_vs_2025_pct": round(
                float((r26["real_health_bn_2024"] / r25["real_health_bn_2024"] - 1) * 100), 2
            ),
        },
        "capital_2025": {
            "allocated_bn": round(float(row25["allocated_bn"]), 3),
            "released_bn": round(float(row25["released_bn"]), 6),
            "release_rate_pct": round(float(row25["release_rate_pct"]), 4),
        },
        "capital_utilisation": {
            "avg_2021_2024_pct": round(
                float(
                    cap.loc[cap["year"].between(2021, 2024), "utilisation_rate_pct"].mean()
                ),
                2,
            ),
            "by_year": {
                str(int(r["year"])): round(float(r["utilisation_rate_pct"]), 2)
                for _, r in cap.dropna(subset=["utilisation_rate_pct"]).iterrows()
            },
        },
        "states_2025": {
            "n_states": int(len(s25)),
            "mean_performance_pct": round(float(s25["performance_pct"].mean()), 2),
            "median_performance_pct": round(float(s25["performance_pct"].median()), 2),
            "min_performance": {
                "state": ranked.iloc[0]["state"],
                "pct": round(float(ranked.iloc[0]["performance_pct"]), 2),
            },
            "max_performance": {
                "state": ranked.iloc[-1]["state"],
                "pct": round(float(ranked.iloc[-1]["performance_pct"]), 2),
            },
            "mean_health_share_pct": round(float(s25["health_share_pct"].mean()), 2),
            "n_below_15pct": int((s25["health_share_pct"] < 15).sum()),
            "states_above_70pct_performance": int((s25["performance_pct"] > 70).sum()),
            "total_allocated_bn": round(float(s25["health_budget_bn"].sum()), 2),
            "total_expended_bn": round(float(s25["health_expenditure_bn"].sum()), 2),
        },
        "state_share_shift": {
            "n_rising": int((cmp["share_change_pp"] > 0).sum()),
            "n_falling": int((cmp["share_change_pp"] < 0).sum()),
            "largest_rise": {
                "state": cmp.sort_values("share_change_pp").iloc[-1]["state"],
                "pp": round(float(cmp["share_change_pp"].max()), 2),
            },
            "largest_fall": {
                "state": cmp.sort_values("share_change_pp").iloc[0]["state"],
                "pp": round(float(cmp["share_change_pp"].min()), 2),
            },
        },
        "ghed_2023": {
            "nigeria_oop_share_pct": round(float(nga["oop_share_pct"]), 2),
            "peer_median_oop_share_pct": round(float(peer_median), 2),
            "nigeria_govt_share_pct": round(float(nga["govt_share_pct"]), 2),
            "nigeria_che_gdp_pct": round(float(nga["che_gdp_pct"]), 2),
            "nigeria_che_pc_usd": round(float(nga["che_pc_usd"]), 2),
            "oop_rank_of_9": int((ghed["oop_share_pct"] > nga["oop_share_pct"]).sum() + 1),
        },
    }

    (OUT / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print("Federal 2025 health allocation:", summary["federal"]["health_allocation_bn"], "bn")
    print("Health share of budget:", summary["federal"]["health_share_pct"], "%")
    print("Abuja gap:", summary["federal"]["abuja_gap_pp"], "pp")
    print("2025 capital release:", summary["capital_2025"]["release_rate_pct"], "%")
    print("Avg capital utilisation 2021-24:", summary["capital_utilisation"]["avg_2021_2024_pct"], "%")
    print("States:", len(s25), "| mean performance", summary["states_2025"]["mean_performance_pct"], "%")
    print("Nigeria OOP share:", summary["ghed_2023"]["nigeria_oop_share_pct"], "% | peer median", summary["ghed_2023"]["peer_median_oop_share_pct"], "%")
    print("Wrote processed datasets and outputs/summary.json")


if __name__ == "__main__":
    main()
