# Food Delivery Capstone Dataset

This is a synthetic dataset created for the practice project. It contains no real customer information.

## Files
- `source_schema.sql`: creates the PostgreSQL source tables in schema `food_delivery`.
- `load_csvs.psql`: loads all CSVs into the source schema. Run it from this directory after creating the schema.
- `data/*.csv`: source data for the eight tables.

## Load into PostgreSQL
Create a dedicated local source database, for example `food_delivery_source`, then run:

```bash
psql -d food_delivery_source -f source_schema.sql
psql -d food_delivery_source -f load_csvs.psql
```

Run the load script once on a fresh schema. It is not an upsert script; re-running it will encounter duplicate primary keys.

## Row counts
- `cuisines`: 10
- `restaurants`: 70
- `customers`: 600
- `order_items`: 12,955
- `payments`: 7,224
- `orders`: 6,000
- `addresses`: 850
- `menu_items`: 350

## Deliberate data-quality issues
The dataset includes examples of:
- Missing phone numbers, postal codes, `cost_price`, and `paid_at` values.
- Repeated customer email values and transaction references.
- Inconsistent order and payment status capitalization.
- A small number of negative quantities and non-positive order totals.
- Multiple payment attempts for some orders.
- Data spread across 2025 and 2026.

The source schema enforces primary and foreign keys, but intentionally does not enforce business-quality checks that would prevent the anomalies above. Your job is to profile and document the issues, then decide how they should be handled in staging and analytics.

## Incremental-load practice
All tables include `created_at` and `updated_at`. After the initial load, you can simulate source changes by updating selected records in PostgreSQL and advancing `updated_at`. Do not edit the CSV files as a substitute for testing the pipeline's database watermark logic.

Example:
```sql
UPDATE food_delivery.orders
SET order_status = 'Delivered',
    updated_at = CURRENT_TIMESTAMP
WHERE order_id IN (12, 25, 38);
```

## Optional read-only source role
To mirror the original capstone's read-only source-access rule, create a dedicated reader after loading the tables. Run the following as the database owner, replacing the password with your own local value:

```sql
CREATE ROLE food_delivery_reader LOGIN PASSWORD 'choose-your-own-password';
GRANT CONNECT ON DATABASE food_delivery_source TO food_delivery_reader;
GRANT USAGE ON SCHEMA food_delivery TO food_delivery_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA food_delivery TO food_delivery_reader;
ALTER DEFAULT PRIVILEGES IN SCHEMA food_delivery
GRANT SELECT ON TABLES TO food_delivery_reader;
```

Use this role in the pipeline's source connection. Use a separate local PostgreSQL database and credentials for the warehouse. Do not put real passwords in Git.
