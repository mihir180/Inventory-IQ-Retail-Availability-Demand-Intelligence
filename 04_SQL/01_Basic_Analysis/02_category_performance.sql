SELECT
    Category_Level_1 AS Category_ID,

    COUNT(*) AS Total_Records,

    COUNT(DISTINCT Product_ID) AS Total_Products,

    ROUND(SUM(Normalized_Sales), 2)
        AS Total_Normalized_Sales,

    ROUND(AVG(Normalized_Sales), 4)
        AS Average_Normalized_Sales,

    SUM(Stockout_Flag) AS Stockout_Records,

    ROUND(AVG(Stockout_Flag) * 100, 2)
        AS Stockout_Rate_Pct,

    ROUND(AVG(Stockout_Hours), 2)
        AS Average_Stockout_Hours

FROM inventory_daily

GROUP BY Category_Level_1

ORDER BY Total_Normalized_Sales DESC;