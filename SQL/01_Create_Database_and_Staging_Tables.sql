/*
===============================================================================
PROJECT : ZAYORA UAE - E-COMMERCE ANALYTICS
SCRIPT  : 01_Create_Database_and_Staging_Tables.sql
PURPOSE : Create database, STG schema, import log, and seven staging tables.

SAFE TO RE-RUN:
- Existing tables and data are not dropped or overwritten.
- Staging tables intentionally have no foreign keys.
- CategoryID uses NVARCHAR(20) in both CATEGORIES and PRODUCTS.
===============================================================================
*/

-- 1. CREATE DATABASE
IF DB_ID(N'ZAYORA_UAE_DB') IS NULL
BEGIN
    CREATE DATABASE ZAYORA_UAE_DB;
    PRINT 'Database created.';
END
ELSE PRINT 'Database already exists.';
GO

USE ZAYORA_UAE_DB;
GO

-- 2. CREATE STAGING SCHEMA
IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = N'STG')
BEGIN
    EXEC(N'CREATE SCHEMA STG');
    PRINT 'STG schema created.';
END
ELSE PRINT 'STG schema already exists.';
GO

-- 3. CREATE IMPORT LOG
IF OBJECT_ID(N'dbo.ZAYORA_IMPORT_LOG', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.ZAYORA_IMPORT_LOG
    (
        LogID        INT IDENTITY(1,1) NOT NULL
            CONSTRAINT PK_ZAYORA_IMPORT_LOG PRIMARY KEY,
        FileName     NVARCHAR(255) NULL,
        TableName    NVARCHAR(100) NULL,
        ImportedRows INT NULL,
        ImportStatus NVARCHAR(50) NULL,
        ImportDate   DATETIME2(0) NOT NULL
            CONSTRAINT DF_ZAYORA_IMPORT_LOG_ImportDate DEFAULT (GETDATE()),
        ErrorMessage NVARCHAR(MAX) NULL
    );
END
ELSE PRINT 'Import log already exists.';
GO

-- 4.1 CATEGORIES
IF OBJECT_ID(N'STG.CATEGORIES', N'U') IS NULL
BEGIN
    CREATE TABLE STG.CATEGORIES
    (
        CategoryID   NVARCHAR(20) NOT NULL,
        CategoryName NVARCHAR(100) NOT NULL,
        CONSTRAINT PK_CATEGORIES PRIMARY KEY (CategoryID)
    );
END
ELSE PRINT 'STG.CATEGORIES already exists.';
GO

-- 4.2 CUSTOMERS
IF OBJECT_ID(N'STG.CUSTOMERS', N'U') IS NULL
BEGIN
    CREATE TABLE STG.CUSTOMERS
    (
        CustomerID        NVARCHAR(20) NOT NULL,
        CustomerName      NVARCHAR(150) NOT NULL,
        Emirate            NVARCHAR(50) NULL,
        Area               NVARCHAR(100) NULL,
        CustomerSegment    NVARCHAR(50) NULL,
        SignupDate         DATE NULL,
        AcquisitionChannel NVARCHAR(50) NULL,
        CONSTRAINT PK_CUSTOMERS PRIMARY KEY (CustomerID)
    );
END
ELSE PRINT 'STG.CUSTOMERS already exists.';
GO

-- 4.3 DELIVERY
IF OBJECT_ID(N'STG.DELIVERY', N'U') IS NULL
BEGIN
    CREATE TABLE STG.DELIVERY
    (
        DeliveryID           NVARCHAR(20) NOT NULL,
        OrderID              NVARCHAR(20) NOT NULL,
        Warehouse            NVARCHAR(100) NULL,
        Courier              NVARCHAR(100) NULL,
        PromisedDeliveryDate DATE NULL,
        ActualDeliveryDate   DATE NULL,
        DeliveryStatus       NVARCHAR(50) NULL,
        DeliveryDays         INT NULL,
        OnTimeDelivery       BIT NULL,
        CONSTRAINT PK_DELIVERY PRIMARY KEY (DeliveryID)
    );
END
ELSE PRINT 'STG.DELIVERY already exists.';
GO

-- 4.4 ORDERITEMS
IF OBJECT_ID(N'STG.ORDERITEMS', N'U') IS NULL
BEGIN
    CREATE TABLE STG.ORDERITEMS
    (
        OrderLineID        NVARCHAR(20) NOT NULL,
        OrderID            NVARCHAR(20) NOT NULL,
        ProductID          NVARCHAR(20) NOT NULL,
        Quantity           INT NOT NULL,
        UnitPriceAED       DECIMAL(12,2) NOT NULL,
        DiscountAED        DECIMAL(12,2) NOT NULL,
        SalesAmountAED     DECIMAL(12,2) NOT NULL,
        EstimatedCostAED   DECIMAL(12,2) NOT NULL,
        EstimatedProfitAED DECIMAL(12,2) NOT NULL,
        CONSTRAINT PK_ORDERITEMS PRIMARY KEY (OrderLineID)
    );
END
ELSE PRINT 'STG.ORDERITEMS already exists.';
GO

-- 4.5 ORDERS
IF OBJECT_ID(N'STG.ORDERS', N'U') IS NULL
BEGIN
    CREATE TABLE STG.ORDERS
    (
        OrderID       NVARCHAR(20) NOT NULL,
        OrderDate     DATETIME2(0) NOT NULL,
        CustomerID    NVARCHAR(20) NOT NULL,
        Emirate       NVARCHAR(50) NOT NULL,
        Area          NVARCHAR(100) NOT NULL,
        OrderStatus   NVARCHAR(50) NOT NULL,
        SalesChannel  NVARCHAR(50) NOT NULL,
        PaymentMethod NVARCHAR(50) NOT NULL,
        OrderValueAED DECIMAL(12,2) NOT NULL,
        CONSTRAINT PK_ORDERS PRIMARY KEY (OrderID)
    );
END
ELSE PRINT 'STG.ORDERS already exists.';
GO

-- 4.6 PAYMENTS
IF OBJECT_ID(N'STG.PAYMENTS', N'U') IS NULL
BEGIN
    CREATE TABLE STG.PAYMENTS
    (
        PaymentID        NVARCHAR(20) NOT NULL,
        OrderID          NVARCHAR(20) NOT NULL,
        PaymentDate      DATETIME2(0) NULL,
        PaymentMethod    NVARCHAR(50) NULL,
        PaymentStatus    NVARCHAR(50) NULL,
        PaymentAmountAED DECIMAL(18,2) NULL,
        CONSTRAINT PK_PAYMENTS PRIMARY KEY (PaymentID)
    );
END
ELSE PRINT 'STG.PAYMENTS already exists.';
GO

-- 4.7 PRODUCTS
IF OBJECT_ID(N'STG.PRODUCTS', N'U') IS NULL
BEGIN
    CREATE TABLE STG.PRODUCTS
    (
        ProductID     NVARCHAR(20) NOT NULL,
        ProductName   NVARCHAR(200) NOT NULL,
        CategoryID    NVARCHAR(20) NULL,
        Brand         NVARCHAR(100) NULL,
        ListPriceAED  DECIMAL(18,2) NULL,
        UnitCostAED   DECIMAL(18,2) NULL,
        ProductStatus NVARCHAR(50) NULL,
        CONSTRAINT PK_PRODUCTS PRIMARY KEY (ProductID)
    );
END
ELSE PRINT 'STG.PRODUCTS already exists.';
GO

-- 5. VERIFY DATABASE AND SCHEMA
SELECT DB_NAME() AS CurrentDatabase;
SELECT name AS SchemaName
FROM sys.schemas
WHERE name IN (N'dbo', N'STG')
ORDER BY name;
GO

-- 6. LIST STAGING TABLES
SELECT TABLE_SCHEMA, TABLE_NAME
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_SCHEMA = N'STG'
  AND TABLE_TYPE = N'BASE TABLE'
ORDER BY TABLE_NAME;
GO

-- 7. VERIFY ROW COUNTS
SELECT N'CATEGORIES' AS TABLE_NAME, COUNT_BIG(*) AS TOTAL_RECORDS FROM STG.CATEGORIES
UNION ALL SELECT N'CUSTOMERS', COUNT_BIG(*) FROM STG.CUSTOMERS
UNION ALL SELECT N'DELIVERY', COUNT_BIG(*) FROM STG.DELIVERY
UNION ALL SELECT N'ORDERITEMS', COUNT_BIG(*) FROM STG.ORDERITEMS
UNION ALL SELECT N'ORDERS', COUNT_BIG(*) FROM STG.ORDERS
UNION ALL SELECT N'PAYMENTS', COUNT_BIG(*) FROM STG.PAYMENTS
UNION ALL SELECT N'PRODUCTS', COUNT_BIG(*) FROM STG.PRODUCTS
ORDER BY TABLE_NAME;
GO

-- 8. VERIFY COLUMN DATA TYPES
SELECT
    TABLE_NAME,
    ORDINAL_POSITION,
    COLUMN_NAME,
    DATA_TYPE,
    CHARACTER_MAXIMUM_LENGTH,
    NUMERIC_PRECISION,
    NUMERIC_SCALE,
    IS_NULLABLE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_SCHEMA = N'STG'
ORDER BY TABLE_NAME, ORDINAL_POSITION;
GO

/*
END OF SCRIPT

Created objects:
  dbo.ZAYORA_IMPORT_LOG
  STG.CATEGORIES
  STG.CUSTOMERS
  STG.DELIVERY
  STG.ORDERITEMS
  STG.ORDERS
  STG.PAYMENTS
  STG.PRODUCTS
*/
