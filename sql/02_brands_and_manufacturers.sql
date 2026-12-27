-- Medicaid Spending by Drug (2020 to 2024): Top Brands, Manufacturers, and Molecules

-- q05_top_25_brands_2024
WITH total_24 AS (
    SELECT SUM(tot_spend_2024) AS mkt_spend_2024
    FROM drug_spending_wide
    WHERE is_overall = TRUE
)
SELECT
    ROW_NUMBER() OVER (ORDER BY tot_spend_2024 DESC) AS rank_2024,
    brand_name_clean,
    generic_name,
    product_type,
    tot_mftr,
    ROUND(tot_spend_2020 / 1e6, 2) AS spend_2020_m,
    ROUND(tot_spend_2023 / 1e6, 2) AS spend_2023_m,
    ROUND(tot_spend_2024 / 1e6, 2) AS spend_2024_m,
    ROUND(tot_spend_2024 * 100.0 / t.mkt_spend_2024, 2) AS spend_share_2024_pct,
    ROUND((tot_spend_2024 - tot_spend_2023) * 100.0 / NULLIF(tot_spend_2023, 0), 2) AS spend_yoy_23_24_pct,
    tot_claims_2024,
    ROUND(avg_spend_per_claim_2024, 2) AS avg_spend_per_claim_2024,
    ROUND(cagr_avg_unit_20_24 * 100.0, 2) AS unit_cost_cagr_20_24_pct,
    outlier_flag_2024
FROM drug_spending_wide, total_24 t
WHERE is_overall = TRUE
ORDER BY tot_spend_2024 DESC
LIMIT 25;

-- q06_top_15_manufacturers_2024
WITH mftr_totals AS (
    SELECT
        mftr_name_clean,
        COUNT(*) AS product_rows,
        COUNT(*) FILTER (WHERE tot_spend_2024 IS NOT NULL) AS active_products_2024,
        ROUND(SUM(COALESCE(tot_spend_2020, 0)), 2) AS spend_2020,
        ROUND(SUM(COALESCE(tot_spend_2023, 0)), 2) AS spend_2023,
        ROUND(SUM(COALESCE(tot_spend_2024, 0)), 2) AS spend_2024,
        SUM(COALESCE(tot_claims_2024, 0)) AS claims_2024
    FROM drug_spending_wide
    WHERE is_overall = FALSE
    GROUP BY mftr_name_clean
)
SELECT
    ROW_NUMBER() OVER (ORDER BY spend_2024 DESC) AS rank_2024,
    mftr_name_clean,
    active_products_2024,
    ROUND(spend_2020 / 1e9, 2) AS spend_2020_b,
    ROUND(spend_2023 / 1e9, 2) AS spend_2023_b,
    ROUND(spend_2024 / 1e9, 2) AS spend_2024_b,
    ROUND(spend_2024 * 100.0 / SUM(spend_2024) OVER (), 2) AS mkt_share_2024_pct,
    ROUND((spend_2024 - spend_2023) * 100.0 / NULLIF(spend_2023, 0), 2) AS yoy_23_24_pct,
    claims_2024,
    ROUND(spend_2024 / NULLIF(claims_2024, 0), 2) AS avg_spend_per_claim_2024
FROM mftr_totals
ORDER BY spend_2024 DESC
LIMIT 15;

-- q07_manufacturer_concentration_2024
WITH ranked AS (
    SELECT
        mftr_name_clean,
        SUM(COALESCE(tot_spend_2024, 0)) AS spend_2024,
        ROW_NUMBER() OVER (ORDER BY SUM(COALESCE(tot_spend_2024, 0)) DESC) AS rnk
    FROM drug_spending_wide
    WHERE is_overall = FALSE
    GROUP BY mftr_name_clean
),
tot AS (
    SELECT SUM(spend_2024) AS total_spend FROM ranked
)
SELECT 'Top 5 Manufacturers' AS group_name, ROUND(SUM(spend_2024) / 1e9, 2) AS spend_2024_b, ROUND(SUM(spend_2024) * 100.0 / MAX(t.total_spend), 2) AS spend_share_pct FROM ranked, tot t WHERE rnk <= 5
UNION ALL
SELECT 'Top 10 Manufacturers', ROUND(SUM(spend_2024) / 1e9, 2), ROUND(SUM(spend_2024) * 100.0 / MAX(t.total_spend), 2) FROM ranked, tot t WHERE rnk <= 10
UNION ALL
SELECT 'Top 25 Manufacturers', ROUND(SUM(spend_2024) / 1e9, 2), ROUND(SUM(spend_2024) * 100.0 / MAX(t.total_spend), 2) FROM ranked, tot t WHERE rnk <= 25
UNION ALL
SELECT 'Top 50 Manufacturers', ROUND(SUM(spend_2024) / 1e9, 2), ROUND(SUM(spend_2024) * 100.0 / MAX(t.total_spend), 2) FROM ranked, tot t WHERE rnk <= 50;

-- q08_top_20_generic_molecules_2024
SELECT
    ROW_NUMBER() OVER (ORDER BY SUM(tot_spend_2024) DESC) AS rank_2024,
    generic_name,
    COUNT(*) AS brand_entries,
    ROUND(SUM(COALESCE(tot_spend_2020, 0)) / 1e9, 2) AS spend_2020_b,
    ROUND(SUM(tot_spend_2024) / 1e9, 2) AS spend_2024_b,
    ROUND(SUM(tot_spend_2024) * 100.0 / (SELECT SUM(tot_spend_2024) FROM drug_spending_wide WHERE is_overall = TRUE), 2) AS spend_share_pct,
    SUM(tot_claims_2024) AS claims_2024,
    ROUND(SUM(tot_spend_2024) / NULLIF(SUM(tot_claims_2024), 0), 2) AS avg_spend_per_claim_2024
FROM drug_spending_wide
WHERE is_overall = TRUE
GROUP BY generic_name
ORDER BY spend_2024_b DESC
LIMIT 20;
