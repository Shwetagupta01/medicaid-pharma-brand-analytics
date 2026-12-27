"""Step 5: Generate 5 charts (PNG, 300 DPI) and an Excel summary workbook.

Reads exported CSVs from data/processed/sql_outputs/ and writes:
- visualizations/01_yearly_spend_and_claims_2020_2024.png
- visualizations/02_brand_vs_generic_and_competition_2024.png
- visualizations/03_top_15_brands_2024.png
- visualizations/04_top_15_manufacturers_2024.png
- visualizations/05_growth_vs_decline_2020_2024.png
- reports/Medicaid_Pharma_Market_Summary.xlsx
"""

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
SQL_OUT = PROJECT_ROOT / "data" / "processed" / "sql_outputs"
VIZ_DIR = PROJECT_ROOT / "visualizations"
REPORTS_DIR = PROJECT_ROOT / "reports"

NAVY = "#1F3B5C"
BLUE = "#2E6F9E"
TEAL = "#2A9D8F"
ORANGE = "#D97706"
RED = "#C0392B"
GRAY = "#7F8C8D"
LIGHT_GRAY = "#E5E7EB"


def style_ax(ax) -> None:
    """Apply simple clean chart styling."""
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#CBD5E1")
    ax.spines["bottom"].set_color("#CBD5E1")
    ax.grid(axis="y", color=LIGHT_GRAY, linestyle="-", linewidth=0.7, zorder=0)
    ax.set_axisbelow(True)


def make_chart_1(q01: pd.DataFrame) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8), dpi=300)
    years = q01["year"].astype(str)

    # Left: Total spending ($B)
    bars = ax1.bar(years, q01["total_spend_b"], color=NAVY, width=0.58, zorder=3)
    style_ax(ax1)
    ax1.set_title("Total Medicaid Drug Spending ($B)", fontsize=12, fontweight="bold", pad=12, color=NAVY)
    ax1.set_ylabel("Pre-Rebate Spend ($ Billions)", fontsize=10)
    ax1.set_ylim(0, q01["total_spend_b"].max() * 1.18)
    for bar, val in zip(bars, q01["total_spend_b"]):
        ax1.text(bar.get_x() + bar.get_width() / 2, val + 2.0, f"${val:.1f}B", ha="center", va="bottom", fontsize=9, fontweight="bold")

    # Right: Claims (M) + avg spend per claim
    claims_m = q01["total_claims"] / 1e6
    bars2 = ax2.bar(years, claims_m, color=TEAL, width=0.58, zorder=3, label="Total Claims (M)")
    style_ax(ax2)
    ax2.set_title("Claims Volume and Average Spend per Claim", fontsize=12, fontweight="bold", pad=12, color=NAVY)
    ax2.set_ylabel("Total Claims (Millions)", fontsize=10, color=TEAL)
    ax2.set_ylim(0, claims_m.max() * 1.24)
    for bar, val in zip(bars2, claims_m):
        ax2.text(bar.get_x() + bar.get_width() / 2, val + 12, f"{val:.0f}M", ha="center", va="bottom", fontsize=8.5, color="#1B665D")

    ax2b = ax2.twinx()
    ax2b.spines["top"].set_visible(False)
    ax2b.spines["left"].set_visible(False)
    ax2b.spines["right"].set_color(ORANGE)
    ax2b.plot(years, q01["avg_spend_per_claim"], color=ORANGE, marker="o", linewidth=2.2, label="Avg Spend / Claim ($)")
    ax2b.set_ylabel("Avg Spend per Claim ($)", fontsize=10, color=ORANGE)
    ax2b.set_ylim(95, q01["avg_spend_per_claim"].max() * 1.12)
    for x, y in zip(years, q01["avg_spend_per_claim"]):
        ax2b.text(
            x,
            y - 4.2,
            f"${y:.0f}",
            ha="center",
            va="top",
            fontsize=8.2,
            fontweight="bold",
            color=ORANGE,
            bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="none", alpha=0.92),
        )

    fig.suptitle("CMS Medicaid Spending by Drug Trend (2020 to 2024)", fontsize=14, fontweight="bold", color=NAVY, y=0.99)
    fig.text(0.5, 0.01, "Source: CMS Medicaid Spending by Drug (RY26, pre-rebate reimbursement amounts, Overall rows).", ha="center", fontsize=8, color=GRAY)
    plt.tight_layout(rect=[0, 0.03, 1, 0.94])
    fig.savefig(VIZ_DIR / "01_yearly_spend_and_claims_2020_2024.png", dpi=300)
    plt.close(fig)


def make_chart_2(q02: pd.DataFrame, q04: pd.DataFrame) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.9), dpi=300)

    # Left: Branded vs Generic share
    q02_ord = q02.set_index("product_type").loc[["Branded", "Generic / Unbranded"]]
    labels = ["Spend Share (%)", "Claims Share (%)"]
    branded_vals = [q02_ord.loc["Branded", "spend_share_pct"], q02_ord.loc["Branded", "claims_share_pct"]]
    gen_vals = [q02_ord.loc["Generic / Unbranded", "spend_share_pct"], q02_ord.loc["Generic / Unbranded", "claims_share_pct"]]

    x = np.arange(len(labels))
    ax1.bar(x, branded_vals, width=0.52, color=NAVY, label="Branded", zorder=3)
    ax1.bar(x, gen_vals, width=0.52, bottom=branded_vals, color=TEAL, label="Generic / Unbranded", zorder=3)
    for i in range(len(labels)):
        ax1.text(i, branded_vals[i] / 2, f"{branded_vals[i]:.1f}%", ha="center", va="center", color="white", fontsize=10, fontweight="bold")
        ax1.text(i, branded_vals[i] + gen_vals[i] / 2, f"{gen_vals[i]:.1f}%", ha="center", va="center", color="white", fontsize=10, fontweight="bold")
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, fontsize=10)
    ax1.set_ylim(0, 108)
    ax1.set_ylabel("Share of Total (%)", fontsize=10)
    ax1.set_title("Branded vs. Generic / Unbranded Share (2024)", fontsize=11.5, fontweight="bold", pad=12, color=NAVY)
    ax1.legend(loc="upper center", bbox_to_anchor=(0.5, -0.10), ncol=2, frameon=False)
    style_ax(ax1)

    # Right: Competition group spend vs claims share
    order = ["1 Mftr (Single Source)", "2 to 4 Mftrs", "5 to 10 Mftrs", "11+ Mftrs"]
    q04_ord = q04.set_index("competition_group").loc[order]
    y = np.arange(len(order))
    h = 0.36
    ax2.barh(y + h / 2, q04_ord["spend_share_pct"], height=h, color=NAVY, label="Spend Share (%)", zorder=3)
    ax2.barh(y - h / 2, q04_ord["claims_share_pct"], height=h, color=TEAL, label="Claims Share (%)", zorder=3)
    ax2.set_yticks(y)
    ax2.set_yticklabels(order, fontsize=9.5)
    ax2.invert_yaxis()
    ax2.set_xlabel("Share of 2024 Total (%)", fontsize=10)
    ax2.set_xlim(0, 100)
    ax2.set_title("Market Share by Number of Manufacturers (2024)", fontsize=11.5, fontweight="bold", pad=12, color=NAVY)
    for i, (sp, cl) in enumerate(zip(q04_ord["spend_share_pct"], q04_ord["claims_share_pct"])):
        ax2.text(sp + 1.2, i + h / 2, f"{sp:.1f}%", va="center", fontsize=8.5, color=NAVY, fontweight="bold")
        ax2.text(cl + 1.2, i - h / 2, f"{cl:.1f}%", va="center", fontsize=8.5, color="#1B665D", fontweight="bold")
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2, frameon=False)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.spines["left"].set_color("#CBD5E1")
    ax2.spines["bottom"].set_color("#CBD5E1")
    ax2.grid(axis="x", color=LIGHT_GRAY, linestyle="-", linewidth=0.7, zorder=0)
    ax2.set_axisbelow(True)

    fig.suptitle("Medicaid Drug Mix and Manufacturer Competition (2024)", fontsize=14, fontweight="bold", color=NAVY, y=0.99)
    fig.text(0.5, 0.01, "Source: CMS Medicaid Spending by Drug (2024 Overall rows, $111.28B total spend, 745.6M claims).", ha="center", fontsize=8, color=GRAY)
    plt.tight_layout(rect=[0, 0.05, 1, 0.94])
    fig.savefig(VIZ_DIR / "02_brand_vs_generic_and_competition_2024.png", dpi=300)
    plt.close(fig)


def make_chart_3(q05: pd.DataFrame) -> None:
    top15 = q05.head(15).copy()
    fig, ax = plt.subplots(figsize=(11.2, 6.2), dpi=300)
    y = np.arange(len(top15))
    h = 0.38

    ax.barh(y - h / 2, top15["spend_2020_m"].fillna(0) / 1000, height=h, color="#94A3B8", label="2020 Spend ($B)", zorder=3)
    ax.barh(y + h / 2, top15["spend_2024_m"] / 1000, height=h, color=NAVY, label="2024 Spend ($B)", zorder=3)

    ax.set_yticks(y)
    ax.set_yticklabels(top15["brand_name_clean"], fontsize=9.5)
    ax.invert_yaxis()
    ax.set_xlabel("Pre-Rebate Medicaid Spend ($ Billions)", fontsize=10)
    ax.set_xlim(0, top15["spend_2024_m"].max() / 1000 * 1.18)
    ax.set_title("Top 15 Medicaid Drugs by 2024 Spending (Compared to 2020)", fontsize=13, fontweight="bold", pad=12, color=NAVY)
    for i, val in enumerate(top15["spend_2024_m"] / 1000):
        ax.text(val + 0.05, i + h / 2, f"${val:.2f}B", va="center", fontsize=8.5, fontweight="bold", color=NAVY)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#CBD5E1")
    ax.spines["bottom"].set_color("#CBD5E1")
    ax.grid(axis="x", color=LIGHT_GRAY, linestyle="-", linewidth=0.7, zorder=0)
    ax.set_axisbelow(True)
    ax.legend(loc="lower right", frameon=False)
    fig.text(0.5, 0.01, "Source: CMS Medicaid Spending by Drug (RY26, Overall rows). Amounts are pre-rebate.", ha="center", fontsize=8, color=GRAY)
    plt.tight_layout(rect=[0, 0.03, 1, 0.97])
    fig.savefig(VIZ_DIR / "03_top_15_brands_2024.png", dpi=300)
    plt.close(fig)


def make_chart_4(q06: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(11.2, 6.0), dpi=300)
    y = np.arange(len(q06))
    bars = ax.barh(y, q06["spend_2024_b"], color=BLUE, height=0.62, zorder=3)
    ax.set_yticks(y)
    ax.set_yticklabels(q06["mftr_name_clean"], fontsize=9.5)
    ax.invert_yaxis()
    ax.set_xlabel("2024 Pre-Rebate Medicaid Spend ($ Billions)", fontsize=10)
    ax.set_xlim(0, q06["spend_2024_b"].max() * 1.22)
    ax.set_title("Top 15 Pharmaceutical Manufacturers by 2024 Medicaid Spending", fontsize=13, fontweight="bold", pad=12, color=NAVY)

    for bar, val, share in zip(bars, q06["spend_2024_b"], q06["mkt_share_2024_pct"]):
        ax.text(val + 0.08, bar.get_y() + bar.get_height() / 2, f"${val:.2f}B ({share:.1f}%)", va="center", fontsize=8.5, fontweight="bold", color=NAVY)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#CBD5E1")
    ax.spines["bottom"].set_color("#CBD5E1")
    ax.grid(axis="x", color=LIGHT_GRAY, linestyle="-", linewidth=0.7, zorder=0)
    ax.set_axisbelow(True)
    fig.text(0.5, 0.01, "Source: CMS Medicaid Spending by Drug (2024 manufacturer rows, 983 total manufacturers).", ha="center", fontsize=8, color=GRAY)
    plt.tight_layout(rect=[0, 0.03, 1, 0.97])
    fig.savefig(VIZ_DIR / "04_top_15_manufacturers_2024.png", dpi=300)
    plt.close(fig)


def make_chart_5(q09: pd.DataFrame, q10: pd.DataFrame) -> None:
    gainers = q09.head(10)[["brand_name_clean", "dollar_change_20_24_m"]].copy()
    decliners = q10.head(10)[["brand_name_clean", "dollar_change_20_24_m"]].copy()
    combined = pd.concat([gainers, decliners.sort_values("dollar_change_20_24_m", ascending=True)], ignore_index=True)
    combined = combined.sort_values("dollar_change_20_24_m", ascending=True)

    fig, ax = plt.subplots(figsize=(11.4, 6.8), dpi=300)
    vals_b = combined["dollar_change_20_24_m"] / 1000.0
    colors = [RED if v < 0 else TEAL for v in vals_b]
    y = np.arange(len(combined))

    ax.barh(y, vals_b, color=colors, height=0.65, zorder=3)
    ax.axvline(0, color="#334155", linewidth=1.0)
    ax.set_yticks(y)
    ax.set_yticklabels(combined["brand_name_clean"], fontsize=9.2)
    ax.set_xlabel("Change in Medicaid Spend, 2020 to 2024 ($ Billions)", fontsize=10)
    ax.set_xlim(vals_b.min() * 1.28, vals_b.max() * 1.24)
    ax.set_title("Biggest Dollar Gainers and Decliners (2020 to 2024)", fontsize=13, fontweight="bold", pad=12, color=NAVY)

    for i, val in enumerate(vals_b):
        if val >= 0:
            ax.text(val + 0.05, i, f"+${val:.2f}B", va="center", ha="left", fontsize=8.3, color="#1B665D", fontweight="bold")
        else:
            ax.text(val - 0.05, i, f"-${abs(val):.2f}B", va="center", ha="right", fontsize=8.3, color=RED, fontweight="bold")

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#CBD5E1")
    ax.spines["bottom"].set_color("#CBD5E1")
    ax.grid(axis="x", color=LIGHT_GRAY, linestyle="-", linewidth=0.7, zorder=0)
    ax.set_axisbelow(True)
    fig.text(0.5, 0.01, "Source: CMS Medicaid Spending by Drug (RY26, Overall rows, drugs with $100M+ spend in 2020 or 2024).", ha="center", fontsize=8, color=GRAY)
    plt.tight_layout(rect=[0, 0.03, 1, 0.97])
    fig.savefig(VIZ_DIR / "05_growth_vs_decline_2020_2024.png", dpi=300)
    plt.close(fig)


def write_sheet(wb, name: str, df: pd.DataFrame) -> None:
    ws = wb.create_sheet(title=name)
    header_fill = PatternFill(start_color="1F3B5C", end_color="1F3B5C", fill_type="solid")
    header_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")

    ws.append(list(df.columns))
    for col_idx in range(1, len(df.columns) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    for row in df.itertuples(index=False, name=None):
        ws.append(list(row))

    ws.freeze_panes = "A2"
    ws.row_dimensions[1].height = 24
    for col_idx, col_name in enumerate(df.columns, start=1):
        max_len = max(
            [len(str(col_name))] + [len(str(v)) for v in df[col_name].head(100).tolist()]
        )
        ws.column_dimensions[get_column_letter(col_idx)].width = min(max(max_len + 3, 12), 38)


def build_excel(tables: dict[str, pd.DataFrame]) -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Summary"

    title_font = Font(name="Calibri", size=15, bold=True, color="1F3B5C")
    sub_font = Font(name="Calibri", size=10, italic=True, color="475569")
    hdr_fill = PatternFill(start_color="1F3B5C", end_color="1F3B5C", fill_type="solid")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")

    ws["A1"] = "CMS Medicaid Spending by Drug (2020 to 2024): Executive Summary"
    ws["A1"].font = title_font
    ws["A2"] = "Pre-rebate Medicaid reimbursement amounts from the June 2026 CMS release (18,511 raw rows)."
    ws["A2"].font = sub_font

    kpi_rows = [
        ("Key Metric", "Value", "Notes"),
        ("2020 Total Spend ($B)", "=Yearly_Trend!D2", "672.5M claims, 3,766 active drugs"),
        ("2024 Total Spend ($B)", "=Yearly_Trend!D6", "745.6M claims, 4,774 active drugs"),
        ("4-Year Spend Change ($B)", "=B5-B4", "2020 to 2024 change in pre-rebate spend"),
        ("4-Year Spend Growth (%)", "=(B5-B4)/B4", "Formatted as percentage"),
        ("2024 Branded Spend Share (%)", "=Product_Mix_2024!E2/100", "3,903 branded drug entries"),
        ("2024 Generic Spend Share (%)", "=Product_Mix_2024!E3/100", "871 unbranded/generic drug entries"),
        ("2024 Single-Source Share (%)", "=Competition_2024!E2/100", "3,237 drugs with 1 manufacturer"),
        ("Top 10 Manufacturers Share (%)", "=Concentration_2024!C3/100", "Out of 983 total manufacturers"),
        ("2024 Outlier Flagged Drugs", "=Outlier_Flags!C6", "8.16% of 2024 total spend"),
    ]

    ws.append([])
    for idx, r in enumerate(kpi_rows, start=4):
        ws.cell(row=idx, column=1, value=r[0])
        ws.cell(row=idx, column=2, value=r[1])
        ws.cell(row=idx, column=3, value=r[2])
        if idx == 4:
            for c in range(1, 4):
                cell = ws.cell(row=idx, column=c)
                cell.fill = hdr_fill
                cell.font = hdr_font
                cell.alignment = Alignment(horizontal="center")

    for r in [5, 6, 7]:
        ws.cell(row=r, column=2).number_format = "$#,##0.00\"B\""
    for r in [8, 9, 10, 11, 12]:
        ws.cell(row=r, column=2).number_format = "0.0%"
    ws.cell(row=13, column=2).number_format = "#,##0"

    ws.column_dimensions["A"].width = 34
    ws.column_dimensions["B"].width = 18
    ws.column_dimensions["C"].width = 44

    for sheet_name, df in tables.items():
        write_sheet(wb, sheet_name, df)

    wb.save(REPORTS_DIR / "Medicaid_Pharma_Market_Summary.xlsx")


def main() -> int:
    VIZ_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    q01 = pd.read_csv(SQL_OUT / "q01_yearly_market_summary.csv")
    q02 = pd.read_csv(SQL_OUT / "q02_brand_vs_generic_2024.csv")
    q04 = pd.read_csv(SQL_OUT / "q04_competition_structure_2024.csv")
    q05 = pd.read_csv(SQL_OUT / "q05_top_25_brands_2024.csv")
    q06 = pd.read_csv(SQL_OUT / "q06_top_15_manufacturers_2024.csv")
    q07 = pd.read_csv(SQL_OUT / "q07_manufacturer_concentration_2024.csv")
    q08 = pd.read_csv(SQL_OUT / "q08_top_20_generic_molecules_2024.csv")
    q09 = pd.read_csv(SQL_OUT / "q09_fastest_growing_brands_2020_2024.csv")
    q10 = pd.read_csv(SQL_OUT / "q10_declining_brands_2020_2024.csv")
    q12 = pd.read_csv(SQL_OUT / "q12_outlier_flags_by_year.csv")

    make_chart_1(q01)
    make_chart_2(q02, q04)
    make_chart_3(q05)
    make_chart_4(q06)
    make_chart_5(q09, q10)

    build_excel(
        {
            "Yearly_Trend": q01,
            "Product_Mix_2024": q02,
            "Competition_2024": q04,
            "Top_25_Brands_2024": q05,
            "Top_15_Manufacturers": q06,
            "Concentration_2024": q07,
            "Top_20_Molecules": q08,
            "Growth_Leaders": q09,
            "Decliners": q10,
            "Outlier_Flags": q12,
        }
    )

    print("Created 5 charts in:", VIZ_DIR)
    print("Created Excel workbook:", REPORTS_DIR / "Medicaid_Pharma_Market_Summary.xlsx")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
