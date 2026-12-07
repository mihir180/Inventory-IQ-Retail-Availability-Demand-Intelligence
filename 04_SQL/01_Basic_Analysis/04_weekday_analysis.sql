SELECT
    DAYOFWEEK(Date) AS Day_Number,
    DAYNAME(Date) AS Day_Name,

    COUNT(DISTINCT Date) AS Number_Of_Days,

    COUNT(*) AS Total_Records,

    ROUND(SUM(Normalized_Sales), 2)
        AS Total_Normalized_Sales,

    ROUND(
        SUM(Normalized_Sales) /
        COUNT(DISTINCT Date), 2
    ) AS Average_Daily_Sales,

    ROUND(AVG(Normalized_Sales), 4)
        AS Average_Sales_Per_Record,

    ROUND(AVG(Stockout_Flag) * 100, 2)
        AS Stockout_Rate_Pct,

    ROUND(AVG(Stockout_Hours), 2)
        AS Average_Stockout_Hours

FROM inventory_daily

GROUP BY
    DAYOFWEEK(Date),
    DAYNAME(Date)

ORDER BY Day_Number;