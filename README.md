# ZAYORA-UAE-Ecommerce-Analytics-Copy
End-to-End E-Commerce Analytics using Python, SQL Server and Power BI.

# ZAYORA UAE – E-Commerce Analytics

### End-to-End E-Commerce Data Analytics Project

An end-to-end e-commerce analytics solution built using **Python, Microsoft SQL Server, and Power BI** to automate data ingestion, maintain structured datasets, and generate actionable business insights.

---

## Project Overview

ZAYORA UAE is a simulated UAE-based e-commerce business analytics project designed to demonstrate how raw business data can be transformed into meaningful insights through an automated data pipeline.

The solution follows an end-to-end workflow:

**Excel Files → Python Automation → SQL Server Database → Power BI Dashboards**

The project uses simulated data and is developed independently for portfolio and learning purposes. It is not affiliated with Noon or any other e-commerce company.

## Business Objectives

The project aims to help business stakeholders:

- Monitor revenue, profit, and order performance.
- Analyze sales trends across months and years.
- Identify high-performing product categories and products.
- Understand customer acquisition and repeat purchasing behavior.
- Compare customer distribution across UAE Emirates.
- Evaluate delivery performance and order statuses.
- Analyze payment methods and sales channels.
- Support data-driven business decisions.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Excel data validation and automated ingestion |
| Microsoft SQL Server | Centralized database and data storage |
| SQL | Database creation, table management and validation |
| Power BI | Interactive dashboards and business reporting |
| Microsoft Excel | Source data files |
| GitHub | Version control and project documentation |

## Data Pipeline Architecture

1. **Data Input:** Excel files are placed into designated input folders.
2. **Python Automation:** Python identifies available files, validates their structure and processes records.
3. **Duplicate Prevention:** Existing records are skipped to prevent duplicate imports.
4. **SQL Server:** New records are inserted into the relevant staging tables.
5. **Data Validation:** SQL queries verify table structures, column types and record counts.
6. **Power BI:** Data is connected from SQL Server to create interactive dashboards.

## Database Structure

Database: `ZAYORA_UAE_DB`

Schema: `STG`

| Table | Description |
|---|---|
| CATEGORIES | Product category information |
| CUSTOMERS | Customer details and acquisition information |
| PRODUCTS | Product and category details |
| ORDERS | Order transactions |
| ORDERITEMS | Individual order line items |
| PAYMENTS | Payment transaction details |
| DELIVERY | Delivery and fulfillment information |

## Power BI Dashboards

### 1. Executive Overview
- Total Revenue
- Total Orders
- Total Customers
- Total Profit
- Average Order Value
- Monthly Revenue Trend
- Sales by Category
- Order Status
- Sales by Emirates
- Top 5 Products by Revenue

### 2. Sales Analysis
- Monthly Sales and Order Trends
- Revenue by Payment Method
- Top 5 Categories by Revenue
- Revenue by Category
- Sales performance by year and emirate

### 3. Customer Analytics
- Total Customers
- Returning Customers
- Repeat Purchase Rate
- Average Customer Revenue
- New Customers by Month
- Customers by Emirates
- Customer Registration Segments
- Top 5 Customers by Revenue

### 4. Product & Delivery Analysis
- Product performance
- Category performance
- Delivery status analysis
- Delivery time and on-time delivery performance

## Project Folder Structure

```text
ZAYORA-UAE-Ecommerce-Analytics/
│
├── SQL/
│   └── 01_Create_Database_and_Staging_Tables.sql
│
├── Python/
│   └── ZAYORA_UAE_import_clean_backup100.py
│
├── PowerBI/
│   └── Zayora UAE E-Commerce.pbix
│
├── Documentation/
│
├── README.md
└── .gitignore
```

*Folder structure represents the planned repository organization.*

## Key Features

- Automated Excel-to-SQL data ingestion.
- Duplicate record prevention.
- Data validation before database insertion.
- Centralized SQL Server staging database.
- Interactive Power BI dashboards.
- UAE-focused business analysis.
- Reusable and structured data pipeline.

## Future Improvements

- Implement automated scheduled data imports.
- Add advanced data quality monitoring.
- Develop additional business KPIs.
- Improve database performance and query optimization.
- Enhance dashboard interactivity and reporting.

## Disclaimer

This project uses simulated data created for educational, analytical, and portfolio demonstration purposes. It does not contain actual customer information and is not affiliated with any real e-commerce company.

---

**Developed as an independent Data Analytics Portfolio Project – ZAYORA UAE.**
