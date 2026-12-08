# Nigeria's Health Budget: Commitments vs Cash

**Day 14 of the 30 Days of Data challenge.** A Streamlit dashboard that asks: *how does health
spending compare with commitments, and where does the money actually go?* It follows the money
from **appropriation → release → utilisation** at the federal level, ranks **34 states** on
execution, and benchmarks Nigeria against **WHO-GHED** peers.

> **One line:** Nigeria keeps approving bigger health budgets (₦636bn → ₦2.83tn, 2021–2025) while
> the share of the budget stuck near 5% and only a sliver of capital cash is ever released —
> **₦36m of ₦218bn in 2025 (0.02%)**.

## The question

- Does a rising health allocation translate into money the health system can actually spend?
- Which states convert health budgets into spending, and which leave money on the table?
- How does Nigeria's reliance on out-of-pocket payment compare with peers?

## Key findings

| # | Finding | Number |
|---|---|---|
| 1 | Federal health allocation rose 4.5× in nominal terms, 2021–2025 | ₦635.5bn → ₦2.83tn (+345%) |
| 2 | But the health share of the budget is stuck near 5% | 4.68% (2021) → 5.14% (2025), peak 5.33% (2023) |
| 3 | Gap to the Abuja Declaration 15% target | **9.86 pp** in 2025; **10.80 pp** in the 2026 proposal |
| 4 | The 2025 surge beat inflation — a genuine real increase | real +55.4% in 2025 (₦2.30tn in 2024 naira) |
| 5 | …but the 2026 proposal is a real cut | **−13.0%** vs 2025 in real terms (₦2.46tn nominal, 4.20% share) |
| 6 | Federal health capital is largely never released | **₦36m of ₦218bn (0.02%)** in 2025 |
| 7 | Even released capital is barely spent | utilisation 27–40.7% (2021–2024), avg **35.0%** |
| 8 | 34 states allocated ₦1.97tn to health in 2025, spent ₦1.18tn | **60.1%** performance (table total) |
| 9 | No state reached the 15% Abuja target in 2025 | highest Borno **14.28%**; all 34 below 15% |
| 10 | Execution varies enormously | Katsina **140.9%**, Cross River **11.9%** |
| 11 | Nigerians pay for health at the point of care | OOP **71.9%** of health spending, highest of 9 peers (median 35.6%) |
| 12 | Government carries little of the bill | government **14.3%** of health spending vs 27–63% in peers |

### 1. Allocation is not the binding constraint

![Federal health allocation and share](reports/figures/federal_allocation_trend.png)

Federal health allocation climbed from ₦635.5bn in 2021 to ₦2.83tn in 2025, then is proposed to
fall to ₦2.46tn in 2026. The health *share* of the total budget barely moves (4.7–5.3%) and sits
about 10 points below the 15% Abuja Declaration benchmark every year.

### 2. Real growth was real in 2025 — and is being reversed

![Nominal vs real allocation](reports/figures/federal_real_vs_nominal.png)

Deflated by the CPI, the 2025 allocation was ₦2.30tn in 2024 naira — a **+55% real increase** on
2024, because the nominal jump (+91%) outpaced inflation (+23%). The proposed 2026 budget
(₦2.46tn nominal) is a **real cut of about 13%**. Real per-capita allocation was ₦9,682 in 2025.

### 3. Where the money actually goes: it often doesn't

![Capital release and utilisation](reports/figures/capital_funnel.png)

In 2025 only **₦36m of ₦218bn** appropriated for the health ministry's capital projects was
released (<0.02%). Looking at the funnel for recent years: ₦134.6bn → ₦90.0bn released → ₦54.8bn
utilised (2021), and ₦207.4bn → ₦123.8bn → ₦74.2bn (2022). Capital utilisation has not exceeded
**40.7%** since 2021 and averaged **35%** over 2021–2024.

### 4. States: execution, not allocation, separates them

![State health budget performance 2025](reports/figures/state_performance.png)

Across 34 states with published 2025 data, ₦1.97tn was allocated to health and ₦1.18tn was
expended — a **60.1%** overall performance rate (the report narrative quotes 61.74%; its own table
totals 60.06% — see caveats). Health was **6.98%** of actual subnational spending. The spread is
wide: **Katsina 140.9%** (spent above its health budget), Yobe 99.9%, Delta 96.8%, against **Cross
River 11.9%**, Kebbi 26.1% and Enugu 30.7%. Eleven states exceeded 70% performance.

![State health share 2025 vs 2026](reports/figures/state_share_shift.png)

Looking ahead, **25 states plan a larger health share in 2026** and 9 a smaller one. Sokoto's
proposed share rises **+8.5 pp to 16.4%**, the highest in the country; Kebbi falls **−4.3 pp**.
Bauchi, Yobe and Sokoto clear the 15% line in 2026, with Abia right at 15.0%.

### 5. The household carries the system

![Out-of-pocket share vs peers](reports/figures/oop_benchmark.png)

In 2023, **71.9% of Nigeria's current health spending was out-of-pocket** — the highest of nine
peers (median 35.6%). Government covered only **14.3%**, versus 27–63% in the peer group. Total
health spending was **4.2% of GDP** and **US$67 per person**, far below South Africa (US$537).

## The dashboard

The Streamlit app (`app.py`) has five tabs:

| Tab | What it shows |
|---|---|
| **Overview** | KPIs, allocation trend vs the 15% target, nominal vs real |
| **Money trail** | 2021–22 funnel (allocated → released → utilised), utilisation rates, 2025 release shock |
| **States** | Rank 34 states by performance or health share (2025/2026) + full table |
| **Peer benchmarks** | OOP and government shares vs eight peers |
| **Sources & caveats** | Definitions, provenance and the traps |

Run it:

```bash
py -3 -m pip install -r requirements.txt
py -3 src/fetch_data.py          # cache WDI/WHO-GHED series
py -3 src/build_datasets.py      # clean tables + outputs/summary.json
py -3 src/make_figures.py        # static figures for the README
py -3 -m streamlit run app.py    # launch the dashboard
```

## Data sources

| Source | Use | Licence / terms |
|---|---|---|
| **BudgIT — Health Financing in Nigeria (2026)** | Federal & 34-state 2025 budgets, releases, expenditure; 2026 proposals; BHCPF | Public report (attributed) |
| **Budget Office of the Federation / Appropriation Acts** | Federal health allocation, 2021–2026 | Public |
| **Hon. Minister of Health, 2026 budget defence** | 2025 capital release (₦36m of ₦218bn) | Public record |
| **WHO GHED (via World Bank WDI API)** | OOP, government share, CHE % GDP, per-capita, 9 countries, 2023 | GHED CC BY-NC-SA 3.0 IGO; WDI CC BY 4.0 |
| **World Bank WDI** | CPI deflator and population for Nigeria | CC BY 4.0 |

Full per-file documentation is in [`data/README.md`](data/README.md); the one-page decision memo
is in [`reports/memo.md`](reports/memo.md).

## Caveats

- **Budget ≠ release ≠ spend.** The dashboard deliberately separates all three. Treating an
  appropriation as money received overstates the health system's resources.
- **Federal vs state duplication.** Federal and state budgets are shown separately and are *not*
  additive; some flows (e.g. BHCPF) cross tiers.
- **Nominal vs real.** Naira amounts are nominal unless labelled "real" (2024 naira). The 2026
  real value uses 2025 CPI and is provisional.
- **Coverage gaps.** 2025 state data cover 34 of 36 states; Rivers and Akwa Ibom are excluded
  because Q4 2025 Budget Implementation Reports were unavailable or unusable, so the 34-state total
  undercounts the federation.
- **Published inconsistencies.** BudgIT's narrative reports 61.74% state performance while its own
  table totals 60.06%; we use the table and flag the gap. An alternative Budget Office 10-year
  capital series is retained in `data/reference/` but not charted because its published
  percentages do not reconcile with its own amounts.
- **Descriptive, not causal.** Nothing here evaluates whether past reforms worked.

## Project structure

```
Nigeria-Health-Budget-Dashboard/
├── app.py                        # Streamlit dashboard (5 tabs)
├── requirements.txt
├── src/
│   ├── fetch_data.py             # WDI/WHO-GHED API → data/raw/*.json
│   ├── build_datasets.py         # clean tables + outputs/summary.json
│   └── make_figures.py           # 6 static figures
├── data/
│   ├── reference/                # curated federal/state tables (transcribed, sourced)
│   ├── raw/                      # cached API JSON (gitignored)
│   └── processed/                # analysis-ready CSVs
├── outputs/
│   └── summary.json              # headline numbers
└── reports/
    ├── figures/                  # 6 PNGs used above
    └── memo.md                   # one-page decision memo
```

## Reproduce & verify

```bash
py -3 src/fetch_data.py
py -3 src/build_datasets.py
py -3 src/make_figures.py
py -3 -m streamlit run app.py
```

`build_datasets.py` recomputes every performance and share figure from the underlying naira
amounts and asserts that the results reconcile with the published percentages (to rounding).
