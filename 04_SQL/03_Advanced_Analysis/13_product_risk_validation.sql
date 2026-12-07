WITH product_risk AS (
    SELECT
        Product_ID,
        COUNT(*) AS Total_Records,
        AVG(Stockout_Flag) * 100 AS Stockout_Rate
    FROM inventory_daily
    GROUP BY Product_ID
),
risk_classification AS (
    SELECT *,
        CASE
            WHEN Stockout_Rate >= 60 THEN 'Critical'
            WHEN Stockout_Rate >= 45 THEN 'High'
            WHEN Stockout_Rate >= 30 THEN 'Moderate'
            ELSE 'Low'
        END AS Risk_Level
    FROM product_risk
)
SELECT
    Risk_Level,
    COUNT(*) AS Total_Products,
    ROUND(MIN(Stockout_Rate), 2) AS Min_Rate,
    ROUND(MAX(Stockout_Rate), 2) AS Max_Rate
FROM risk_classification
GROUP BY Risk_Level
ORDER BY Min_Rate DESC;