WITH daily_metrics AS (

    SELECT
        CAST(Date AS DATE) AS Sales_Date,
        COUNT(*) AS Total_Records,
        SUM(Normalized_Sales) AS Daily_Sales,
        SUM(Stockout_Flag) AS Stockout_Records,
        SUM(Stockout_Hours) AS Stockout_Hours

    FROM inventory_daily

    GROUP BY CAST(Date AS DATE)

),

rolling_metrics AS (

    SELECT
        *,

        COUNT(*) OVER rolling_window
            AS Window_Days,

        AVG(Daily_Sales) OVER rolling_window
            AS Sales_Moving_Average,

        SUM(Stockout_Records) OVER rolling_window
            AS Rolling_Stockout_Records,

        SUM(Total_Records) OVER rolling_window
            AS Rolling_Total_Records,

        SUM(Stockout_Hours) OVER rolling_window
            AS Rolling_Stockout_Hours

    FROM daily_metrics

    WINDOW rolling_window AS (
        ORDER BY Sales_Date
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    )

)

SELECT
    Sales_Date,

    ROUND(Daily_Sales, 2)
        AS Daily_Normalized_Sales,

    ROUND(
        Stockout_Records * 100.0 /
        NULLIF(Total_Records, 0), 2
    ) AS Daily_Stockout_Rate_Pct,

    CASE WHEN Window_Days = 7 THEN
        ROUND(Sales_Moving_Average, 2)
    END AS Sales_7D_Moving_Average,

    CASE WHEN Window_Days = 7 THEN
        ROUND(
            Rolling_Stockout_Records * 100.0 /
            NULLIF(Rolling_Total_Records, 0), 2
        )
    END AS Stockout_7D_Rate_Pct,

    CASE WHEN Window_Days = 7 THEN
        ROUND(
            Rolling_Stockout_Hours /
            NULLIF(Rolling_Total_Records, 0), 2
        )
    END AS Stockout_7D_Average_Hours,

    Window_Days

FROM rolling_metrics

ORDER BY Sales_Date;
