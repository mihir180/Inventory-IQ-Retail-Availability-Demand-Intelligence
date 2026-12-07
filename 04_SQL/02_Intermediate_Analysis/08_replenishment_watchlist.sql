WITH store_product_metrics AS (

    SELECT
        City_ID,
        Store_ID,
        Product_ID,
        Category_Level_1,

        COUNT(*) AS Observed_Days,

        SUM(Stockout_Flag) AS Stockout_Days,

        AVG(Stockout_Flag) * 100
            AS Stockout_Rate,

        SUM(Stockout_Hours)
            AS Total_Stockout_Hours,

        AVG(Normalized_Sales)
            AS Average_Sales,

        SUM(Zero_Sales_With_Stockout)
            AS Zero_Sales_Stockout_Days,

        SUM(
            CASE
                WHEN Stockout_Hours >= 9 THEN 1
                ELSE 0
            END
        ) AS Severe_Stockout_Days

    FROM inventory_daily

    GROUP BY
        City_ID,
        Store_ID,
        Product_ID,
        Category_Level_1

    HAVING COUNT(*) >= 30

)

SELECT
    City_ID,
    Store_ID,
    Product_ID,
    Category_Level_1,
    Observed_Days,
    Stockout_Days,

    ROUND(Stockout_Rate, 2)
        AS Stockout_Rate_Pct,

    Total_Stockout_Hours,

    ROUND(Average_Sales, 4)
        AS Average_Normalized_Sales,

    Zero_Sales_Stockout_Days,
    Severe_Stockout_Days,

    CASE
        WHEN Stockout_Rate >= 60
         AND Severe_Stockout_Days >= 15
            THEN 'Urgent Review'

        WHEN Stockout_Rate >= 45
            THEN 'High Priority'

        ELSE 'Monitor'
    END AS Review_Priority

FROM store_product_metrics

WHERE Stockout_Rate >= 45

ORDER BY
    CASE
        WHEN Stockout_Rate >= 60
         AND Severe_Stockout_Days >= 15
            THEN 1
        ELSE 2
    END,

    Total_Stockout_Hours DESC,
    Average_Sales DESC

LIMIT 50;
