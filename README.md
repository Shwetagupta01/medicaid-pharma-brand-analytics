# Pharma Brand Performance and Competitive Market Analytics (CMS Medicaid, 2020 to 2024)

This project analyzes US Medicaid prescription drug spending from 2020 to 2024 using the public CMS **Medicaid Spending by Drug** dataset (`DSD_MCD_RY26_P06_V20_D24_BGM.csv`, `18,511` raw rows). Using Python, DuckDB, SQLite, SQL, Excel, and Power BI-ready tables, I built a clean workflow to examine yearly spending trends, branded vs. generic market share, manufacturer competition, top brands, and price outlier flags.

---

## Questions Answered

1. **Five-Year Spending Trend:** How did total Medicaid drug spending, claim volume, and average cost per claim change between 2020 and 2024?
2. **Branded vs. Generic Share:** How much of total spending and prescription volume comes from branded drugs compared to generic or unbranded drugs?
3. **Manufacturer Competition:** How do single-source drugs (1 manufacturer) compare with drugs that have multiple competing manufacturers (2 to 4, 5 to 10, and 11+)?
4. **Top Brands and Manufacturers:** Which brands and pharmaceutical companies lead Medicaid spending in 2024, and how concentrated is the market?
5. **Growth, Decline, and Outliers:** Which drugs gained or lost the most dollar spend from 2020 to 2024, and how many drugs carry CMS outlier flags?

---

## Key Summary Numbers

| Metric | Value | Notes |
| :--- | :---: | :--- |
| **Raw Dataset Size** | `18,511` rows / `36` columns | `4,774` `Overall` summary rows + `13,737` manufacturer rows (`983` manufacturers). |
| **2020 Total Spend** | **$76.42B** (`672.5M` claims) | `$113.63` average spend per claim across `3,766` active drugs. |
| **2023 Peak Spend** | **$112.31B** (`781.6M` claims) | `$143.69` average spend per claim across `4,459` active drugs. |
| **2024 Total Spend** | **$111.28B** (`745.6M` claims) | Down `-0.92%` YoY as claims fell `-4.61%`; avg spend per claim rose to **`$149.25`**. |
| **Branded vs. Generic (2024)** | **90.19%** vs. **9.81%** of spend | Branded: `$100.36B` (`33.0%` of claims, `$407.87/claim`). Generic: `$10.92B` (`67.0%`, `$21.86/claim`). |
| **Single-Source Share (2024)** | **82.65%** of spend (`$91.97B`) | `3,237` drugs with 1 manufacturer (`$963.88/claim`) vs. `319` drugs with 11+ (`$20.87/claim`). |
| **Top 10 Manufacturers (2024)** | **39.23%** of spend (`$43.65B`) | Top 5 hold `25.14%`; Top 25 hold `62.96%`; Top 50 hold `75.74%`. |
| **CMS Outlier Flags (2024)** | **`1,738` drugs (`36.41%`)** | Covers **`$9.08B` (`8.16%`)** of 2024 total spend, up from `1,085` drugs in 2020. |

---

## Project Workflow

```mermaid
flowchart LR
    RAW["CMS Medicaid Spending by Drug (2020 to 2024, 18,511 rows)"] --> CLEAN["DuckDB & SQLite Tables (Exact types, cleaned * markers, Overall separation)"]
    CLEAN --> SQL["12 SQL Queries (3 files, exported to CSV)"]
    CLEAN --> PBI["Power BI Star Schema (5 CSV tables + DAX notes)"]
    SQL --> VIZ["5 Charts (PNG, 300 DPI)"]
    SQL --> XLSX["Excel Summary Workbook (11 tabs, live formulas)"]
    VIZ --> PPTX["Summary Presentation (PPTX)"]
```

---

## Charts and Main Takeaways

### 1. Yearly Spend, Claims, and Average Cost per Claim (2020 to 2024)
Pre-rebate Medicaid spending grew from `$76.42B` in 2020 to `$112.31B` in 2023, then dipped slightly to `$111.28B` in 2024 as total claims fell from `781.6M` to `745.6M`. Average spend per claim climbed steadily every year from `$113.63` to `$149.25`.

![Yearly Medicaid Spend and Claims Trend](visualizations/01_yearly_spend_and_claims_2020_2024.png)

### 2. Branded vs. Generic Share and Manufacturer Competition (2024)
Branded drugs represent `90.19%` of total spend on `33.0%` of claims, while generic and unbranded drugs cover `67.0%` of claims for `9.81%` of spend. Single-source drugs (1 manufacturer) drive `82.65%` of total spend at `$963.88` per claim, compared with `$20.87` per claim for drugs with 11 or more manufacturers.

![Brand vs Generic and Competition Structure](visualizations/02_brand_vs_generic_and_competition_2024.png)

### 3. Top 15 Medicaid Drugs in 2024 (Compared to 2020)
The highest-spending drugs in 2024 are led by *Humira(Cf) Pen* (`$3.45B`), *Ozempic* (`$3.41B`), *Biktarvy* (`$3.22B`), *Jardiance* (`$2.24B`), and *Trulicity* (`$2.17B`), followed by newer high-growth launches such as *Wegovy* (`$1.24B`) and *Mounjaro* (`$0.99B`).

![Top 15 Brands in 2024](visualizations/03_top_15_brands_2024.png)

### 4. Top 15 Pharmaceutical Manufacturers (2024)
After cleaning trailing `*` footnote markers from manufacturer names, AbbVie US LLC leads 2024 Medicaid spending at `$7.61B` (`6.8%` share), followed by Novo Nordisk (`$6.30B`, `5.7%`), Eli Lilly & Co. (`$5.68B`, `5.1%`), Gilead Sciences (`$4.71B`, `4.2%`), and Janssen Pharm. (`$3.69B`, `3.3%`).

![Top 15 Manufacturers in 2024](visualizations/04_top_15_manufacturers_2024.png)

### 5. Biggest Dollar Gainers and Decliners (2020 to 2024)
From 2020 to 2024, the largest dollar gains came from *Ozempic* (`+$3.14B`), *Jardiance* (`+$1.78B`), *Humira(Cf) Pen* (`+$1.69B`), *Dupixent Pen* (`+$1.63B`), and *Trulicity* (`+$1.57B`). The steepest drops were seen in *Latuda* (`-$1.47B`, `-97.66%`), *Flovent HFA* (`-$0.69B`, `-97.14%`), and older insulin pens such as *Lantus Solostar* (`-$0.50B`) and *Basaglar Kwikpen U-100* (`-$0.45B`).

![Growth vs Decline 2020 to 2024](visualizations/05_growth_vs_decline_2020_2024.png)

---

## Repository Structure

```plaintext
medicaid-pharma-brand-analytics/
├── data/
│   ├── raw/                     # Downloaded CMS mirror files and source manifest (raw data gitignored)
│   └── processed/
│       ├── powerbi_star_schema/ # 5 cleaned CSV tables for Power BI
│       └── sql_outputs/         # 12 exported SQL result CSVs (q01 to q12)
├── powerbi/
│   └── DAX_Measures.md          # Power BI relationship guide and starter DAX measures
├── reports/
│   ├── Medicaid_Pharma_Market_Summary.xlsx
│   └── Medicaid_Pharma_Market_Presentation.pptx
├── scripts/
│   ├── 00_acquire_medicaid_mirrors.py
│   ├── 01_inspect_raw_data.py
│   ├── 02_build_clean_warehouse.py
│   ├── 03_run_sql_analytics.py
│   ├── 04_generate_charts_and_excel.py
│   └── 05_generate_presentation.py
├── sql/
│   ├── 01_market_trends_and_mix.sql
│   ├── 02_brands_and_manufacturers.sql
│   └── 03_growth_and_price_outliers.sql
├── visualizations/              # 5 exported PNG charts (300 DPI)
├── .gitignore
├── README.md
└── requirements.txt
```

---

## Data Source, Notes, and Limitations

* **Source and mirror:** Direct requests to `data.cms.gov` currently return HTTP 403 from some regions, including India. `00_acquire_medicaid_mirrors.py` downloads an exact copy of the June 2026 CMS release (`be64fce3-e835-4589-b46b-024198e524a6`) from the public Hugging Face mirror `Nason/cms-drug-spending-database` and checks its SHA-256 hash (`29294c174ee7ad6cbe97008b85af3f2887ff2600e6bb95503064fd5f27ae6624`).
* **Pre-rebate amounts:** Medicaid spending reported by CMS reflects amounts reimbursed before Medicaid Drug Rebate Program rebates. Net spending after rebates is lower.
* **No beneficiary counts:** Unlike Medicare Part D, CMS does not publish patient/beneficiary counts in the Medicaid Spending by Drug file.
* **No double counting:** `Overall` summary rows (`is_overall = TRUE`) are kept separate from manufacturer rows (`is_overall = FALSE`). Yearly totals reconcile with a `$0.00` difference in every year from 2020 to 2024.
* **Derived `product_type`:** Because this CMS file does not include a brand/generic column, drugs are labeled `Generic / Unbranded` when the cleaned brand name matches the generic name (case-insensitive), and `Branded` otherwise.
* **CMS `*` footnote markers:** Trailing `*` characters are stripped in `brand_name_clean` and `mftr_name_clean`, while raw values remain preserved in `brand_name_raw` and `mftr_name_raw`.

---

## How to Run

```bash
pip install -r requirements.txt
python scripts/00_acquire_medicaid_mirrors.py
python scripts/01_inspect_raw_data.py
python scripts/02_build_clean_warehouse.py
python scripts/03_run_sql_analytics.py
python scripts/04_generate_charts_and_excel.py
python scripts/05_generate_presentation.py
```
