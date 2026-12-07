WITH category_metrics AS (

    SELECT
        Category_Level_1 AS Category_ID,
        COUNT(DISTINCT Product_ID) AS Total_Products,
        COUNT(*) AS Total_Records,
        SUM(Normalized_Sales) AS Total_Sales,
        AVG(Stockout_Flag) * 100 AS Stockout_Rate,
        SUM(Stockout_Hours) AS Total_Stockout_Hours

    FROM inventory_daily

    GROUP BY Category_Level_1

),

pareto_metrics AS (

    SELECT
        *,

        ROW_NUMBER() OVER (
            ORDER BY Total_Sales DESC, Category_ID
        ) AS Sales_Rank,

        SUM(Total_Sales) OVER ()
            AS Overall_Sales,

        SUM(Total_Sales) OVER (
            ORDER BY Total_Sales DESC, Category_ID
            ROWS BETWEEN UNBOUNDED PRECEDING
            AND CURRENT ROW
        ) AS Cumulative_Sales

    FROM category_metrics

),

contribution_metrics AS (

    SELECT
        *,

        Total_Sales * 100.0 /
        NULLIF(Overall_Sales, 0)
            AS Sales_Contribution,

        Cumulative_Sales * 100.0 /
        NULLIF(Overall_Sales, 0)
            AS Cumulative_Contribution,

        (Cumulative_Sales - Total_Sales) * 100.0 /
        NULLIF(Overall_Sales, 0)
            AS Previous_Cumulative_Contribution

    FROM pareto_metrics

)

SELECT
    Sales_Rank,
    Category_ID,
    Total_Products,
    Total_Records,

    ROUND(Total_Sales, 2)
        AS Total_Normalized_Sales,

    ROUND(Sales_Contribution, 2)
        AS Sales_Contribution_Pct,

    ROUND(Cumulative_Contribution, 2)
        AS Cumulative_Contribution_Pct,

    ROUND(Stockout_Rate, 2)
        AS Stockout_Rate_Pct,

    Total_Stockout_Hours,

    CASE
        WHEN Previous_Cumulative_Contribution < 80
            THEN 'A'
        WHEN Previous_Cumulative_Contribution < 95
            THEN 'B'
        ELSE 'C'
    END AS ABC_Class

FROM contribution_metrics

ORDER BY Sales_Rank;
