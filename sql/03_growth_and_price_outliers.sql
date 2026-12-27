-- Medicaid Spending by Drug (2020 to 2024): Growth Leaders, Decliners, and Outlier Flags

-- q09_fastest_growing_brands_2020_2024
SELECT
    brand_name_clean,
    generic_name,
    tot_mftr,
    ROUND(COALESCE(tot_spend_2020, 0) / 1e6, 2) AS spend_2020_m,
    ROUND(tot_spend_2024 / 1e6, 2) AS spend_2024_m,
    ROUND((tot_spend_2024 - COALESCE(tot_spend_2020, 0)) / 1e6, 2) AS dollar_change_20_24_m,
    tot_claims_2024,
    ROUND(avg_spend_per_claim_2024, 2) AS avg_spend_per_claim_2024,
    outlier_flag_2024
FROM drug_spending_wide
WHERE is_overall = TRUE
  AND tot_spend_2024 >= 100000000
ORDER BY (tot_spend_2024 - COALESCE(tot_spend_2020, 0)) DESC
LIMIT 20;

-- q10_declining_brands_2020_2024
SELECT
    brand_name_clean,
    generic_name,
    tot_mftr,
    ROUND(tot_spend_2020 / 1e6, 2) AS spend_2020_m,
    ROUND(COALESCE(tot_spend_2024, 0) / 1e6, 2) AS spend_2024_m,
    ROUND((COALESCE(tot_spend_2024, 0) - tot_spend_2020) / 1e6, 2) AS dollar_change_20_24_m,
    ROUND((COALESCE(tot_spend_2024, 0) - tot_spend_2020) * 100.0 / NULLIF(tot_spend_2020, 0), 2) AS pct_change_20_24,
    tot_claims_2024
FROM drug_spending_wide
WHERE is_overall = TRUE
  AND tot_spend_2020 IS NOT NULL
  AND tot_spend_2020 >= 100000000
ORDER BY (COALESCE(tot_spend_2024, 0) - tot_spend_2020) ASC
LIMIT 20;

-- q11_unit_cost_cagr_leaders_2024
SELECT
    brand_name_clean,
    generic_name,
    product_type,
    tot_mftr,
    ROUND(tot_spend_2024 / 1e6, 2) AS spend_2024_m,
    ROUND(avg_spend_per_unit_2020, 2) AS avg_unit_2020,
    ROUND(avg_spend_per_unit_2024, 2) AS avg_unit_2024,
    ROUND(chg_avg_unit_23_24 * 100.0, 2) AS chg_unit_23_24_pct,
    ROUND(cagr_avg_unit_20_24 * 100.0, 2) AS unit_cost_cagr_20_24_pct,
    outlier_flag_2024
FROM drug_spending_wide
WHERE is_overall = TRUE
  AND tot_spend_2024 >= 50000000
  AND cagr_avg_unit_20_24 IS NOT NULL
ORDER BY cagr_avg_unit_20_24 DESC
LIMIT 20;

-- q12_outlier_flags_by_year
SELECT
    year,
    COUNT(*) AS active_drugs,
    SUM(CASE WHEN outlier_flag = 1 THEN 1 ELSE 0 END) AS flagged_drugs,
    ROUND(SUM(CASE WHEN outlier_flag = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS flagged_drug_pct,
    ROUND(SUM(CASE WHEN outlier_flag = 1 THEN tot_spend ELSE 0 END) / 1e9, 2) AS flagged_spend_b,
    ROUND(SUM(CASE WHEN outlier_flag = 1 THEN tot_spend ELSE 0 END) * 100.0 / SUM(tot_spend), 2) AS flagged_spend_pct
FROM drug_spending_annual
WHERE is_overall = TRUE
GROUP BY year
ORDER BY year;
