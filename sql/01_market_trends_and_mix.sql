-- Medicaid Spending by Drug (2020 to 2024): Market Trends and Product Mix
-- Note: Uses is_overall = TRUE to avoid double counting individual manufacturer rows.

-- q01_yearly_market_summary
WITH yearly AS (
    SELECT
        year,
        COUNT(*) AS active_drugs,
        ROUND(SUM(tot_spend), 2) AS total_spend,
        SUM(tot_claims) AS total_claims,
        ROUND(SUM(tot_spend) / NULLIF(SUM(tot_claims), 0), 2) AS avg_spend_per_claim
    FROM drug_spending_annual
    WHERE is_overall = TRUE
    GROUP BY year
)
SELECT
    year,
    active_drugs,
    total_spend,
    ROUND(total_spend / 1e9, 2) AS total_spend_b,
    ROUND((total_spend - LAG(total_spend) OVER (ORDER BY year)) * 100.0 / NULLIF(LAG(total_spend) OVER (ORDER BY year), 0), 2) AS spend_yoy_pct,
    total_claims,
    ROUND((total_claims - LAG(total_claims) OVER (ORDER BY year)) * 100.0 / NULLIF(LAG(total_claims) OVER (ORDER BY year), 0), 2) AS claims_yoy_pct,
    avg_spend_per_claim
FROM yearly
ORDER BY year;

-- q02_brand_vs_generic_2024
WITH base AS (
    SELECT
        product_type,
        COUNT(*) AS drug_count,
        ROUND(SUM(tot_spend), 2) AS total_spend,
        SUM(tot_claims) AS total_claims
    FROM drug_spending_annual
    WHERE is_overall = TRUE AND year = 2024
    GROUP BY product_type
)
SELECT
    product_type,
    drug_count,
    total_spend,
    ROUND(total_spend / 1e9, 2) AS total_spend_b,
    ROUND(total_spend * 100.0 / SUM(total_spend) OVER (), 2) AS spend_share_pct,
    total_claims,
    ROUND(total_claims * 100.0 / SUM(total_claims) OVER (), 2) AS claims_share_pct,
    ROUND(total_spend / NULLIF(total_claims, 0), 2) AS avg_spend_per_claim
FROM base
ORDER BY total_spend DESC;

-- q03_brand_vs_generic_trend
SELECT
    year,
    product_type,
    COUNT(*) AS drug_count,
    ROUND(SUM(tot_spend) / 1e9, 2) AS total_spend_b,
    SUM(tot_claims) AS total_claims,
    ROUND(SUM(tot_spend) / NULLIF(SUM(tot_claims), 0), 2) AS avg_spend_per_claim
FROM drug_spending_annual
WHERE is_overall = TRUE
GROUP BY year, product_type
ORDER BY year, product_type;

-- q04_competition_structure_2024
WITH base AS (
    SELECT
        competition_group,
        COUNT(*) AS drug_count,
        ROUND(SUM(tot_spend), 2) AS total_spend,
        SUM(tot_claims) AS total_claims
    FROM drug_spending_annual
    WHERE is_overall = TRUE AND year = 2024
    GROUP BY competition_group
)
SELECT
    competition_group,
    drug_count,
    total_spend,
    ROUND(total_spend / 1e9, 2) AS total_spend_b,
    ROUND(total_spend * 100.0 / SUM(total_spend) OVER (), 2) AS spend_share_pct,
    total_claims,
    ROUND(total_claims * 100.0 / SUM(total_claims) OVER (), 2) AS claims_share_pct,
    ROUND(total_spend / NULLIF(total_claims, 0), 2) AS avg_spend_per_claim
FROM base
ORDER BY total_spend DESC;
