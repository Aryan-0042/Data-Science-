# Executive Sales & Profitability Dashboard — Power BI Practical Assessment

**Course:** Business Intelligence & Data Analytics  
**Dataset:** Sample Superstore  
**Tool:** Microsoft Power BI Desktop  
**Assessment:** In-Class Practical (60 Minutes | 100 Marks)  

---

## 1. Project Overview

This repository contains a single-page Executive Dashboard developed using the Sample Superstore dataset. It demonstrates an end-to-end Power BI workflow, including data ingestion and cleansing via Power Query, the creation of custom DAX measures, and the design of an interactive visualization layer featuring Region and Segment slicers.

**Headline KPIs (Unfiltered View):**

| KPI | Value |
|---|---|
| Total Revenue | $429.65K |
| Total Profit | $60.30K |
| Profit Margin % | 14.03% |
| Total Orders | 909 |

**Category-Level Breakdown:**

| Category | Total Profit | Total Revenue | Profit Margin % |
|---|---|---|---|
| Furniture | $3,875.38 | $1,21,930.70 | 3.18% |
| Office Supplies | $25,933.16 | $1,24,418.43 | 20.84% |
| Technology | $30,490.14 | $1,83,304.02 | 16.63% |
| **Total** | **$60,298.68** | **$4,29,653.15** | **14.03%** |

---

## 2. Data Transformation (Power Query - Part 1)

- **Standardized Headers & Data Types:** Promoted row headers and validated data types (e.g., `Order Date`/`Ship Date` to Date; `Sales`/`Profit`/`Discount` to Decimal; `Quantity` to Whole Number; categorical/geographic fields to Text).
- **Calculated Delivery Timeframes:** Added a custom column, **Days_to_Ship**, using the formula `Duration.Days([Ship Date] - [Order Date])` and formatted it as a Whole Number.
- **Data Cleansing:** Applied the Trim function to `Category`, `Sub-Category`, and `Segment` text fields to eliminate trailing/leading spaces and ensure reporting consistency.

## 3. DAX Measures (Part 2)

```dax
Total Revenue = SUM(Orders[Sales])
Total Profit = SUM(Orders[Profit])
Profit Margin % = DIVIDE([Total Profit], [Total Revenue], 0)
Total Orders = DISTINCTCOUNT(Orders[Order ID])
Average Order Value = DIVIDE([Total Revenue], [Total Orders], 0)