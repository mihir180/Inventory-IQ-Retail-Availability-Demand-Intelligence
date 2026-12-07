WITH promotion_metrics AS (

    SELECT
        Category_Level_1 AS Category_ID,

        COUNT(*) FILTER (
            WHERE Promotion_Flag = 1
        ) AS Promotion_Records,

        COUNT(*) FILTER (
            WHERE Promotion_Flag = 0
        ) AS Non_Promotion_Records,

        AVG(Normalized_Sales) FILTER (
            WHERE Promotion_Flag = 1
        ) AS Promotion_Avg_Sales,

        AVG(Normalized_Sales) FILTER (
            WHERE Promotion_Flag = 0
        ) AS Non_Promotion_Avg_Sales,

        AVG(Stockout_Flag) FILTER (
            WHERE Promotion_Flag = 1
        ) * 100 AS Promotion_Stockout_Rate,

        AVG(Stockout_Flag) FILTER (
            WHERE Promotion_Flag = 0
        ) * 100 AS Non_Promotion_Stockout_Rate

    FROM inventory_daily

    GROUP BY Category_Level_1

)

SELECT
    Category_ID,
    Promotion_Records,
    Non_Promotion_Records,

    ROUND(Promotion_Avg_Sales, 4)
        AS Promotion_Avg_Sales,

    ROUND(Non_Promotion_Avg_Sales, 4)
        AS Non_Promotion_Avg_Sales,

    ROUND(
        (Promotion_Avg_Sales -
         Non_Promotion_Avg_Sales) /
        NULLIF(Non_Promotion_Avg_Sales, 0) * 100,
        2
    ) AS Observed_Sales_Difference_Pct,

    ROUND(Promotion_Stockout_Rate, 2)
        AS Promotion_Stockout_Rate,

    ROUND(Non_Promotion_Stockout_Rate, 2)
        AS Non_Promotion_Stockout_Rate,

    ROUND(
        Promotion_Stockout_Rate -
        Non_Promotion_Stockout_Rate, 2
    ) AS Stockout_Difference_PP

FROM promotion_metrics

WHERE Promotion_Records >= 100
  AND Non_Promotion_Records >= 100

ORDER BY Observed_Sales_Difference_Pct DESC
NULLS LAST;
