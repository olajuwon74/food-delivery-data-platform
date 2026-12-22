
import time

import pandas as pd
from sqlalchemy import text

from src.db import get_source_engine
from src.logger import logger


SOURCE_TABLES = {
    "customers",
    "addresses",
    "cuisines",
    "restaurants",
    "menu_items",
    "orders",
    "order_items",
    "payments",
}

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

def build_extraction_query(table_name, watermark=None, cutoff=None):
    """Build a validated source extraction query."""
    if table_name not in SOURCE_TABLES:
        raise ValueError(f"Unsupported source table, {table_name} not found")
    
    query = f"select * from food_delivery.{table_name}"
    conditions = []
    parameters = {}

    if watermark is not None:
        conditions.append("updated_at > :watermark")
        parameters["watermark"] = watermark
    
    if cutoff is not None:
        conditions.append("updated_at <= :cutoff")
        parameters["cutoff"] = cutoff

    if conditions:
        query += " Where " + " and ".join(conditions)
    
    query += f" order by updated_at, {PRIMARY_KEYS[table_name]}"

    return text(query), parameters

def get_source_cutoff():
    """Get a consistent timestamp from the source database."""
    for attempt in range (1, 4):
        engine = None

        try:
            logger.info(
                "Getting source extraction cutoff (attempt %s)", attempt
            )
            engine = get_source_engine()
            with engine.connect() as connection:
                cutoff = connection.execute(
                    text("select current_timestamp")
                ).scalar_one()

            logger.info(
                "Source extraction cutoff: %s", cutoff
            )
            return cutoff
        except Exception as error:
            logger.error(
                "Failed to get source cutoff on attempt %s: %s",
                attempt,
                error
            )

            if "EMAXCONNSESSION" in str(error):
                raise

            if attempt == 3:
                raise
            time.sleep(2)

        finally:
            if engine is not None:
                engine.dispose()

def extract_table(table_name, watermark, cutoff):
    """Extract a complete table or its incremental changes."""
    query, parameters = build_extraction_query(table_name, watermark, cutoff)
    for attempt in range (1, 4):
        engine = None
        
        try:
            logger.info(
                "Extracting %s (attempt %s)",
                table_name,
                attempt
            )
            engine = get_source_engine()
            with engine.connect() as connection:
                dataframe = pd.read_sql_query(
                    query,
                    connection,
                    params=parameters
                )
            logger.info(
                 "Extracted %s rows from %s",
                 len(dataframe),
                 table_name
            )

            return dataframe
        except Exception as error:
            logger.error(
                "Extraction failed for %s on attempt %s: %s",
                table_name,
                attempt,
                error
            )

            if "EMAXCONNSESSION" in str(error):
                raise

            if attempt == 3:
                raise

            time.sleep(2)

        finally:
            if engine is not None:
                engine.dispose()

def extract_table_in_chunks(table_name, chunksize = 1000, watermark=None, cutoff=None):
    """Extract records in chunks while keeping the connection open."""

    if chunksize <= 0:
        raise ValueError("Chunksize must be greater than zero")
    
    query, parameters = build_extraction_query(
        table_name,
        watermark,
        cutoff
    )

    for attempt in range(1, 4):
        engine = None
        extracted_chunks = []

        try:
            logger.info(
                "Extracting %s in chunks of %s (attempt %s)",
                table_name,
                chunksize,
                attempt
            )

            engine = get_source_engine()

            with engine.connect() as connection:
                chunks = pd.read_sql_query(
                    query,
                    connection,
                    params=parameters,
                    chunksize=chunksize
                )


                for chunk in chunks:
                    logger.info(
                        "Extracted %s rows from %s",
                        len(chunk),
                        table_name
                    )
                    extracted_chunks.append(chunk)

        except Exception as error:
            logger.error(
                "Chunked extraction failed for %s on attempt %s: %s",
                table_name,
                attempt,
                error
            )

            if "EMAXCONNSESSION" in str(error):
                raise

            if attempt == 3:
                raise

            time.sleep(2)
            continue

        finally:
            if engine is not None:
                engine.dispose()

        for chunk in extracted_chunks:
            yield chunk
        return