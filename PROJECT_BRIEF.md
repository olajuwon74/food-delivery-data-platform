# Capstone Project Brief: Food Delivery Data Platform

## 1. Business scenario
You have joined a food delivery marketplace as a junior data engineer. The business operates across several cities and receives orders from customers who purchase menu items from partner restaurants. The operational PostgreSQL database is designed for transactions, changes throughout the day, and contains data-quality issues. Analysts need a separate, reliable analytical warehouse.

Your task is to build an end-to-end data pipeline that extracts source data, loads it into a separate PostgreSQL warehouse, transforms it into a tested dimensional model with dbt, and answers business questions using SQL.

This is a new scenario, but it deliberately covers the same skills and assessment requirements as the Online Retail Data Platform capstone.

## 2. Technology scope
Use only the technologies and concepts in the original capstone:
- Git and GitHub
- Python virtual environment and `requirements.txt`
- PostgreSQL (source and separate warehouse)
- Python, pandas, SQLAlchemy, psycopg2, and python-dotenv
- dbt with the PostgreSQL adapter
- SQL, dimensional modelling, data quality, logging, retries, and documentation

Use the Python ingestion option. Do not introduce Microsoft Fabric, Power BI, Spark, Airbyte, orchestration platforms, or unrelated services for this exercise.

## 3. Supplied data
The accompanying dataset package contains eight synthetic source tables in the `food_delivery` schema:
1. `cuisines` — cuisine categories.
2. `customers` — registered customers.
3. `addresses` — customer delivery and billing addresses.
4. `restaurants` — restaurant partners.
5. `menu_items` — restaurant menu catalogue, prices, and costs.
6. `orders` — order headers, status, customer, address, and order date.
7. `order_items` — menu items and quantities within each order; the largest transactional table.
8. `payments` — payment attempts, methods, statuses, references, and paid timestamps.

Every table includes `created_at` and `updated_at`. The dataset intentionally includes missing values, duplicate-like business values, inconsistent text, invalid numeric values, multiple payment attempts, and date variation. The exact issues are for you to discover and document rather than blindly assume.

The source database is read-only from the pipeline's perspective. Your Python code must only read from it. All writes must go to your own warehouse.

## 4. Architecture
Source PostgreSQL (`food_delivery` schema)
→ Python extraction and loading (full + incremental)
→ Warehouse PostgreSQL (`staging` schema)
→ dbt sources and staging models
→ dbt analytics marts (star schema)
→ five SQL business analyses

## 5. Part A — Project setup
- Create a GitHub repository with at least 15 meaningful commits across the project.
- Create and use a Python virtual environment.
- Maintain a `requirements.txt`.
- Use a clear, scalable folder structure.
- Keep credentials in `.env`, exclude it from Git, and commit `.env.example` with empty placeholders.
- Write a README with project purpose, architecture diagram, setup instructions, and execution instructions.
- Use small, focused commits that reflect actual project progress.

## 6. Part B — Data exploration and warehouse model
Before building the pipeline:
- Connect to the source PostgreSQL database and inspect all eight tables.
- Record row counts, column types, primary keys, foreign keys, and relationships.
- Profile nulls, duplicates, inconsistent categories, invalid values, and date anomalies.
- Design a dimensional warehouse with a staging schema and an analytics schema.
- Build at least one fact table and three dimensions, using surrogate keys for dimensions.
- Define each fact table's grain before writing transformations.
- Create `docs/warehouse_erd.md` with a Mermaid ERD and embed the ERD in the README.
- Document at least one important modelling decision and explain why you made it.

Suggested analytical design (you may improve it):
- `dim_customer`
- `dim_restaurant`
- `dim_menu_item`
- `dim_date`
- `fact_order_items` — one row per order line.
- `fact_payments` — one row per payment attempt.

You may add other dimensions if justified. Avoid unnecessary snowflaking; keep the analytical model understandable.

## 7. Part C — Python extraction and loading
Build a Python pipeline that extracts all eight source tables into the warehouse staging schema.

### Required behaviour
- Full-load small/reference tables such as `cuisines` and `restaurants` (and `menu_items` if justified).
- Incrementally extract large or frequently changing tables such as `orders`, `order_items`, and `payments` using `updated_at`.
- Store a last-successful-run watermark for incremental tables.
- Use a consistent extraction cutoff so a run has a defined upper boundary.
- Read `order_items` in chunks rather than loading the full table into memory.
- Make loading idempotent so reruns do not create duplicate primary-key records (for example, PostgreSQL `INSERT ... ON CONFLICT`).
- Save watermarks only after the corresponding load succeeds.
- Log pipeline start, end, rows extracted, rows loaded, and errors to a file under `logs/`.
- Retry transient connection failures (for example, three attempts with a wait between attempts).
- Handle and demonstrate a failed run, then recover successfully.
- Keep source access read-only. Close connections and avoid parallel source extracts.

Document the selected approach, why it was chosen, and how to run the pipeline in the README.

## 8. Part D — dbt transformations
- Declare all staging tables as dbt sources.
- Create staging models (`stg_*`) that clean and standardise each source table.
- Build analytics marts containing dimensions and fact tables.
- Include at least one incremental dbt model.
- Include at least one CSV seed and use it in a transformation (for example, an order-status mapping seed to standardise status variants).
- Add at least eight tests, including `not_null`, `unique`, `relationships`, and `accepted_values`.
- Generate dbt documentation and include a screenshot of the lineage graph.
- Ensure models are modular, readable, and traceable back to source tables.

## 9. Part E — SQL business analysis
Save five SQL queries in `sql/analysis_queries.sql`. Use the analytics models, not the raw source tables.

1. What is the monthly order revenue, and how does it compare with the previous month? Use a CTE and `LAG`.
2. What are the top five menu items by revenue within each cuisine? Use a window-function ranking approach.
3. What is each customer's lifetime value, and which tier (Gold, Silver, Bronze) do they belong to? Use `CASE` or `NTILE`.
4. What is the payment success rate by payment method?
5. How many customers are new versus returning each month?

For every query, include a one-line interpretation of the result. State metric definitions clearly (for example, whether revenue means delivered-order value or successful payment collections).

## 10. Data quality report
Create `docs/data_quality.md`. Record the issues you discover in the supplied source data, the SQL or profiling method used to detect them, their impact, and how you handle them. Distinguish between:
- Source defects you preserve for traceability.
- Values you standardise in staging.
- Records you exclude or flag in analytical models.
- Issues that require a business decision rather than silent correction.

Do not silently change source data.

## 11. Required project structure
Use a structure similar to:

```text
food-delivery-data-platform/
├── README.md
├── .env.example
├── .gitignore
├── requirements.txt
├── docs/
│   ├── warehouse_erd.md
│   ├── data_quality.md
│   └── dbt_lineage.png
├── sql/
│   ├── warehouse_ddl.sql
│   └── analysis_queries.sql
├── src/
│   ├── config.py
│   ├── db.py
│   ├── extract.py
│   ├── load.py
│   ├── logger.py
│   └── main.py
├── dbt/
│   ├── dbt_project.yml
│   ├── models/
│   │   ├── staging/
│   │   └── marts/
│   ├── seeds/
│   └── tests/
├── logs/                  # runtime logs; do not commit secrets
└── tests/
```

You may adjust names when there is a good reason, but keep the separation of responsibilities clear.

## 12. Validation and reliability evidence
Demonstrate and document:
- Source and staging row-count comparisons.
- Primary-key duplicate checks after rerunning the pipeline.
- At least one incremental run that extracts changed rows.
- A failed run and successful recovery.
- Successful dbt model execution and passing tests.
- A working dbt lineage graph.
- A fresh-clone setup test using only the README and `.env.example`.

## 13. Deliverables
1. GitHub repository with at least 15 meaningful commits.
2. README with setup, architecture, ERD, and run instructions.
3. Working Python ingestion pipeline.
4. PostgreSQL staging and analytics schemas.
5. dbt sources, staging models, marts, incremental model, seed, and tests.
6. Passing dbt test results.
7. dbt documentation and lineage screenshot.
8. `sql/analysis_queries.sql` containing all five analyses and interpretations.
9. `docs/data_quality.md`.
10. Evidence of incremental loading, idempotency, failure, and recovery.
11. A 5–10-minute project demonstration.

## 14. Assessment rubric (100 points)
| Area | Points |
|---|---:|
| Data model design (grain, keys, staging vs analytics) | 20 |
| Extract and load quality (incremental, no duplicates, failure handling) | 25 |
| dbt models and tests | 25 |
| SQL analysis | 10 |
| Reliability (run records, error handling, recovery) | 10 |
| Repository structure, README, Git history | 5 |
| Demo and explanation | 5 |
| **Total** | **100** |

## 15. Rules and constraints
- Never write to the source database.
- Never commit `.env`, passwords, or private connection configuration.
- Use a separate warehouse database for all pipeline writes.
- Close database connections and avoid parallel extracts.
- Use cursor-based incremental extraction with `updated_at`; CDC is outside scope.
- Be able to explain every major design and transformation decision.
- Keep optional stretch goals out of scope unless the core requirements are complete.

## 16. Optional stretch goals
Only after all required deliverables are complete:
- Add an external API source (for example, exchange rates) and convert order values into a common reporting currency.
- Implement SCD Type 2 for a changing customer address or restaurant attribute.
- Add a pipeline run log table recording status and row counts.
- Add dbt source freshness checks.
- Build a simple dashboard on top of the analytics marts.
