# Data notes

The project mixes one machine-readable API source (WHO-GHED via the World Bank) with budget
tables transcribed from public reports. Raw API responses are cached in `data/raw/` (gitignored);
curated inputs live in `data/reference/`; everything else is rebuilt by the scripts.

## Why some inputs are hand-curated

Nigeria does not publish a single tidy federal/state budget dataset. BudgIT's *Health Financing in
Nigeria* (2026) and the Budget Office of the Federation publish PDFs and tables. Rather than scrape
fragile PDFs at runtime, the exact figures used are transcribed into `data/reference/*.csv`, with
the source in a `source_note` column, and validated in `src/build_datasets.py`.

## 1. WHO Global Health Expenditure Database (GHED)

- **Indicators** (republished by the World Bank WDI):
  - `SH.XPD.OOPC.CH.ZS` — out-of-pocket expenditure (% of current health expenditure)
  - `SH.XPD.GHED.CH.ZS` — domestic general government health expenditure (% of current health expenditure)
  - `SH.XPD.CHEX.GD.ZS` — current health expenditure (% of GDP)
  - `SH.XPD.CHEX.PC.CD` — current health expenditure per capita (current US$)
- **Countries:** Nigeria (NGA), Ghana (GHA), Kenya (KEN), South Africa (ZAF), Egypt (EGY),
  India (IND), Vietnam (VNM), Senegal (SEN), Côte d'Ivoire (CIV).
- **Period:** 2015–2024 (latest common observation is 2023).
- **Access:** the WHO GHED/GHO web endpoints returned HTML/HTTP 301, so the WHO-GHED series are
  taken from the World Bank WDI API (a stable mirror that redistributes GHED). Cached in
  `data/raw/wdi_<indicator>_peers.json`.
- **Licence:** GHED data are CC BY-NC-SA 3.0 IGO; WDI is CC BY 4.0.

## 2. World Bank WDI — macro

- `FP.CPI.TOTL` — consumer price index (2010 = 100), used **only** as a deflator.
- `SP.POP.TOTL` — total population, used for per-capita estimates.
- Nigeria, 2015–2025. Cached in `data/raw/wdi_FP.CPI.TOTL_NGA.json` and
  `data/raw/wdi_SP.POP.TOTL_NGA.json`.
- **Licence:** CC BY 4.0.

## 3. BudgIT — *Health Financing in Nigeria* (April 2026)

- **Federal budget (2021–2026)** — `data/reference/federal_health_budget.csv`
  - Health allocation, total budget, health share, year-on-year growth and BHCPF allocation.
  - Source: BudgIT (2026), Table 2 ("2021–2026 Federal Health Sector Budget"), cross-checked
    against the 2021–2025 Appropriation Acts / Budget Office.
  - **2026 is proposed, not approved.**
- **Federal capital release & utilisation** — `data/reference/federal_capital_utilisation.csv`
  - 2021: ₦134.59bn allocated, ₦90.00bn released, ₦54.76bn utilised (40.7%).
  - 2022: ₦207.39bn allocated, ₦123.77bn released, ₦74.23bn utilised (35.8%).
  - 2023 and 2024: utilisation rates only (27.0% and 36.38%).
  - 2025: ₦218bn allocated, ₦36m released (0.02%) — from the Hon. Minister of Health's 2026
    budget defence.
- **34 states, 2025 actual** — `data/reference/state_health_2025.csv`
  - Total budget, health budget, actual health expenditure, performance % and health share %.
  - Source: BudgIT (2026), Table 16, from Q4 2025 Budget Implementation Reports (BIRs).
  - **Coverage:** 34 of 36 states. Akwa Ibom (micro-summary BIRs with no spending detail) and
    Rivers (no BIR published for 2025) are excluded.
- **35 states, 2026 proposed** — `data/reference/state_health_2026.csv`
  - Total budget, health budget and health share. Source: BudgIT (2026), Table 15. Rivers is
    excluded (no 2026 budget released); Akwa Ibom is included here.
- **Alternative federal capital series** — `data/reference/federal_capital_release_guardian.csv`
  - 2016–2025 allocation/release from the Budget Office (via The Guardian, Feb 2026). Kept for
    transparency; **not charted**, because several published percentages do not reconcile with the
    article's own naira amounts (e.g. ₦93.8bn/₦194bn is 48%, not the stated 70%).
- **Terms:** public advocacy report; figures quoted with attribution. Not redistributed wholesale.

## 4. Derived files

| File | Description |
|---|---|
| `processed/federal_budget_real.csv` | Federal table merged with CPI and population; adds real (2024 naira) allocation, real per-capita, Abuja gap, real growth. |
| `processed/state_health_2025_clean.csv` | 34 states with recomputed `performance_pct` and `health_share_pct`, validated against published values. |
| `processed/state_health_2026_clean.csv` | 35 states with recomputed 2026 health share, validated. |
| `processed/state_share_compare.csv` | 34 states joined across years: 2025 actual share vs 2026 proposed share and change in pp. |
| `processed/capital_utilisation_clean.csv` | Federal capital allocation/release/utilised with rates. |
| `processed/capital_funnel_long.csv` | Long-format funnel (allocated/released/utilised) for 2021 and 2022. |
| `processed/ghed_benchmark.csv` | Latest GHED values per country plus `latest_year` and `is_nigeria`. |
| `outputs/summary.json` | Headline numbers used in the README and memo. |

## Known inconsistencies (documented, not hidden)

1. **State performance: 60.06% vs 61.74%.** BudgIT's narrative quotes a 61.74% performance rate;
   its own 2025 state table totals ₦1,183.87bn spent / ₦1,971.02bn allocated = **60.06%**. The
   dashboard uses the table and labels the discrepancy.
2. **Federal capital definitions.** BudgIT's capital amounts (e.g. 2021 ₦134.59bn) and the Budget
   Office 10-year series (2021 ₦194bn) do not match — they appear to measure different capital
   scopes. Only the BudgIT series is charted; the alternative is documented.
3. **2026 total budget.** BudgIT Table 2 uses ₦58.47tn (4.20% health share); other commentary uses
   ₦58.18tn (4.3%). We use BudgIT and flag the difference.
4. **WDI vs GHED.** WDI's health series are GHED-sourced but can lag or be revised; `latest_year`
   is stored per country.
5. **Nominal vs real.** All naira figures are nominal unless labelled real. The 2026 real value is
   deflated with 2025 CPI (2026 CPI unavailable) and is a proxy.

## Reproducibility

`src/fetch_data.py` re-fetches WDI/WHO-GHED and overwrites `data/raw/`. API values can change if
providers revise series. Budget tables are fixed in `data/reference/`; re-running
`src/build_datasets.py` re-validates them (assertions on performance and share) and regenerates
`outputs/summary.json`.
