WITH city_metrics AS (

    SELECT
        City_ID,
        COUNT(*) AS Total_Records,
        COUNT(DISTINCT Store_ID) AS Total_Stores,
        COUNT(DISTINCT Product_ID) AS Total_Products,
        SUM(Normalized_Sales) AS Total_Normalized_Sales,
        AVG(Normalized_Sales) AS Average_Sales,
        AVG(Stockout_Flag) * 100 AS Stockout_Rate,
        AVG(Stockout_Hours) AS Average_Stockout_Hours

    FROM inventory_daily

    GROUP BY City_ID

),

overall_metrics AS (

    SELECT
        AVG(Stockout_Flag) * 100
            AS Overall_Stockout_Rate

    FROM inventory_daily

)

SELECT
    c.City_ID,
    c.Total_Records,
    c.Total_Stores,
    c.Total_Products,

    ROUND(c.Total_Normalized_Sales, 2)
        AS Total_Normalized_Sales,

    ROUND(c.Average_Sales, 4)
        AS Average_Sales,

    ROUND(c.Stockout_Rate, 2)
        AS Stockout_Rate_Pct,

    ROUND(o.Overall_Stockout_Rate, 2)
        AS Overall_Benchmark_Pct,

    ROUND(
        c.Stockout_Rate - o.Overall_Stockout_Rate, 2
    ) AS Benchmark_Difference_PP,

    ROUND(c.Average_Stockout_Hours, 2)
        AS Average_Stockout_Hours,

    CASE
        WHEN c.Stockout_Rate > o.Overall_Stockout_Rate
            THEN 'Above Benchmark - Higher Risk'
        WHEN c.Stockout_Rate < o.Overall_Stockout_Rate
            THEN 'Below Benchmark - Lower Risk'
        ELSE 'At Benchmark'
    END AS Performance_Status

FROM city_metrics c

CROSS JOIN overall_metrics o

ORDER BY c.Stockout_Rate DESC;
