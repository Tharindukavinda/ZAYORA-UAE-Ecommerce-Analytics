"""
ZAYORA UAE - Excel to SQL Server Import System
Database: ZAYORA_UAE_DB
Schema: STG

Features:
- Checks all seven source files before starting.
- Validates required Excel and SQL columns.
- Inserts only new records (based on each table's key).
- Commits each file as one transaction.
- Moves successful files to Processed and failed files to Failed.
- Writes a dated log file in Logs.

IMPORTANT:
Put this script in the ZAYORA_UAE project folder, beside Input/Processed/Failed/Logs.
Do not run it until all seven Excel files are back in Input.
"""

import logging
import shutil
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
import pyodbc


# ---------------------------------------------------------------------
# 1. PROJECT SETTINGS
# ---------------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

INPUT_FOLDER = BASE_DIR / "Input"
PROCESSED_FOLDER = BASE_DIR / "Processed"
FAILED_FOLDER = BASE_DIR / "Failed"
LOG_FOLDER = BASE_DIR / "Logs"

SERVER = r"LAPTOP-SN5FJQ0M\SQLEXPRESS"
DATABASE = "ZAYORA_UAE_DB"
DRIVER = "ODBC Driver 18 for SQL Server"

CONNECTION_STRING = (
    f"DRIVER={{{DRIVER}}};"
    f"SERVER={SERVER};"
    f"DATABASE={DATABASE};"
    "Trusted_Connection=Yes;"
    "Encrypt=Yes;"
    "TrustServerCertificate=Yes;"
)

SCHEMA = "STG"

# Import parent/master tables before child/transaction tables.
# Each tuple: Excel file, SQL table, unique key, inserted columns.
IMPORT_CONFIG = [
    {
        "file": "Categories.xlsx",
        "table": "CATEGORIES",
        "key": "CategoryID",
        "columns": ["CategoryID", "CategoryName"],
    },
    {
        "file": "Customers.xlsx",
        "table": "CUSTOMERS",
        "key": "CustomerID",
        "columns": [
            "CustomerID", "CustomerName", "Emirate", "Area",
            "CustomerSegment", "SignupDate", "AcquisitionChannel",
        ],
    },
    {
        "file": "Products.xlsx",
        "table": "PRODUCTS",
        "key": "ProductID",
        "columns": [
            "ProductID", "ProductName", "CategoryID", "Brand",
            "ListPriceAED", "UnitCostAED", "ProductStatus",
        ],
    },
    {
        "file": "Orders.xlsx",
        "table": "ORDERS",
        "key": "OrderID",
        "columns": [
            "OrderID", "OrderDate", "CustomerID", "Emirate", "Area",
            "OrderStatus", "SalesChannel", "PaymentMethod", "OrderValueAED",
        ],
    },
    {
        "file": "OrderItems.xlsx",
        "table": "ORDERITEMS",
        "key": "OrderLineID",
        "columns": [
            "OrderLineID", "OrderID", "ProductID", "Quantity",
            "UnitPriceAED", "DiscountAED", "SalesAmountAED",
            "EstimatedCostAED", "EstimatedProfitAED",
        ],
    },
    {
        "file": "Payments.xlsx",
        "table": "PAYMENTS",
        "key": "PaymentID",
        "columns": [
            "PaymentID", "OrderID", "PaymentDate", "PaymentMethod",
            "PaymentStatus", "PaymentAmountAED",
        ],
    },
    {
        "file": "Delivery.xlsx",
        "table": "DELIVERY",
        "key": "DeliveryID",
        "columns": [
            "DeliveryID", "OrderID", "Warehouse", "Courier",
            "PromisedDeliveryDate", "ActualDeliveryDate",
            "DeliveryStatus", "DeliveryDays", "OnTimeDelivery",
        ],
    },
]


# ---------------------------------------------------------------------
# 2. LOGGING
# ---------------------------------------------------------------------

def setup_logging():
    """Create folders and configure console + daily file logging."""
    for folder in (
        INPUT_FOLDER, PROCESSED_FOLDER, FAILED_FOLDER, LOG_FOLDER
    ):
        folder.mkdir(parents=True, exist_ok=True)

    log_file = LOG_FOLDER / f"zayora_import_{datetime.now():%Y%m%d}.log"

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
        force=True,
    )

    logging.info("=" * 75)
    logging.info("ZAYORA UAE IMPORT SYSTEM STARTED")
    logging.info("Project folder: %s", BASE_DIR)
    logging.info("Input folder: %s", INPUT_FOLDER)


# ---------------------------------------------------------------------
# 3. CONNECTION AND VALUE HELPERS
# ---------------------------------------------------------------------

def get_connection():
    """Open a connection to the ZAYORA SQL Server database."""
    return pyodbc.connect(CONNECTION_STRING, timeout=30)


def is_missing(value):
    """Return True for pandas/Excel empty values."""
    if value is None:
        return True
    try:
        return bool(pd.isna(value))
    except (TypeError, ValueError):
        return False


def clean_text(value):
    """Convert an Excel value to trimmed text, preserving empty values as NULL."""
    if is_missing(value):
        return None

    if isinstance(value, float) and value.is_integer():
        return str(int(value))

    return str(value).strip()


def clean_value(value):
    """Convert pandas NaN/NaT to Python None for SQL Server."""
    return None if is_missing(value) else value


def parse_date(value, include_time=False):
    """Convert an Excel date to Python date/datetime, or NULL if empty."""
    if is_missing(value):
        return None

    parsed = pd.to_datetime(value, errors="coerce")
    if pd.isna(parsed):
        raise ValueError(f"Invalid date value: {value!r}")

    if include_time:
        return parsed.to_pydatetime()

    return parsed.date()


def parse_integer(value):
    """Convert a numeric Excel value to int, keeping empty values as NULL."""
    if is_missing(value):
        return None
    return int(value)


def parse_boolean(value):
    """Convert common Excel boolean/0/1 values to Python bool."""
    if is_missing(value):
        return None

    if isinstance(value, str):
        normalized = value.strip().lower()
        if normalized in {"1", "true", "yes", "y"}:
            return True
        if normalized in {"0", "false", "no", "n"}:
            return False
        raise ValueError(f"Invalid boolean value: {value!r}")

    return bool(int(value))


# ---------------------------------------------------------------------
# 4. FILE CHECKS AND COLUMN VALIDATION
# ---------------------------------------------------------------------

def check_all_input_files():
    """
    Check that all seven Excel files exist before importing anything.
    This prevents a partial run when some files are missing.
    """
    missing_files = []
    available_files = []

    for config in IMPORT_CONFIG:
        path = INPUT_FOLDER / config["file"]
        if path.is_file():
            available_files.append(path)
            logging.info("FOUND: %s", path.name)
        else:
            missing_files.append(config["file"])
            logging.warning("INPUT FILE NOT FOUND: %s", path)

    if missing_files:
        logging.error(
            "Import cancelled. Missing %d required file(s): %s",
            len(missing_files),
            ", ".join(missing_files),
        )
        logging.error(
            "Restore the missing files to this folder: %s", INPUT_FOLDER
        )
        return None

    logging.info("All %d required Excel files are available.", len(available_files))
    return available_files


def validate_excel_columns(df, config, sql_columns):
    """Check required columns in both the Excel file and SQL target table."""
    excel_columns = {str(column).strip().lower() for column in df.columns}
    sql_column_names = {str(column).strip().lower() for column in sql_columns}
    required = [column.lower() for column in config["columns"]]

    missing_excel = [
        column for column in config["columns"]
        if column.lower() not in excel_columns
    ]
    missing_sql = [
        column for column in config["columns"]
        if column.lower() not in sql_column_names
    ]

    if missing_excel or missing_sql:
        details = []
        if missing_excel:
            details.append(f"missing from Excel: {missing_excel}")
        if missing_sql:
            details.append(f"missing from SQL {SCHEMA}.{config['table']}: {missing_sql}")
        raise ValueError("; ".join(details))

    return True


def get_sql_table_columns(cursor, table_name):
    cursor.execute(
        """
        SELECT COLUMN_NAME
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_SCHEMA = ?
          AND TABLE_NAME = ?
        """,
        SCHEMA,
        table_name,
    )
    return [row[0] for row in cursor.fetchall()]


# ---------------------------------------------------------------------
# 5. ROW TRANSFORMATIONS
# ---------------------------------------------------------------------

def transform_row(table_name, row):
    """Prepare one Excel row for the corresponding SQL table."""
    if table_name == "CATEGORIES":
        return (
            clean_text(row["CategoryID"]),
            clean_text(row["CategoryName"]),
        )

    if table_name == "CUSTOMERS":
        return (
            clean_text(row["CustomerID"]),
            clean_value(row["CustomerName"]),
            clean_value(row["Emirate"]),
            clean_value(row["Area"]),
            clean_value(row["CustomerSegment"]),
            parse_date(row["SignupDate"]),
            clean_value(row["AcquisitionChannel"]),
        )

    if table_name == "PRODUCTS":
        return (
            clean_text(row["ProductID"]),
            clean_value(row["ProductName"]),
            clean_text(row["CategoryID"]),
            clean_value(row["Brand"]),
            clean_value(row["ListPriceAED"]),
            clean_value(row["UnitCostAED"]),
            clean_value(row["ProductStatus"]),
        )

    if table_name == "ORDERS":
        return (
            clean_text(row["OrderID"]),
            parse_date(row["OrderDate"], include_time=True),
            clean_text(row["CustomerID"]),
            clean_value(row["Emirate"]),
            clean_value(row["Area"]),
            clean_value(row["OrderStatus"]),
            clean_value(row["SalesChannel"]),
            clean_value(row["PaymentMethod"]),
            clean_value(row["OrderValueAED"]),
        )

    if table_name == "ORDERITEMS":
        return (
            clean_text(row["OrderLineID"]),
            clean_text(row["OrderID"]),
            clean_text(row["ProductID"]),
            parse_integer(row["Quantity"]),
            clean_value(row["UnitPriceAED"]),
            clean_value(row["DiscountAED"]),
            clean_value(row["SalesAmountAED"]),
            clean_value(row["EstimatedCostAED"]),
            clean_value(row["EstimatedProfitAED"]),
        )

    if table_name == "PAYMENTS":
        return (
            clean_text(row["PaymentID"]),
            clean_text(row["OrderID"]),
            parse_date(row["PaymentDate"], include_time=True),
            clean_value(row["PaymentMethod"]),
            clean_value(row["PaymentStatus"]),
            clean_value(row["PaymentAmountAED"]),
        )

    if table_name == "DELIVERY":
        return (
            clean_text(row["DeliveryID"]),
            clean_text(row["OrderID"]),
            clean_value(row["Warehouse"]),
            clean_value(row["Courier"]),
            parse_date(row["PromisedDeliveryDate"]),
            parse_date(row["ActualDeliveryDate"]),
            clean_value(row["DeliveryStatus"]),
            parse_integer(row["DeliveryDays"]),
            parse_boolean(row["OnTimeDelivery"]),
        )

    raise ValueError(f"Unsupported SQL table: {table_name}")


# ---------------------------------------------------------------------
# 6. IMPORT ONE EXCEL FILE
# ---------------------------------------------------------------------

def import_one_file(connection, file_path, config):
    """
    Validate and import one file.
    Existing keys are skipped. The file transaction is committed only
    when all rows are processed successfully.
    """
    table_name = config["table"]
    key_column = config["key"]
    columns = config["columns"]

    logging.info("-" * 65)
    logging.info("IMPORT STARTED: %s -> %s.%s", file_path.name, SCHEMA, table_name)

    df = pd.read_excel(file_path, engine="openpyxl")
    df.columns = [str(column).strip() for column in df.columns]

    if df.empty:
        raise ValueError(f"{file_path.name} contains no data rows.")

    cursor = connection.cursor()
    try:
        sql_columns = get_sql_table_columns(cursor, table_name)
        validate_excel_columns(df, config, sql_columns)

        column_sql = ", ".join(f"[{column}]" for column in columns)
        placeholders = ", ".join("?" for _ in columns)

        insert_sql = f"""
            INSERT INTO [{SCHEMA}].[{table_name}] ({column_sql})
            SELECT {placeholders}
            WHERE NOT EXISTS
            (
                SELECT 1
                FROM [{SCHEMA}].[{table_name}]
                WHERE [{key_column}] = ?
            )
        """

        inserted = 0
        skipped = 0

        for row_number, (_, row) in enumerate(df.iterrows(), start=2):
            values = transform_row(table_name, row)
            record_key = values[columns.index(key_column)]

            if record_key is None or str(record_key).strip() == "":
                raise ValueError(
                    f"{file_path.name}, Excel row {row_number}: "
                    f"{key_column} is empty."
                )

            cursor.execute(insert_sql, (*values, record_key))

            if cursor.rowcount == 1:
                inserted += 1
            else:
                skipped += 1

        connection.commit()

        logging.info(
            "IMPORT COMPLETED: %s | Total: %d | Inserted: %d | Skipped: %d",
            file_path.name, len(df), inserted, skipped,
        )

        return {
            "file": file_path.name,
            "table": table_name,
            "total": len(df),
            "inserted": inserted,
            "skipped": skipped,
            "success": True,
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()


# ---------------------------------------------------------------------
# 7. MOVE COMPLETED / FAILED FILES
# ---------------------------------------------------------------------

def move_file(source_path, destination_folder):
    """Move a file without overwriting an existing file of the same name."""
    destination_folder.mkdir(parents=True, exist_ok=True)
    destination = destination_folder / source_path.name

    if destination.exists():
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        destination = destination_folder / (
            f"{source_path.stem}_{timestamp}{source_path.suffix}"
        )

    shutil.move(str(source_path), str(destination))
    logging.info("FILE MOVED: %s", destination)


# ---------------------------------------------------------------------
# 8. MAIN PROCESS
# ---------------------------------------------------------------------

def main():
    setup_logging()

    input_files = check_all_input_files()
    if input_files is None:
        logging.error("SYSTEM STOPPED: no data was imported.")
        return

    results = []
    failed_files = []

    try:
        connection = get_connection()
        logging.info("SQL SERVER CONNECTION SUCCESSFUL: %s", DATABASE)
    except Exception:
        logging.exception("SQL SERVER CONNECTION FAILED.")
        return

    try:
        for config in IMPORT_CONFIG:
            file_path = INPUT_FOLDER / config["file"]

            try:
                result = import_one_file(connection, file_path, config)
                results.append(result)
                move_file(file_path, PROCESSED_FOLDER)

            except Exception as error:
                logging.exception(
                    "IMPORT FAILED: %s | Reason: %s", file_path.name, error
                )
                failed_files.append(file_path)

                # Move only the file that failed. Other files can still be processed.
                try:
                    move_file(file_path, FAILED_FOLDER)
                except Exception:
                    logging.exception("Could not move failed file: %s", file_path)

    finally:
        connection.close()
        logging.info("SQL SERVER CONNECTION CLOSED.")

    logging.info("=" * 75)
    logging.info("ZAYORA UAE IMPORT SUMMARY")

    for result in results:
        logging.info(
            "%s | %s | Inserted: %d | Skipped: %d",
            result["file"], result["table"],
            result["inserted"], result["skipped"],
        )

    logging.info("Successful files: %d", len(results))
    logging.info("Failed files: %d", len(failed_files))
    logging.info("ZAYORA UAE IMPORT SYSTEM FINISHED")
    logging.info("=" * 75)


if __name__ == "__main__":
    main()
