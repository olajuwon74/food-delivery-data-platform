
import pandas as pd

from psycopg2 import sql
from psycopg2.extras import execute_values

from src.db import get_warehouse_connection
from src.logger import logger

PRIMARY_KEYS = {
    "customers": "customer_id",
    "addresses": "address_id",
    "cuisines": "cuisine_id",
    "restaurants": "restaurant_id",
    "menu_items": "menu_item_id",
    "orders": "order_id",
    "order_items": "order_item_id",
    "payments": "payment_id",
}

def create_staging_schema():
    """Create the staging schema if it does not already exists."""
    connection = get_warehouse_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""create schema if not exists staging;""")
        connection.commit()
        logger.info("Staging schema is ready")

    except Exception:
        connection.rollback()
        logger.exception("Failed to create staging schema")
        raise

    finally:
        cursor.close()
        connection.close()

def create_staging_tables():
    """Create all staging tables and the ETL watermark table."""
    connection = get_warehouse_connection()
    cursor = connection.cursor()

    try:

        #customers table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS staging.customers (
                customer_id INTEGER PRIMARY KEY,
                first_name TEXT NOT NULL,
                last_name TEXT,
                email TEXT,
                phone TEXT,
                created_at TIMESTAMPTZ NOT NULL,
                updated_at TIMESTAMPTZ NOT NULL
            );
        """)

        #addresses table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS staging.addresses (
                address_id INTEGER PRIMARY KEY,
                customer_id INTEGER NOT NULL REFERENCES staging.customers(customer_id),
                address_type TEXT,
                street TEXT NOT NULL,
                city TEXT NOT NULL,
                state TEXT NOT NULL,
                postal_code TEXT,
                created_at TIMESTAMPTZ NOT NULL,
                updated_at TIMESTAMPTZ NOT NULL
            );
        """)

        #cuisines table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS staging.cuisines (
                cuisine_id INTEGER PRIMARY KEY,
                cuisine_name TEXT NOT NULL,
                created_at TIMESTAMPTZ NOT NULL,
                updated_at TIMESTAMPTZ NOT NULL
            );
        """)

        #restaurants table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS staging.restaurants (
                restaurant_id INTEGER PRIMARY KEY,
                restaurant_name TEXT NOT NULL,
                cuisine_id INTEGER REFERENCES staging.cuisines(cuisine_id),
                city TEXT NOT NULL,
                is_active BOOLEAN NOT NULL,
                created_at TIMESTAMPTZ NOT NULL,
                updated_at TIMESTAMPTZ NOT NULL
            );
        """)

        #menu_items table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS staging.menu_items (
                menu_item_id INTEGER PRIMARY KEY,
                restaurant_id INTEGER NOT NULL REFERENCES staging.restaurants(restaurant_id),
                item_name TEXT NOT NULL,
                description TEXT,
                price NUMERIC(12, 2),
                cost_price NUMERIC(12, 2),
                is_available BOOLEAN NOT NULL,
                created_at TIMESTAMPTZ NOT NULL,
                updated_at TIMESTAMPTZ NOT NULL
            );
        """)

        #orders table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS staging.orders (
                order_id INTEGER PRIMARY KEY,
                customer_id INTEGER NOT NULL REFERENCES staging.customers(customer_id),
                delivery_address_id INTEGER REFERENCES staging.addresses(address_id),
                order_status TEXT,
                order_total NUMERIC(12, 2),
                order_date TIMESTAMPTZ,
                created_at TIMESTAMPTZ NOT NULL,
                updated_at TIMESTAMPTZ NOT NULL
            );
        """)

        #order_items table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS staging.order_items (
                order_item_id INTEGER PRIMARY KEY,
                order_id INTEGER NOT NULL REFERENCES staging.orders(order_id),
                menu_item_id INTEGER NOT NULL REFERENCES staging.menu_items(menu_item_id),
                quantity INTEGER,
                unit_price NUMERIC(12, 2),
                discount_pct NUMERIC(5, 2),
                line_total NUMERIC(12, 2),
                created_at TIMESTAMPTZ NOT NULL,
                updated_at TIMESTAMPTZ NOT NULL
            );
        """)

        #payments table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS staging.payments (
                payment_id INTEGER PRIMARY KEY,
                order_id INTEGER NOT NULL REFERENCES staging.orders(order_id),
                payment_method TEXT,
                payment_status TEXT,
                amount NUMERIC(12, 2) NOT NULL,
                transaction_ref TEXT,
                paid_at TIMESTAMPTZ,
                created_at TIMESTAMPTZ NOT NULL,
                updated_at TIMESTAMPTZ NOT NULL
            );
        """)

        # ETL watermarks
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS staging.etl_watermarks (
                table_name TEXT PRIMARY KEY,
                last_successful_watermark TIMESTAMPTZ NOT NULL,
                recorded_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            );
        """)

        connection.commit()
        logger.info("All staging tables are ready.")

    except Exception:
        connection.rollback()
        logger.exception("Failed to create staging tables.")
        raise

    finally:
        cursor.close()
        connection.close()

def load_dataframe(table_name, dataframe):
    """
    Insert new records or update existing records
    in the corresponding staging table.
    """

    if table_name not in PRIMARY_KEYS:
        raise ValueError(
            f"Unsupported staging table: {table_name}"
        )

    if dataframe.empty:
        logger.info(
            "No rows to load into staging.%s",
            table_name
        )
        return 0

    columns = list(dataframe.columns)
    primary_key = PRIMARY_KEYS[table_name]

    if primary_key not in columns:
        raise ValueError(
            f"Primary key '{primary_key}' missing from "
            f"{table_name} data."
        )

    update_columns = [
        column for column in columns
        if column != primary_key
    ]

    if not update_columns:
        raise ValueError(
            f"No updateable columns found for {table_name}."
        )

    column_names = sql.SQL(", ").join(
        sql.Identifier(column)
        for column in columns
    )

    update_clause = sql.SQL(", ").join(
        sql.SQL("{} = EXCLUDED.{}").format(
            sql.Identifier(column),
            sql.Identifier(column)
        )
        for column in update_columns
    )

    insert_query = sql.SQL("""
        INSERT INTO staging.{} ({})
        VALUES %s
        ON CONFLICT ({})
        DO UPDATE SET {}
    """).format(
        sql.Identifier(table_name),
        column_names,
        sql.Identifier(primary_key),
        update_clause
    )

    # Convert pandas missing values into Python None
    # so PostgreSQL receives SQL NULL.
    clean_dataframe = (
        dataframe.astype(object)
        .where(pd.notna(dataframe), None)
    )

    records = list(
        clean_dataframe.itertuples(
            index=False,
            name=None
        )
    )

    connection = get_warehouse_connection()
    cursor = connection.cursor()

    try:
        execute_values(
            cursor,
            insert_query.as_string(connection),
            records,
            page_size=1000
        )

        connection.commit()

        logger.info(
            "Loaded %s rows into staging.%s",
            len(records),
            table_name
        )

        return len(records)

    except Exception:
        connection.rollback()

        logger.exception(
            "Failed to load data into staging.%s",
            table_name
        )

        raise

    finally:
        cursor.close()
        connection.close()

def get_watermark(table_name):
    """Retrieve the last successful watermark for a table."""

    if table_name not in PRIMARY_KEYS:
        raise ValueError(f"Unsupported table: {table_name}")

    connection = get_warehouse_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT last_successful_watermark
            FROM staging.etl_watermarks
            WHERE table_name = %s;
        """, (table_name,))

        result = cursor.fetchone()

        if result is None:
            return None

        return result[0]

    finally:
        cursor.close()
        connection.close()

def save_watermark(table_name, watermark):
    """Save or update a table's successful extraction watermark."""

    if table_name not in PRIMARY_KEYS:
        raise ValueError(f"Unsupported table: {table_name}")

    connection = get_warehouse_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO staging.etl_watermarks (
                table_name,
                last_successful_watermark
            )
            VALUES (%s, %s)
            ON CONFLICT (table_name)
            DO UPDATE SET
                last_successful_watermark = EXCLUDED.last_successful_watermark,
                recorded_at = NOW();
        """, (table_name, watermark))

        connection.commit()

        logger.info(
            "Saved watermark for %s: %s",
            table_name,
            watermark
        )

    except Exception:
        connection.rollback()
        logger.exception(
            "Failed to save watermark for %s",
            table_name
        )
        raise

    finally:
        cursor.close()
        connection.close()

