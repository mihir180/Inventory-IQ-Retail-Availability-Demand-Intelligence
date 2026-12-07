WITH product_metrics AS (
    SELECT
        Store_ID,
        Product_ID,
        COUNT(*) AS Total_Records,
        AVG(Stockout_Flag) AS Stockout_Rate
    FROM inventory_daily
    WHERE Store_ID = 4
    GROUP BY Store_ID, Product_ID
),
ranked_products AS (
    SELECT
        *,
        DENSE_RANK() OVER (
            PARTITION BY Store_ID
            ORDER BY ROUND(Stockout_Rate, 6) DESC
        ) AS Rank_Within_Store
    FROM product_metrics
)
SELECT
    Store_ID,
    Product_ID,
    Total_Records,
    ROUND(Stockout_Rate * 100, 2) AS Stockout_Rate_Pct,
    Rank_Within_Store
FROM ranked_products
ORDER BY Rank_Within_Store, Product_ID
LIMIT 10;