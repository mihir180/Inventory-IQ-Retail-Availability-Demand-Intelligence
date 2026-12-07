
# Inventory IQ — Retail Availability & Demand Intelligence

![Python](https://img.shields.io/badge/Python-Data%20Analytics-3776AB?logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-DuckDB-FFD43B)
![Power BI](https://img.shields.io/badge/Power%20BI-Business%20Intelligence-F2C811?logo=powerbi)
![Records](https://img.shields.io/badge/Daily%20Records-4.85M-7026BD)
![Status](https://img.shields.io/badge/Status-Completed-success)

## Project Overview

Inventory IQ is an end-to-end retail analytics and business intelligence project designed to identify inventory availability risks, understand customer demand patterns, evaluate promotional performance, and support data-driven inventory decisions.

The project leverages the real-world FreshRetailNet-50K dataset and integrates Python, SQL, DuckDB, and Microsoft Power BI to transform large-scale retail data into actionable business insights.

## Project at a Glance

| Metric | Value |
|---|---:|
| Daily records | 4,850,000 |
| Hourly observations | 116,400,000 |
| Retail stores | 898 |
| Unique products | 865 |
| Cities | 18 |
| Primary categories | 32 |
| Analysis period | 97 days |
| Python scripts | 11 |
| SQL queries | 14 |
| Interactive dashboard pages | 5 |

**Analysis Period:** March 28, 2024 – July 2, 2024

## Business Objectives

- Identify high-risk products, stores, and categories.
- Monitor inventory availability and stockout severity.
- Analyse daily, weekly, and hourly demand patterns.
- Evaluate promotional sales and stockout differences.
- Identify potential inventory replenishment priorities.
- Deliver interactive business intelligence dashboards for decision-making.

## Technology Stack

| Technology | Application |
|---|---|
| Python | Data processing and validation |
| Pandas | Data manipulation and aggregation |
| NumPy | Numerical analysis |
| PyArrow | Large-scale Parquet processing |
| Matplotlib & Seaborn | Exploratory data visualization |
| SQL | Business analysis and KPI validation |
| DuckDB | Analytical database and query execution |
| Power BI | Interactive dashboards |
| Power Query | Data transformation |
| DAX | Dynamic measures and business KPIs |
| Git & GitHub | Version control and documentation |

## Project Architecture

```mermaid
flowchart TD
    A[FreshRetailNet-50K Dataset] --> B[Python Data Inspection]
    B --> C[Data Quality Validation]
    C --> D[Data Cleaning and Transformation]
    D --> E[Exploratory Data Analysis]
    D --> F[DuckDB and SQL Analysis]
    D --> G[Power BI Data Model]
    G --> H[DAX Measures and KPIs]
    H --> I[Interactive Dashboards]
    E --> J[Business Insights]
    F --> J
    I --> J
    J --> K[Business Recommendations]
```

## Data Engineering and Validation

The data preparation pipeline includes:

- Schema and data type validation.
- Missing value and duplicate record checks.
- Business key validation.
- Date range verification.
- Hourly array validation.
- Discount anomaly identification.
- Product category consistency checks.
- Stockout severity classification.
- Feature engineering.
- Dimension and fact table creation.

### Data Quality Results

| Validation Metric | Result |
|---|---:|
| Original daily records | 4,850,000 |
| Cleaned daily records | 4,850,000 |
| Duplicate business keys | 0 |
| Top-level null values | 0 |
| Discount anomalies identified | 34 |
| Records removed | 0 |

Discount anomalies were retained and flagged to preserve data integrity and analytical transparency.

## Power BI Data Model

The analytical model separates daily and hourly facts from supporting dimensions.

### Fact Tables

- Fact_Daily
- Fact_Hourly

### Dimension Tables

- Dim_Date
- Dim_Hour
- Dim_Product
- Dim_Store
- Dim_City
- Dim_Category

The model supports dynamic filtering, business KPI calculations, time-based analysis, and product-level inventory risk exploration.

## Dashboard Preview

### 01 — Executive Overview

Provides a consolidated overview of retail performance, normalized sales, inventory availability, and daily stockout trends.

![Executive Overview](06_Dashboard_Screenshots/01_Executive_Overview.png)

### 02 — Inventory Availability

Identifies inventory availability issues through stockout severity distribution, dynamic category rankings, and availability KPIs.

![Inventory Availability](06_Dashboard_Screenshots/02_Inventory_Availability.png)

### 03 — Demand Intelligence

Analyses hourly demand patterns, peak sales periods, weekend performance, and stockout behaviour.

![Demand Intelligence](06_Dashboard_Screenshots/03_Demand_Intelligence.png)

### 04 — Promotion Intelligence

Compares promotional and non-promotional sales performance and associated stockout rates.

![Promotion Intelligence](06_Dashboard_Screenshots/04_Promotion_Intelligence.png)

### 05 — Product & Store Explorer

Enables detailed product and store-level inventory risk analysis through conditional formatting, risk classification, and dynamic ranking.

![Product and Store Explorer](06_Dashboard_Screenshots/05_Product_Store_Explorer.png)

## Advanced Power BI Features

- Interactive page navigation.
- Dynamic DAX measures.
- Date, city, and category slicers.
- Reset filter functionality.
- Field parameters and dynamic metric selection.
- Dynamic chart titles.
- Seven-day rolling averages.
- Custom report page tooltips.
- Category-level drill-through.
- Conditional formatting.
- Product risk classification.
- Store-level product ranking.
- Performance Analyzer testing.

## Key Business Insights

| Business Metric | Result |
|---|---:|
| Total normalized sales | 4.91M |
| Stockout rate | 44.03% |
| Stockout-free rate | 55.97% |
| Stockout-affected records | 2.14M |
| Total stockout hours | 15.33M |
| Average stockout hours per daily record | 3.16 |
| Severe stockout rate | 14.96% |
| Average hours per affected record | 7.18 |
| Critical-risk products | 67 |
| High-risk products | 179 |

### Inventory Availability

Approximately 44% of daily store-product records experienced stockouts during the monitored daytime window, highlighting substantial inventory availability challenges.

Category 29 recorded the highest category-level stockout rate at approximately 64.77%.

### Demand Patterns

- Average daily weekend sales were 29.31% higher than weekday sales.
- Sunday recorded the highest average daily normalized sales.
- Peak average hourly sales occurred at 09:00.
- Peak hourly stockout rate occurred at 22:00.

### Promotional Performance

- Promotional records showed 1.76% higher average normalized sales.
- Promotional stockout rates were 3.84 percentage points higher than non-promotional records.

These findings indicate an association between promotional activity and inventory availability challenges. They do not establish causation.

### Product Risk

| Risk Level | Stockout Rate | Products |
|---|---|---:|
| Critical | 60% or higher | 67 |
| High | 45% to below 60% | 179 |
| Moderate | 30% to below 45% | 408 |
| Low | Below 30% | 211 |

Risk thresholds are project-defined analytical rules rather than externally validated industry standards.

## Business Recommendations

1. Prioritize inventory reviews for critical-risk products.
2. Investigate recurring stockouts across high-risk stores.
3. Strengthen inventory availability before weekend demand peaks.
4. Review stock availability before promotional campaigns.
5. Monitor high-stockout categories more frequently.
6. Align inventory planning with observed hourly demand patterns.

## SQL Analysis

The project includes 14 SQL queries covering basic, intermediate, and advanced analytical techniques.

### Basic Analysis

- Executive KPI calculations.
- Category performance.
- High-risk store identification.
- Weekday performance analysis.

### Intermediate Analysis

- Product inventory risk.
- City benchmarking.
- Promotional performance.
- Replenishment watchlist.

### Advanced Analysis

- Store performance ranking.
- Daily sales growth.
- Rolling trend analysis.
- Category Pareto analysis.
- Product risk validation.
- Store ranking validation.

SQL techniques include aggregations, conditional expressions, common table expressions, window functions, ranking, and business KPI calculations.

## Repository Structure

```text
Inventory IQ/
│
├── 01_Raw_Data/
│   └── .gitkeep
│
├── 02_Cleaned_Data/
│   └── .gitkeep
│
├── 03_Python/
│   └── 11 Python scripts
│
├── 04_SQL/
│   ├── 01_Basic_Analysis/
│   ├── 02_Intermediate_Analysis/
│   └── 03_Advanced_Analysis/
│
├── 05_PowerBI/
│   ├── 01_Data_Model/
│   ├── 03_Report/
│   ├── Inventory_IQ_Theme.json
│   └── Performance Analyzer exports
│
├── 06_Dashboard_Screenshots/
│   └── 5 dashboard screenshots
│
├── 07_Documentation/
│   ├── EDA/
│   ├── SQL_Results/
│   ├── Validation Reports
│   └── Business Insights Report
│
├── .gitignore
├── requirements.txt
└── README.md
```

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/mihir180/Inventory-IQ-Retail-Availability-Demand-Intelligence.git
cd Inventory-IQ-Retail-Availability-Demand-Intelligence
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Download the Dataset

Download the original train.parquet and eval.parquet files from:

https://huggingface.co/datasets/Dingdong-Inc/FreshRetailNet-50K

Place both files inside the 01_Raw_Data directory.

### 5. Execute the Analytical Pipeline

Run the Python scripts in their numbered workflow order from the project root.

Review generated validation reports before proceeding to subsequent analysis stages.

Local file paths may need to be updated depending on your environment.

### 6. Explore the Power BI Dashboard

Download and open the Power BI report using Microsoft Power BI Desktop.

[Download Inventory IQ Power BI Report](05_PowerBI/03_Report/Inventory%20IQ.pbix)

The prepared analytical model tables are included in the repository.

To refresh the report on another computer, update the Power Query data source paths to match your local project directory.

## Project Documentation

[Business Insights Report (PDF)](07_Documentation/Inventory_IQ_Business_Insights_Report.pdf)

[Exploratory Data Analysis](07_Documentation/EDA/)

[SQL Analysis Results](07_Documentation/SQL_Results/)

[Python Scripts](03_Python/)

[SQL Queries](04_SQL/)

## Dataset Attribution

- Dataset: FreshRetailNet-50K
- Publisher: Dingdong-Inc
- Source: https://huggingface.co/datasets/Dingdong-Inc/FreshRetailNet-50K
- Research paper: https://arxiv.org/abs/2505.16319
- Dataset license: CC BY 4.0
- License URL: https://creativecommons.org/licenses/by/4.0/

The original dataset has been cleaned, transformed, aggregated, and enriched with analytical features for educational retail analytics and business intelligence purposes.

Raw and intermediate cleaned datasets are excluded from this repository. Prepared analytical model tables are included.

## Analytical Limitations

- Sales quantities are normalized and do not represent actual revenue or absolute unit sales.
- Product, store, category, and city identifiers are anonymized.
- Daily stockout metrics use the monitored 06:00–22:00 window, while hourly analysis covers all 24 hours.
- Promotional comparisons are observational and do not establish causal effects.
- Actual inventory balances, supplier lead times, procurement costs, and product margins are unavailable.
- The analysis represents a historical 97-day period and is not a live inventory monitoring system.
- Replenishment recommendations require additional operational data before implementation.

## Skills Demonstrated

Python | SQL | DuckDB | Power BI | DAX | Power Query |
Data Cleaning | Data Validation | Exploratory Data Analysis |
Data Modeling | Business Intelligence | Data Visualization |
Retail Analytics | Inventory Risk Analysis | Git | GitHub

## Author

**Mihir Kataria**

B.Tech — Computer Science and Engineering

Aspiring Data Analyst

GitHub: https://github.com/mihir180

---

If you found this project useful, consider giving the repository a star.
