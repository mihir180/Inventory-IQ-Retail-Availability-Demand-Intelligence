WITH product_metrics AS (

    SELECT
        Product_ID,
        Category_Level_1,
        COUNT(*) AS Total_Records,
        COUNT(DISTINCT Store_ID) AS Total_Stores,
        SUM(Normalized_Sales) AS Total_Normalized_Sales,
        AVG(Stockout_Flag) * 100 AS Stockout_Rate,
        SUM(Stockout_Hours) AS Total_Stockout_Hours,
        AVG(Stockout_Hours) AS Average_Stockout_Hours

    FROM inventory_daily

    GROUP BY Product_ID, Category_Level_1

    HAVING COUNT(*) >= 100

)

SELECT
    Product_ID,
    Category_Level_1,
    Total_Records,
    Total_Stores,

    ROUND(Total_Normalized_Sales, 2)
        AS Total_Normalized_Sales,

    ROUND(Stockout_Rate, 2)
        AS Stockout_Rate_Pct,

    Total_Stockout_Hours,

    ROUND(Average_Stockout_Hours, 2)
        AS Average_Stockout_Hours,

    CASE
        WHEN Stockout_Rate >= 60 THEN 'Critical'
        WHEN Stockout_Rate >= 45 THEN 'High'
        WHEN Stockout_Rate >= 30 THEN 'Moderate'
        ELSE 'Low'
    END AS Risk_Level

FROM product_metrics

ORDER BY Stockout_Rate DESC,
         Total_Stockout_Hours DESC

LIMIT 30;
