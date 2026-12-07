WITH daily_metrics AS (

    SELECT
        CAST(Date AS DATE) AS Sales_Date,
        COUNT(*) AS Total_Records,
        SUM(Normalized_Sales) AS Daily_Sales,
        AVG(Stockout_Flag) * 100 AS Stockout_Rate

    FROM inventory_daily

    GROUP BY CAST(Date AS DATE)

),

previous_metrics AS (

    SELECT
        *,

        LAG(Daily_Sales, 1) OVER (
            ORDER BY Sales_Date
        ) AS Previous_Day_Sales,

        LAG(Daily_Sales, 7) OVER (
            ORDER BY Sales_Date
        ) AS Previous_Week_Sales,

        LAG(Stockout_Rate, 1) OVER (
            ORDER BY Sales_Date
        ) AS Previous_Day_Stockout_Rate

    FROM daily_metrics

)

SELECT
    Sales_Date,
    Total_Records,

    ROUND(Daily_Sales, 2)
        AS Daily_Normalized_Sales,

    ROUND(Previous_Day_Sales, 2)
        AS Previous_Day_Sales,

    ROUND(
        (Daily_Sales - Previous_Day_Sales) /
        NULLIF(Previous_Day_Sales, 0) * 100,
        2
    ) AS DoD_Growth_Pct,

    ROUND(Previous_Week_Sales, 2)
        AS Previous_Week_Sales,

    ROUND(
        (Daily_Sales - Previous_Week_Sales) /
        NULLIF(Previous_Week_Sales, 0) * 100,
        2
    ) AS Same_Weekday_Growth_Pct,

    ROUND(Stockout_Rate, 2)
        AS Stockout_Rate_Pct,

    ROUND(
        Stockout_Rate - Previous_Day_Stockout_Rate,
        2
    ) AS Stockout_Change_PP

FROM previous_metrics

ORDER BY Sales_Date;
