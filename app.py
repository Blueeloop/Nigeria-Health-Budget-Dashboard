"""Streamlit dashboard: Nigeria's health budget - commitments vs cash.

Run locally:
    streamlit run app.py
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

ROOT = Path(__file__).resolve().parent
PROC = ROOT / "data" / "processed"
OUT = ROOT / "outputs"

NAVY = "#0b3d5c"
TEAL = "#1f8a8a"
AMBER = "#e0a526"
RED = "#c0392b"

st.set_page_config(
    page_title="Nigeria Health Budget Dashboard",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data
def load_tables():
    return {
        "fed": pd.read_csv(PROC / "federal_budget_real.csv"),
        "states25": pd.read_csv(PROC / "state_health_2025_clean.csv"),
        "states26": pd.read_csv(PROC / "state_health_2026_clean.csv"),
        "compare": pd.read_csv(PROC / "state_share_compare.csv"),
        "capital": pd.read_csv(PROC / "capital_utilisation_clean.csv"),
        "funnel": pd.read_csv(PROC / "capital_funnel_long.csv"),
        "ghed": pd.read_csv(PROC / "ghed_benchmark.csv"),
    }


@st.cache_data
def load_summary():
    return json.loads((OUT / "summary.json").read_text(encoding="utf-8"))


t = load_tables()
s = load_summary()

st.title("Nigeria's health budget: commitments vs cash")
st.caption(
    "How does health spending compare with what was approved, and where does the money actually go? "
    "Federal and 34-state evidence, with WHO-GHED peer benchmarks."
)

st.sidebar.markdown("### Nigeria Health Budget")
st.sidebar.caption(
    "Data: BudgIT 2026 Health Financing Report, Budget Office of the Federation, "
    "WHO GHED (via World Bank WDI)."
)
tab_overview, tab_money, tab_states, tab_bench, tab_sources = st.tabs(
    ["Overview", "Money trail", "States", "Peer benchmarks", "Sources & caveats"]
)

fed = t["fed"]
fed25 = fed[fed["year"] == 2025].iloc[0]
fed26 = fed[fed["year"] == 2026].iloc[0]
cap25 = t["capital"][t["capital"]["year"] == 2025].iloc[0]
nga = t["ghed"][t["ghed"]["iso3"] == "NGA"].iloc[0]

# ---------------------------------------------------------------------------
with tab_overview:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("2025 health allocation", f"₦{fed25['health_budget_bn']:,.0f}bn",
              f"{fed25['health_share_pct']:.1f}% of budget")
    c2.metric("Gap to Abuja 15%", f"{fed25['abuja_gap_pp']:.1f} pp",
              "target not met", delta_color="inverse")
    c3.metric("Real growth 2025", f"{fed25['real_growth_pct']:+.1f}%",
              "vs 2024 prices")
    c4.metric("Proposed 2026 (real)", f"{fed26['real_health_bn_2024']:,.0f}bn",
              f"{s['federal']['real_2026_vs_2025_pct']:+.1f}% vs 2025",
              delta_color="inverse")

    st.markdown("---")
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    colors = [NAVY if x == "approved" else "#dfe6ea" for x in fed["status"]]
    fig.add_trace(
        go.Bar(
            x=fed["year"].astype(str),
            y=fed["health_budget_bn"],
            name="Health allocation (₦bn, nominal)",
            marker_color=colors,
            marker_line_color=NAVY,
            marker_line_width=1,
            text=[f"{v:,.0f}" for v in fed["health_budget_bn"]],
            textposition="outside",
        ),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=fed["year"].astype(str),
            y=fed["health_share_pct"],
            name="Health share of budget (%)",
            mode="lines+markers",
            line=dict(color=AMBER, width=3),
        ),
        secondary_y=True,
    )
    fig.add_trace(
        go.Scatter(
            x=fed["year"].astype(str),
            y=[15] * len(fed),
            name="Abuja Declaration 15%",
            mode="lines",
            line=dict(color=RED, width=2, dash="dash"),
        ),
        secondary_y=True,
    )
    fig.update_yaxes(title_text="₦ billion (nominal)", secondary_y=False)
    fig.update_yaxes(title_text="Share of total budget (%)", range=[0, 17], secondary_y=True)
    fig.update_layout(
        title="Allocation keeps rising, but health stays near 5% of the budget",
        height=460,
        legend=dict(orientation="h", y=-0.18),
        margin=dict(t=60, b=40),
    )
    st.plotly_chart(fig, width="stretch")

    real = fed.melt(
        id_vars=["year"],
        value_vars=["health_budget_bn", "real_health_bn_2024"],
        var_name="basis",
        value_name="n_bn",
    )
    real["basis"] = real["basis"].map(
        {"health_budget_bn": "Nominal", "real_health_bn_2024": "Real (2024 naira)"}
    )
    fig2 = px.bar(
        real,
        x=real["year"].astype(str),
        y="n_bn",
        color="basis",
        barmode="group",
        color_discrete_sequence=["#dfe6ea", TEAL],
        labels={"x": "Budget year", "n_bn": "₦ billion", "basis": ""},
        title="Nominal vs real allocation: inflation erodes part of the gain",
    )
    fig2.update_layout(height=380, legend=dict(orientation="h", y=-0.2), margin=dict(t=60, b=40))
    st.plotly_chart(fig2, width="stretch")

# ---------------------------------------------------------------------------
with tab_money:
    st.subheader("Approved → released → actually spent")
    a, b, c = st.columns(3)
    a.metric("2025 capital appropriated", f"₦{cap25['allocated_bn']:,.0f}bn")
    b.metric("2025 capital released", "₦36m", f"{cap25['release_rate_pct']:.2f}% of allocation",
             delta_color="inverse")
    c.metric("Avg capital utilisation 2021–24",
             f"{s['capital_utilisation']['avg_2021_2024_pct']:.1f}%", "never above 41%",
             delta_color="inverse")

    f1, f2 = st.columns(2)
    with f1:
        funnel = t["funnel"]
        fig3 = px.bar(
            funnel,
            x="stage",
            y="amount_bn",
            color=funnel["year"].astype(str),
            barmode="group",
            category_orders={"stage": ["Allocated", "Released", "Utilised"]},
            color_discrete_sequence=[NAVY, AMBER],
            labels={"stage": "", "amount_bn": "₦ billion", "color": "Year"},
            title="2021 & 2022: the money shrinks at every step",
        )
        fig3.update_layout(height=400, legend_title_text="Year")
        st.plotly_chart(fig3, width="stretch")
    with f2:
        rated = t["capital"].dropna(subset=["utilisation_rate_pct"])
        fig4 = px.line(
            rated,
            x=rated["year"].astype(int).astype(str),
            y="utilisation_rate_pct",
            markers=True,
            labels={"x": "Year", "utilisation_rate_pct": "Utilisation (%)"},
            title="Even released capital is barely spent",
        )
        fig4.update_traces(line_color=RED, line_width=3, marker_size=10)
        fig4.add_hline(y=100, line_dash="dash", line_color="#8a8f98",
                       annotation_text="Full utilisation")
        fig4.update_yaxes(range=[0, 110])
        fig4.update_layout(height=400)
        st.plotly_chart(fig4, width="stretch")

    st.info(
        "**Read carefully.** In 2025 only ₦36m of ₦218bn appropriated for the health ministry's "
        "capital projects was released (<0.02%). Capital utilisation never exceeded 40.7% in 2021. "
        "A large budget line is not the same as money in hand."
    )

# ---------------------------------------------------------------------------
with tab_states:
    st.subheader("34 states, 2025 actual execution")
    metric = st.selectbox(
        "Rank states by",
        [
            "Health budget performance (2025)",
            "Health share of budget (2025)",
            "Health share of budget (2026, proposed)",
        ],
    )
    if metric.startswith("Health budget performance"):
        d = t["states25"].sort_values("performance_pct", ascending=True)
        x, label, title = "performance_pct", "Performance (% of health budget spent)", \
            "Execution rate, 2025"
        color = d["performance_pct"]
        rng = [0, max(110, d["performance_pct"].max() + 10)]
    elif metric.endswith("(2025)"):
        d = t["states25"].sort_values("health_share_pct", ascending=True)
        x, label, title = "health_share_pct", "Health share of total budget (%)", \
            "Health share of budget, 2025"
        color = d["health_share_pct"]
        rng = [0, 17]
    else:
        d = t["states26"].sort_values("health_share_2026_pct", ascending=True)
        x, label, title = "health_share_2026_pct", "Health share of total budget (%)", \
            "Health share of budget, 2026 proposed"
        color = d["health_share_2026_pct"]
        rng = [0, 17]

    fig5 = px.bar(
        d,
        x=x,
        y="state",
        orientation="h",
        color=color,
        color_continuous_scale=["#c0392b", "#e0a526", "#1f8a8a"],
        labels={x: label, "state": ""},
        title=title,
    )
    if metric.startswith("Health budget performance"):
        fig5.add_vline(x=100, line_dash="dash", line_color=NAVY,
                       annotation_text="Spent the full allocation")
    else:
        fig5.add_vline(x=15, line_dash="dash", line_color=RED,
                       annotation_text="Abuja 15%")
    fig5.update_layout(height=820, coloraxis_showscale=False, margin=dict(t=60, b=20))
    st.plotly_chart(fig5, width="stretch")

    l, r = st.columns(2)
    with l:
        cmp = t["compare"].sort_values("share_change_pp", ascending=True)
        fig6 = px.bar(
            cmp,
            x="share_change_pp",
            y="state",
            orientation="h",
            color=cmp["share_change_pp"] > 0,
            color_discrete_map={True: TEAL, False: RED},
            labels={"share_change_pp": "Change (pp)", "state": ""},
            title="Change in health share, 2025 actual → 2026 proposed",
        )
        fig6.update_layout(height=760, showlegend=False, margin=dict(t=60, b=20))
        st.plotly_chart(fig6, width="stretch")
    with r:
        st.dataframe(
            t["states25"][
                ["state", "health_budget_bn", "health_expenditure_bn",
                 "performance_pct", "health_share_pct"]
            ].rename(
                columns={
                    "state": "State",
                    "health_budget_bn": "Health budget 2025 (₦bn)",
                    "health_expenditure_bn": "Actual spend 2025 (₦bn)",
                    "performance_pct": "Performance (%)",
                    "health_share_pct": "Share of budget (%)",
                }
            ),
            width="stretch",
            height=760,
            hide_index=True,
        )

# ---------------------------------------------------------------------------
with tab_bench:
    st.subheader("How Nigeria compares")
    b1, b2, b3, b4 = st.columns(4)
    b1.metric("Nigeria out-of-pocket share", f"{nga['oop_share_pct']:.0f}%",
              f"peer median {s['ghed_2023']['peer_median_oop_share_pct']:.0f}%",
              delta_color="inverse")
    b2.metric("Government share of health spend", f"{nga['govt_share_pct']:.0f}%")
    b3.metric("Health spend (% of GDP)", f"{nga['che_gdp_pct']:.1f}%")
    b4.metric("Health spend per person", f"${nga['che_pc_usd']:.0f}")

    g = t["ghed"].sort_values("oop_share_pct")
    fig7 = px.bar(
        g,
        x="oop_share_pct",
        y="country",
        orientation="h",
        color=g["is_nigeria"],
        color_discrete_map={True: RED, False: TEAL},
        labels={"oop_share_pct": "Out-of-pocket (% of health spending), 2023", "country": ""},
        title="Nigerians pay more out of pocket than peers",
    )
    fig7.add_vline(x=s["ghed_2023"]["peer_median_oop_share_pct"], line_dash="dash",
                   line_color=NAVY, annotation_text="Peer median")
    fig7.update_layout(height=430, showlegend=False)
    st.plotly_chart(fig7, width="stretch")

    fig8 = px.bar(
        g.sort_values("govt_share_pct"),
        x="govt_share_pct",
        y="country",
        orientation="h",
        color=g.sort_values("govt_share_pct")["is_nigeria"],
        color_discrete_map={True: RED, False: TEAL},
        labels={"govt_share_pct": "Government share of health spending (%), 2023", "country": ""},
        title="Government carries far less of the health bill than in peers",
    )
    fig8.update_layout(height=430, showlegend=False)
    st.plotly_chart(fig8, width="stretch")

    st.dataframe(
        g.sort_values("oop_share_pct", ascending=False)[
            ["country", "oop_share_pct", "govt_share_pct", "che_gdp_pct",
             "che_pc_usd", "latest_year"]
        ].rename(
            columns={
                "country": "Country",
                "oop_share_pct": "OOP (% CHE)",
                "govt_share_pct": "Govt (% CHE)",
                "che_gdp_pct": "CHE (% GDP)",
                "che_pc_usd": "Per capita (US$)",
                "latest_year": "Latest year",
            }
        ),
        width="stretch",
        hide_index=True,
    )

# ---------------------------------------------------------------------------
with tab_sources:
    st.subheader("Sources, definitions and caveats")
    st.markdown(
        """
**Federal budget (2021–2026).** Health sector allocation, total budget and health share from
BudgIT's *Health Financing in Nigeria* (2026) and the 2021–2026 Appropriation Acts / Budget
Office of the Federation. 2026 is **proposed**, not approved.

**Capital release & utilisation.** Allocation, release and utilisation of the Federal Ministry
of Health's capital budget from BudgIT (2026) and the Hon. Minister of Health's 2026 budget
defence. An alternative Budget Office 10-year series is kept in `data/reference/` for
transparency but is not charted because its published percentages do not reconcile with its
own naira amounts.

**States (2025 actual; 2026 proposed).** 34 states from Q4 2025 Budget Implementation Reports
in BudgIT (2026). Akwa Ibom and Rivers are excluded from 2025 because their Q4 2025 reports
were unavailable. Figures are **nominal naira**.

**International benchmark (2023).** WHO Global Health Expenditure Database (GHED) indicators,
republished by the World Bank (WDI): out-of-pocket share, government share, current health
expenditure as % of GDP and per capita. The WHO GHED web API now returns HTML, so WDI is the
stable mirror used here.

**Deflator & population.** WDI CPI (2010 = 100) and total population for Nigeria. "Real"
figures are in 2024 naira; the proposed 2026 value is deflated with 2025 CPI and is
provisional.

### Caveats
- **Budget ≠ cash ≠ spend.** The dashboard separates appropriation, release and utilisation
  on purpose; conflating them overstates what the health system actually received.
- **Federal vs state duplication.** Federal and state health budgets are shown separately and
  are not additive; some spending (e.g. BHCPF transfers) crosses tiers.
- **Nominal vs real.** Naira figures are nominal unless labelled real. High inflation means
  nominal growth can hide a real cut.
- **Published inconsistencies.** BudgIT's narrative reports a 61.74% state performance rate,
  while its own 2025 state table totals 60.06%; we use the table and flag the gap. Rivers and
  Akwa Ibom data gaps mean the 34-state total undercounts the federation.
- **Descriptive only.** Nothing here is a causal evaluation of past reforms.
        """
    )
    st.caption(
        "Rebuild: python src/fetch_data.py → python src/build_datasets.py → "
        "python src/make_figures.py, then streamlit run app.py"
    )
