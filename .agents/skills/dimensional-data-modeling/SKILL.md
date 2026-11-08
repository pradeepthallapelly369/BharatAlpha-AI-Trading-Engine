---
name: dimensional-data-modeling
description: Enterprise data warehousing and dimensional modeling based on Ralph Kimball methodology. Covers Star and Snowflake schemas, Fact and Dimension tables, Slowly Changing Dimensions (SCD Types 0-6), and Lakehouse Medallion architecture.
metadata:
  origin: custom
---

# Dimensional Data Modeling (`dimensional-data-modeling`)

Industry-standard dimensional modeling guidelines and architectures for enterprise data warehouses and lakehouses (Snowflake, BigQuery, Databricks, Redshift).

---

## When to Activate

- Designing schema models for analytics, business intelligence, or reporting marts.
- Choosing between Star Schema, Snowflake Schema, or One Big Table (OBT).
- Implementing Fact and Dimension tables in SQL, dbt, or PySpark.
- Implementing Slowly Changing Dimensions (SCD Types 1, 2, 3, 4, 6).
- Answering Data Engineering interviews or certification exams on data warehouse modeling.

---

## Kimball Star Schema vs Snowflake vs OBT

| Feature | Star Schema | Snowflake Schema | One Big Table (OBT) |
| :--- | :--- | :--- | :--- |
| **Structure** | De-normalized dimensions joined directly to central Fact | Normalized dimensions (3NF) sub-divided into sub-tables | Single denormalized flat table |
| **Join Cost** | Low (Single-level joins) | High (Multi-level cascading joins) | Zero joins (pre-joined) |
| **Storage** | Moderate redundancy | Minimal redundancy | High data redundancy |
| **Best Engine** | Modern Cloud DWHs (Snowflake, BigQuery, Redshift) | Legacy RDBMS with tight storage limits | Columnar engines with fast scans (ClickHouse, BigQuery) |
| **BI Friendliness**| Excellent, intuitive for BI tools | Poor, confusing navigation for business analysts | Fast for simple queries; hard to maintain grain |

---

## Fact Table Architectures

### 1. Transaction Fact
- **Grain**: One row per distinct event occurrence (e.g., each line item in a sales receipt, ATM withdrawal).
- **Properties**: Most detailed, append-only, high volume.
- **Example**: `fact_sales (order_id, product_id, customer_id, store_id, date_key, quantity, amount)`

### 2. Periodic Snapshot Fact
- **Grain**: One row per entity for a regular time interval (e.g., daily bank balance, monthly warehouse inventory).
- **Properties**: Captures cumulative state at a point in time; non-additive across time, but additive across dimensions.
- **Example**: `fact_inventory_daily_snapshot (date_key, warehouse_id, product_id, stock_on_hand, reserved_qty)`

### 3. Accumulating Snapshot Fact
- **Grain**: One row per process lifecycle instance (e.g., order fulfillment pipeline).
- **Properties**: Row is updated multiple times as milestone events occur. Contains multiple foreign key date columns representing each stage.
- **Example**: `fact_order_fulfillment (order_id, customer_id, order_date_key, packed_date_key, shipped_date_key, delivered_date_key, delivery_duration_hours)`

### 4. Factless Fact
- **Grain**: Captures events or coverage relationships without numerical measures.
- **Types**:
  - *Event Tracking*: Student attendance (`date_key, student_id, course_id`).
  - *Coverage*: Promotion eligibility (`promotion_id, product_id, store_id`) showing which products were on promotion even if none were sold.

---

## Dimension Table Types

1. **Conformed Dimension**: Standardized dimension shared across multiple fact tables/data marts (e.g., `dim_date`, `dim_customer`). Enables cross-mart drilling ("Bus Architecture").
2. **Role-Playing Dimension**: A single dimension table referenced multiple times in the same fact table with different semantic roles (e.g., `dim_date` referenced as `order_date`, `ship_date`, and `payment_date`).
3. **Degenerate Dimension**: An identifier stored directly in the fact table without a corresponding dimension table because all attributes reside in other dimensions (e.g., `order_number`, `invoice_number`).
4. **Junk Dimension**: Consolidation of low-cardinality flags, indicators, and status codes into a single lookup table to avoid polluting fact tables with 15 boolean columns.
5. **Outrigger Dimension**: A secondary dimension referenced by another dimension (e.g., `dim_customer` references `dim_geographic_region`). Use sparingly to avoid excessive normalization.

---

## Slowly Changing Dimensions (SCD) Guide

### SCD Type 1: Overwrite (No History)
Updates the current attribute in place. Historical values are lost.
```sql
UPDATE dim_customer
SET address = '123 New Street, Austin, TX',
    updated_at = CURRENT_TIMESTAMP
WHERE customer_id = 4501;
```

### SCD Type 2: Add New Row (Full Historical Traceability)
Maintains complete history by creating a new version of the row with effective dates and an `is_current` boolean flag.

```sql
-- DDL Schema
CREATE TABLE dim_customer (
    customer_sk BIGINT PRIMARY KEY, -- Surrogate Key (Auto-inc or Hash)
    customer_id INT NOT NULL,        -- Natural / Business Key
    name VARCHAR(100),
    address VARCHAR(255),
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    is_current BOOLEAN NOT NULL
);

-- ETL Step 1: Expire existing active record
UPDATE dim_customer
SET end_date = CURRENT_DATE - INTERVAL '1 day',
    is_current = FALSE
WHERE customer_id = 4501 AND is_current = TRUE;

-- ETL Step 2: Insert new active record
INSERT INTO dim_customer (customer_sk, customer_id, name, address, start_date, end_date, is_current)
VALUES (
    hash(concat(4501, CURRENT_DATE)),
    4501,
    'Jane Doe',
    '123 New Street, Austin, TX',
    CURRENT_DATE,
    '9999-12-31',
    TRUE
);
```

### SCD Type 3: Add Previous Column (Limited History)
Maintains current and immediate previous value in separate columns of the same row.
```sql
UPDATE dim_customer
SET previous_address = current_address,
    current_address = '123 New Street, Austin, TX',
    effective_date = CURRENT_DATE
WHERE customer_id = 4501;
```

### SCD Type 6: Hybrid (1 + 2 + 3)
Contains rows for history (Type 2), but keeps an additional `current_attribute` column updated across all historical records (Type 1) so queries can easily filter by either historical or current values.

---

## Surrogate Keys vs Natural Keys
- **Never join facts to dimensions on mutable natural/business keys**.
- **Surrogate Key Advantages**:
  - Decouples warehouse from source operational system changes.
  - Required for SCD Type 2 where one natural key has multiple versions.
  - High join performance when using integer or compact 64-bit hash keys.
- **Hash Surrogate Keys (MD5 / SHA-256)**:
  `MD5(COALESCE(CAST(natural_key AS VARCHAR), '') || '|' || COALESCE(CAST(start_date AS VARCHAR), ''))`
