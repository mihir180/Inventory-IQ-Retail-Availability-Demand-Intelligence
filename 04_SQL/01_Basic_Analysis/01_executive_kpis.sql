SELECT
    COUNT(*) AS Total_Records,
    COUNT(DISTINCT Store_ID) AS Total_Stores,
    COUNT(DISTINCT Product_ID) AS Total_Products,
    COUNT(DISTINCT City_ID) AS Total_Cities,
    COUNT(DISTINCT Category_Level_1) AS Total_Categories,

    ROUND(SUM(Normalized_Sales), 2)
        AS Total_Normalized_Sales,

    ROUND(AVG(Normalized_Sales), 4)
        AS Average_Normalized_Sales,

    SUM(Stockout_Flag) AS Stockout_Records,

    ROUND(AVG(Stockout_Flag) * 100, 2)
        AS Stockout_Rate_Pct,

    ROUND((1 - AVG(Stockout_Flag)) * 100, 2)
        AS Stockout_Free_Rate_Pct,

    SUM(Stockout_Hours) AS Total_Stockout_Hours,

    ROUND(AVG(Stockout_Hours), 2)
        AS Average_Stockout_Hours,

    ROUND(AVG(Zero_Sales_Flag) * 100, 2)
        AS Zero_Sales_Rate_Pct

FROM inventory_daily;