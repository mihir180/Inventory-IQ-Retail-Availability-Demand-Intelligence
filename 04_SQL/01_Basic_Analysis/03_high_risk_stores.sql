SELECT
    City_ID,
    Store_ID,

    COUNT(*) AS Total_Records,

    COUNT(DISTINCT Product_ID)
        AS Total_Products,

    SUM(Stockout_Flag)
        AS Stockout_Records,

    ROUND(AVG(Stockout_Flag) * 100, 2)
        AS Stockout_Rate_Pct,

    SUM(Stockout_Hours)
        AS Total_Stockout_Hours,

    ROUND(AVG(Stockout_Hours), 2)
        AS Average_Stockout_Hours

FROM inventory_daily

GROUP BY City_ID, Store_ID

HAVING COUNT(*) >= 1000

ORDER BY Stockout_Rate_Pct DESC,
         Stockout_Records DESC

LIMIT 20;