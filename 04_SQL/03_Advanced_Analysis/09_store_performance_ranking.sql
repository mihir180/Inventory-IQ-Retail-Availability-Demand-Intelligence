WITH store_metrics AS (

    SELECT
        City_ID,
        Store_ID,
        COUNT(*) AS Total_Records,
        SUM(Normalized_Sales) AS Total_Sales,
        AVG(Stockout_Flag) * 100 AS Stockout_Rate,
        SUM(Stockout_Hours) AS Total_Stockout_Hours

    FROM inventory_daily

    GROUP BY City_ID, Store_ID

    HAVING COUNT(*) >= 1000

),

ranked_stores AS (

    SELECT
        *,

        DENSE_RANK() OVER (
            PARTITION BY City_ID
            ORDER BY Stockout_Rate DESC
        ) AS City_Risk_Rank,

        RANK() OVER (
            ORDER BY Stockout_Rate DESC
        ) AS Overall_Risk_Rank,

        DENSE_RANK() OVER (
            PARTITION BY City_ID
            ORDER BY Total_Sales DESC
        ) AS City_Sales_Rank

    FROM store_metrics

)

SELECT
    City_ID,
    Store_ID,
    Total_Records,
    ROUND(Total_Sales, 2) AS Total_Normalized_Sales,
    ROUND(Stockout_Rate, 2) AS Stockout_Rate_Pct,
    Total_Stockout_Hours,
    City_Risk_Rank,
    Overall_Risk_Rank,
    City_Sales_Rank

FROM ranked_stores

WHERE City_Risk_Rank <= 5

ORDER BY City_ID, City_Risk_Rank, Store_ID;
