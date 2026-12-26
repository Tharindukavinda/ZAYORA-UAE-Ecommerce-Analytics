# SQL – Database Setup

This folder contains the SQL Server database setup script for the ZAYORA UAE E-Commerce Analytics project.

## Script

**01_Create_Database_and_Staging_Tables.sql**

- Creates the `ZAYORA_UAE_DB` database if it does not exist.
- Creates the `STG` schema.
- Creates the import log table.
- Creates seven staging tables for the e-commerce dataset.

## How to Run

1. Open SQL Server Management Studio (SSMS).
2. Connect to your SQL Server instance.
3. Open the SQL script.
4. Execute the script to create the database and staging tables.

## Database

- Database: `ZAYORA_UAE_DB`
- Schema: `STG`
- Tables: Categories, Customers, Delivery, OrderItems, Orders, Payments, Products

**Note:** This is an independent portfolio project using simulated e-commerce data.
