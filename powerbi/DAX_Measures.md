# Power BI Dashboard Build Guide and DAX Measures

This guide walks through building `Medicaid_Pharma_Market.pbix` in Power BI Desktop using the five cleaned CSV tables in `data/processed/powerbi_star_schema/` and the theme file `powerbi/medicaid_theme.json`.

## 1. Load the Data

1. Open **Power BI Desktop**.
2. Click **Get data** -> **Text/CSV** and import these five files from `data/processed/powerbi_star_schema/`:
   - `dim_drugs.csv`
   - `dim_manufacturers.csv`
   - `dim_year.csv`
   - `fact_drug_annual.csv` (Overall summary rows only, 2020 to 2024)
   - `fact_manufacturer_annual.csv` (Manufacturer rows only, 2020 to 2024)
3. Open **Transform data** (Power Query) and confirm column types:
   - `drug_id`, `mftr_id`, `year`, `tot_mftr`, `tot_claims`, `outlier_flag`: Whole Number
   - `tot_spend`, `tot_dosage_units`, `avg_spend_per_unit`, `avg_spend_per_claim`, `cagr_avg_unit_20_24`: Decimal Number
   - Click **Close & Apply**.

## 2. Apply the Color Theme

1. Go to **View** -> **Themes** dropdown -> **Browse for themes**.
2. Select `powerbi/medicaid_theme.json`.

## 3. Build Model Relationships

Go to **Model view** and create these five one-to-many (single-direction) relationships:

| From (1 side) | To (* side) |
| :--- | :--- |
| `dim_drugs[drug_id]` | `fact_drug_annual[drug_id]` |
| `dim_year[year]` | `fact_drug_annual[year]` |
| `dim_drugs[drug_id]` | `fact_manufacturer_annual[drug_id]` |
| `dim_manufacturers[mftr_id]` | `fact_manufacturer_annual[mftr_id]` |
| `dim_year[year]` | `fact_manufacturer_annual[year]` |

Tip: Do not mix `fact_drug_annual` and `fact_manufacturer_annual` totals inside the same visual. Use `fact_drug_annual` for market totals and brand views, and `fact_manufacturer_annual` whenever slicing by manufacturer.

## 4. Create a Measures Table and Add DAX

1. Click **Enter data**, name the table `_Measures`, and load it.
2. Create these measures inside `_Measures`:

```dax
Total Spend (Overall) =
SUM ( fact_drug_annual[tot_spend] )

Total Claims (Overall) =
SUM ( fact_drug_annual[tot_claims] )

Avg Spend per Claim =
DIVIDE ( [Total Spend (Overall)], [Total Claims (Overall)] )

Active Drugs =
DISTINCTCOUNT ( fact_drug_annual[drug_id] )

Spend YoY % =
VAR CurrentSpend = [Total Spend (Overall)]
VAR PriorSpend =
    CALCULATE ( [Total Spend (Overall)], dim_year[year] = MAX ( dim_year[year] ) - 1 )
RETURN
    DIVIDE ( CurrentSpend - PriorSpend, PriorSpend )

Spend 2020 =
CALCULATE ( [Total Spend (Overall)], dim_year[year] = 2020 )

Spend 2024 =
CALCULATE ( [Total Spend (Overall)], dim_year[year] = 2024 )

Spend Change 2020 to 2024 =
[Spend 2024] - [Spend 2020]

Outlier Drug Count =
CALCULATE (
    DISTINCTCOUNT ( fact_drug_annual[drug_id] ),
    fact_drug_annual[outlier_flag] = 1
)

Outlier Share % =
DIVIDE ( [Outlier Drug Count], [Active Drugs] )

Total Spend (Mftr View) =
SUM ( fact_manufacturer_annual[tot_spend] )

Total Claims (Mftr View) =
SUM ( fact_manufacturer_annual[tot_claims] )

Mftr Market Share % =
DIVIDE (
    [Total Spend (Mftr View)],
    CALCULATE ( [Total Spend (Mftr View)], ALL ( dim_manufacturers ) )
)
```

Format currency measures as `$` with 1 or 2 decimals, counts as whole numbers with commas, and percentages as `0.0%`.

## 5. Build the 4 Report Pages

### Page 1: Market Overview
* **Top slicer:** `dim_year[year]` (set to Dropdown or Tile, default `2024`).
* **KPI Cards:** `Total Spend (Overall)`, `Total Claims (Overall)`, `Avg Spend per Claim`, `Active Drugs`, `Outlier Drug Count`.
* **Clustered column chart:** Axis `dim_year[year]`, Values `Total Spend (Overall)` (turn off the Year slicer interaction on this chart via **Format -> Edit interactions** so all 5 years always show).
* **Line and clustered column chart:** Axis `dim_year[year]`, Column `Total Claims (Overall)`, Line `Avg Spend per Claim`.
* **100% stacked bar chart:** Axis `dim_drugs[product_type]`, Values `Total Spend (Overall)` and `Total Claims (Overall)`.

### Page 2: Brands and Competition
* **Slicers:** `dim_drugs[product_type]`, `dim_drugs[competition_group]`, `dim_year[year]` (default `2024`).
* **Clustered bar chart:** Axis `dim_drugs[brand_name_clean]`, Values `Total Spend (Overall)`, filter Top N = `15` by `Total Spend (Overall)`.
* **Clustered bar chart:** Axis `dim_drugs[competition_group]`, Values `Total Spend (Overall)` and `Total Claims (Overall)`.
* **Detail table:** `brand_name_clean`, `generic_name`, `product_type`, `tot_mftr`, `Total Spend (Overall)`, `Total Claims (Overall)`, `Avg Spend per Claim`.

### Page 3: Manufacturers
* **Slicer:** `dim_year[year]` (default `2024`).
* **KPI Cards:** `Total Spend (Mftr View)`, `Total Claims (Mftr View)`, distinct count of `dim_manufacturers[mftr_id]`.
* **Clustered bar chart:** Axis `dim_manufacturers[mftr_name_clean]`, Values `Total Spend (Mftr View)`, filter Top N = `15`.
* **Table:** `mftr_name_clean`, `Total Spend (Mftr View)`, `Mftr Market Share %`, `Total Claims (Mftr View)`, `active_products_2024`.

### Page 4: Growth and Outliers
* **Top gainers bar chart:** Axis `dim_drugs[brand_name_clean]`, Values `Spend Change 2020 to 2024`, filter Top N = `10` (with `Spend 2024 >= 100000000`).
* **Top decliners bar chart:** Axis `dim_drugs[brand_name_clean]`, Values `Spend Change 2020 to 2024`, filter Bottom N = `10` (with `Spend 2020 >= 100000000`).
* **Column chart:** Axis `dim_year[year]`, Values `Outlier Drug Count`.
* **Line chart:** Axis `dim_year[year]`, Values `Outlier Share %`.

## 6. Quick Check Before Saving

With `year = 2024` selected, verify these numbers match the SQL outputs:
* `Total Spend (Overall)`: **$111.28B**
* `Total Claims (Overall)`: **745.6M**
* `Avg Spend per Claim`: **$149.25**
* `Active Drugs`: **4,774**
* `Outlier Drug Count`: **1,738** (`36.4%`)
* `Total Spend (Mftr View)` (AbbVie US LLC): **$7.61B** (`6.8%`)

Save the file as `Project 2/Medicaid_Pharma_Market.pbix`.
