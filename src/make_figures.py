"""Render the static figures used in the README and memo."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
FIG = ROOT / "reports" / "figures"
FIG.mkdir(parents=True, exist_ok=True)

NAVY = "#0b3d5c"
TEAL = "#1f8a8a"
AMBER = "#e0a526"
RED = "#c0392b"
GREY = "#8a8f98"
LIGHT = "#dfe6ea"

plt.rcParams.update(
    {
        "figure.dpi": 150,
        "savefig.dpi": 150,
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.25,
        "grid.linestyle": "-",
    }
)


def plot_federal_trend() -> None:
    df = pd.read_csv(PROC / "federal_budget_real.csv")
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    colors = [NAVY if s == "approved" else LIGHT for s in df["status"]]
    edge = [NAVY if s == "approved" else NAVY for s in df["status"]]
    bars = ax.bar(df["year"].astype(str), df["health_budget_bn"], color=colors,
                  edgecolor=edge, linewidth=1.1, width=0.62)
    for x, v, s in zip(range(len(df)), df["health_budget_bn"], df["status"]):
        ax.text(x, v + 60, f"{v:,.0f}", ha="center", va="bottom", fontsize=8.5)
    ax.set_ylabel("Federal health allocation (N bn, nominal)")
    ax.set_xlabel("Budget year")
    ax.set_ylim(0, max(df["health_budget_bn"]) * 1.18)

    ax2 = ax.twinx()
    ax2.plot(df["year"].astype(str), df["health_share_pct"], color=AMBER,
             marker="o", linewidth=2.2, label="Health share of budget")
    ax2.axhline(15, color=RED, linestyle="--", linewidth=1.4)
    ax2.text(len(df) - 1, 15.35, "Abuja Declaration 15%", color=RED,
             ha="right", fontsize=8.5)
    ax2.set_ylabel("Health share of total budget (%)", color=AMBER)
    ax2.tick_params(axis="y", colors=AMBER)
    ax2.set_ylim(0, 17)
    ax2.grid(False)
    ax.set_title("Federal health allocation rises, but the share stays near 5%",
                 loc="left", fontweight="bold")
    ax.text(0, 1.02, "2026 is the proposed budget (hatched bar)", transform=ax.transAxes,
            fontsize=8.5, color=GREY)
    fig.tight_layout()
    fig.savefig(FIG / "federal_allocation_trend.png", bbox_inches="tight")
    plt.close(fig)


def plot_real_vs_nominal() -> None:
    df = pd.read_csv(PROC / "federal_budget_real.csv")
    years = df["year"].astype(str)
    x = np.arange(len(df))
    w = 0.38
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    ax.bar(x - w / 2, df["health_budget_bn"], w, color=LIGHT, edgecolor=NAVY,
           label="Nominal")
    ax.bar(x + w / 2, df["real_health_bn_2024"], w, color=TEAL,
           label="Real (2024 naira)")
    for i, (nom, real) in enumerate(zip(df["health_budget_bn"], df["real_health_bn_2024"])):
        ax.text(i - w / 2, nom + 50, f"{nom:,.0f}", ha="center", va="bottom", fontsize=7.5)
        ax.text(i + w / 2, real + 50, f"{real:,.0f}", ha="center", va="bottom", fontsize=7.5)
    ax.set_xticks(x)
    ax.set_xticklabels(years)
    ax.set_ylabel("N bn")
    ax.set_xlabel("Budget year")
    ax.legend(frameon=False, loc="upper left")
    ax.set_title("Inflation shrinks the story: real vs nominal health allocation",
                 loc="left", fontweight="bold")
    ax.text(0, 1.02, "2026 real value is provisional (deflated with 2025 CPI)",
            transform=ax.transAxes, fontsize=8.5, color=GREY)
    fig.tight_layout()
    fig.savefig(FIG / "federal_real_vs_nominal.png", bbox_inches="tight")
    plt.close(fig)


def plot_capital_funnel() -> None:
    funnel = pd.read_csv(PROC / "capital_funnel_long.csv")
    cap = pd.read_csv(PROC / "capital_utilisation_clean.csv")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.5), gridspec_kw={"wspace": 0.32})

    stages = ["Allocated", "Released", "Utilised"]
    colors = {"Allocated": LIGHT, "Released": AMBER, "Utilised": TEAL}
    years = sorted(funnel["year"].unique())
    x = np.arange(len(stages))
    w = 0.36
    for i, yr in enumerate(years):
        sub = funnel[funnel["year"] == yr].set_index("stage").reindex(stages)
        vals = sub["amount_bn"].to_numpy()
        offset = (i - (len(years) - 1) / 2) * w
        ax1.bar(x + offset, vals, w, color=[colors[s] for s in stages],
                edgecolor=NAVY, linewidth=0.8, alpha=1 - i * 0.25)
        for xx, v in zip(x + offset, vals):
            ax1.text(xx, v + 2, f"{v:,.0f}", ha="center", va="bottom", fontsize=8)
    ax1.set_xticks(x)
    ax1.set_xticklabels(stages)
    ax1.set_ylabel("N bn")
    ax1.set_title("2021 & 2022: money falls at every step", loc="left", fontweight="bold")
    ax1.legend(["2021", "2022"], frameon=False, loc="upper right")

    rated = cap.dropna(subset=["utilisation_rate_pct"]).reset_index(drop=True)
    xs = np.arange(len(rated))
    ax2.plot(xs, rated["utilisation_rate_pct"], marker="o", color=RED, linewidth=2.2)
    for xi, v in zip(xs, rated["utilisation_rate_pct"]):
        ax2.text(xi, v + 2, f"{v:.1f}%", ha="center", fontsize=8.5)
    ax2.set_xticks(xs)
    ax2.set_xticklabels(rated["year"].astype(int).astype(str))
    ax2.axhline(100, color=GREY, linestyle="--", linewidth=1)
    ax2.set_ylim(0, 110)
    ax2.set_ylabel("Capital utilisation (% of approved)")
    ax2.set_xlabel("Year")
    ax2.set_title("Even released capital is barely spent", loc="left", fontweight="bold")
    ax2.text(0, 1.02, "2023-2024 utilisation rates only; hidden bars = no amount published",
             transform=ax2.transAxes, fontsize=8, color=GREY)
    fig.tight_layout()
    fig.savefig(FIG / "capital_funnel.png", bbox_inches="tight")
    plt.close(fig)


def plot_state_performance() -> None:
    df = pd.read_csv(PROC / "state_health_2025_clean.csv").sort_values("performance_pct")
    fig, ax = plt.subplots(figsize=(8.6, 9.2))
    colors = [TEAL if v >= 70 else AMBER if v >= 40 else RED for v in df["performance_pct"]]
    ax.barh(df["state"], df["performance_pct"], color=colors, edgecolor="white", height=0.72)
    for y, v in enumerate(df["performance_pct"]):
        ax.text(v + 2, y, f"{v:.0f}%", va="center", fontsize=7.5)
    ax.axvline(100, color=NAVY, linestyle="--", linewidth=1.2)
    ax.text(101, 0.4, "100% = spent the full health budget", fontsize=8, color=NAVY)
    ax.set_xlim(0, 155)
    ax.set_xlabel("Health budget performance (% of allocation actually spent), 2025")
    ax.set_title("Execution, not allocation, separates Nigerian states",
                 loc="left", fontweight="bold")
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    fig.savefig(FIG / "state_performance.png", bbox_inches="tight")
    plt.close(fig)


def plot_state_share_shift() -> None:
    df = pd.read_csv(PROC / "state_share_compare.csv")
    fig, ax = plt.subplots(figsize=(6.6, 6.2))
    ax.scatter(df["share_2025"], df["share_2026"], s=46, color=TEAL, edgecolor=NAVY,
               linewidth=0.7, zorder=3)
    lim = max(df["share_2025"].max(), df["share_2026"].max()) + 1.5
    ax.plot([0, lim], [0, lim], color=GREY, linestyle="--", linewidth=1)
    ax.axhline(15, color=RED, linestyle=":", linewidth=1)
    ax.axvline(15, color=RED, linestyle=":", linewidth=1)
    ax.text(lim - 0.4, 15.25, "Abuja 15%", color=RED, ha="right", fontsize=8)
    for _, r in df.iterrows():
        if abs(r["share_change_pp"]) >= 2.5 or r["share_2026"] >= 14.5:
            ax.annotate(r["state"], (r["share_2025"], r["share_2026"]),
                        xytext=(4, 4), textcoords="offset points", fontsize=7.5, color=NAVY)
    ax.set_xlim(0, lim)
    ax.set_ylim(0, lim)
    ax.set_xlabel("Health share of budget, 2025 actual (%)")
    ax.set_ylabel("Health share of budget, 2026 proposed (%)")
    ax.set_title("States above the line plan to prioritise health more in 2026",
                 loc="left", fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIG / "state_share_shift.png", bbox_inches="tight")
    plt.close(fig)


def plot_oop_benchmark() -> None:
    df = pd.read_csv(PROC / "ghed_benchmark.csv").sort_values("oop_share_pct")
    fig, ax = plt.subplots(figsize=(8.2, 4.8))
    colors = [RED if iso == "NGA" else TEAL for iso in df["iso3"]]
    ax.barh(df["country"], df["oop_share_pct"], color=colors, edgecolor="white", height=0.68)
    for y, v in enumerate(df["oop_share_pct"]):
        ax.text(v + 1, y, f"{v:.0f}%", va="center", fontsize=8.5)
    peer = df.loc[df["iso3"] != "NGA", "oop_share_pct"].median()
    ax.axvline(peer, color=NAVY, linestyle="--", linewidth=1.2)
    ax.text(peer + 1, 0.2, f"Peer median {peer:.0f}%", color=NAVY, fontsize=8)
    ax.set_xlim(0, 85)
    ax.set_xlabel("Out-of-pocket spending (% of current health expenditure), 2023")
    ax.set_title("Nigerians pay for health at the point of care more than peers",
                 loc="left", fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIG / "oop_benchmark.png", bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    plot_federal_trend()
    plot_real_vs_nominal()
    plot_capital_funnel()
    plot_state_performance()
    plot_state_share_shift()
    plot_oop_benchmark()
    pngs = sorted(FIG.glob("*.png"))
    print(f"Wrote {len(pngs)} figures to reports/figures/")
    for p in pngs:
        print("  -", p.name)


if __name__ == "__main__":
    main()
