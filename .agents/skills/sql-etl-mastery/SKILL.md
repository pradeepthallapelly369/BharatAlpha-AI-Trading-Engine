---
name: sql-etl-mastery
description: High-performance SQL patterns for ETL pipelines, data transformations, and lakehouse querying. Covers high-watermark incremental loads, CDC deduplication, MERGE/UPSERTs, window analytics, date spines, and query optimization (SARGable predicates, join types).
metadata:
  origin: custom
---

# SQL for ETL Mastery (`sql-etl-mastery`)

Production-grade SQL patterns, transformation strategies, and performance tuning for Data Engineers working with modern cloud warehouses (Snowflake, BigQuery, Databricks, PostgreSQL, Redshift).

---

## When to Activate

- Writing SQL transformation logic for batch or incremental ETL/ELT jobs.
- Implementing Change Data Capture (CDC) deduplication and state reconstruction.
- Optimizing slow queries, resolving full table scans, or eliminating spill to disk.
- Generating calendar date spines, rolling windows, or complex group-by sets (`ROLLUP`, `CUBE`, `GROUPING SETS`).
- Tuning joins, partitions, and indexes for analytical query engines.

---

## High-Watermark Incremental Load Pattern

Extract only mutated or newly inserted rows since the last successful pipeline execution:

```sql
-- Step 1: Read new records using the previous high-watermark timestamp
WITH IncrementalBatch AS (
    SELECT 
        s.*,
        ROW_NUMBER() OVER (
            PARTITION BY s.customer_id 
            ORDER BY s.updated_at DESC
        ) AS row_num
    FROM staging_customers s
    WHERE s.updated_at > (SELECT COALESCE(MAX(watermark_timestamp), '1970-01-01') FROM etl_watermark_log WHERE pipeline_name = 'customers_etl')
)
-- Step 2: Deduplicate within the batch (keep latest state per natural key)
SELECT * 
FROM IncrementalBatch 
WHERE row_num = 1;
```

---

## Production MERGE / UPSERT Patterns

### 1. ANSI SQL / Snowflake / BigQuery / Databricks Delta
```sql
MERGE INTO target_dim_customer t
USING (
    SELECT customer_id, name, email, address, updated_at
    FROM staged_updates
) s
ON t.customer_id = s.customer_id
WHEN MATCHED AND s.updated_at > t.updated_at THEN
    UPDATE SET 
        t.name = s.name,
        t.email = s.email,
        t.address = s.address,
        t.updated_at = s.updated_at
WHEN NOT MATCHED THEN
    INSERT (customer_id, name, email, address, created_at, updated_at)
    VALUES (s.customer_id, s.name, s.email, s.address, s.updated_at, s.updated_at);
```

### 2. PostgreSQL `ON CONFLICT` Upsert
```sql
INSERT INTO target_dim_customer (customer_id, name, email, address, updated_at)
SELECT customer_id, name, email, address, updated_at
FROM staged_updates
ON CONFLICT (customer_id) 
DO UPDATE SET
    name = EXCLUDED.name,
    email = EXCLUDED.email,
    address = EXCLUDED.address,
    updated_at = EXCLUDED.updated_at
WHERE EXCLUDED.updated_at > target_dim_customer.updated_at;
```

---

## Date Spine & Continuous Reporting

When aggregating metrics over time, days with zero activity disappear unless joined to a complete date spine:

```sql
-- Generate Date Spine across different engines:

-- PostgreSQL:
WITH DateSpine AS (
    SELECT generate_series('2026-01-01'::date, '2026-12-31'::date, '1 day'::interval)::date AS calendar_date
)
-- Snowflake:
WITH DateSpine AS (
    SELECT DATEADD('day', SEQ4(), '2026-01-01'::date) AS calendar_date
    FROM TABLE(GENERATOR(ROWCOUNT => 365))
)
-- BigQuery:
WITH DateSpine AS (
    SELECT calendar_date
    FROM UNNEST(GENERATE_DATE_ARRAY('2026-01-01', '2026-12-31', INTERVAL 1 DAY)) AS calendar_date
)

-- Left join date spine to transaction metrics
SELECT 
    d.calendar_date,
    COALESCE(COUNT(o.order_id), 0) AS total_orders,
    COALESCE(SUM(o.amount), 0.0) AS total_revenue
FROM DateSpine d
LEFT JOIN orders o ON d.calendar_date = o.order_date
GROUP BY d.calendar_date
ORDER BY d.calendar_date;
```

---

## Multi-Dimensional Aggregations (`GROUPING SETS`, `ROLLUP`, `CUBE`)

Compute multiple levels of aggregation in a single query pass without expensive `UNION ALL`s:

```sql
SELECT 
    country,
    region,
    product_category,
    SUM(revenue) AS total_revenue,
    GROUPING(country) AS is_country_subtotal,
    GROUPING(region) AS is_region_subtotal
FROM sales
GROUP BY ROLLUP (country, region, product_category);
```

---

## SARGable Queries & Optimization Rules

1. **Avoid Functions on Indexed / Partition Filter Columns**:
   - ❌ **Non-SARGable (Forces Full Table Scan)**:
     `WHERE DATE(created_at) = '2026-11-08'`
   - ✅ **SARGable (Enables Partition Pruning & Index Scan)**:
     `WHERE created_at >= '2026-11-08 00:00:00' AND created_at < '2026-11-09 00:00:00'`

2. **Avoid Type Mismatches in Joins**:
   - Joining a `VARCHAR` column to an `INTEGER` column prevents index usage and triggers an implicit `CAST` on every row. Always cast explicitly or align schema types.

3. **Join Types in Analytical Engines**:
   - **Hash Join**: Default for medium-large equijoins; builds in-memory hash table of smaller table. Fails if memory is exceeded (spills to disk).
   - **Merge Join (Sort-Merge Join)**: Efficient for pre-sorted datasets; scales gracefully to massive tables.
   - **Nested Loop Join**: Fast only when outer table is very small and inner table has a direct index lookup. Devastatingly slow ($O(N \times M)$) on large unindexed tables.
