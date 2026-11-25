# ETL & Data Engineering Assessment Knowledge Base

This reference covers theoretical, architectural, and practical ETL/Data Engineering concepts asked in technical tests (BairesDev, HackerEarth, Turing, Mercer Mettl, etc.).

---

## 1. Dimensional Modeling & Schemas

### Star Schema vs Snowflake Schema
| Feature | Star Schema | Snowflake Schema |
| :--- | :--- | :--- |
| **Normalization** | De-normalized dimensions | Normalized dimensions (3NF) |
| **Complexity** | Simple joins (Fact joined to Dims) | Complex multi-level joins |
| **Query Performance** | Faster analytical read queries | Slower reads due to multiple joins |
| **Maintenance** | Higher data redundancy, simpler ETL | Lower redundancy, complex ETL |
| **Use Case** | Ideal for Data Marts / BI reporting | Data Warehouses with high storage sensitivity |

### Fact Tables Types
1. **Transaction Fact**: One row per event occurrence (e.g. retail purchase, ATM withdrawal).
2. **Periodic Snapshot Fact**: Status captured at regular intervals (e.g. daily account balance, monthly inventory).
3. **Accumulating Snapshot Fact**: Milestone-driven lifecycle stages (e.g. order placed -> packed -> shipped -> delivered).
4. **Factless Fact**: Captures events or relationships without numeric measures (e.g. student attendance tracking).

---

## 2. Slowly Changing Dimensions (SCD)
Techniques to manage history in dimension tables:

- **SCD Type 0 (Retain Original)**: No changes allowed (e.g. Date of Birth).
- **SCD Type 1 (Overwrite)**: Old data is overwritten; no history kept.
  ```sql
  UPDATE dim_customer SET address = 'New York' WHERE customer_id = 101;
  ```
- **SCD Type 2 (Add New Row)**: Full history tracked via surrogate key, `start_date`, `end_date`, and `is_current` flag.
  ```sql
  -- Step 1: Expire current record
  UPDATE dim_customer 
  SET end_date = CURRENT_DATE, is_current = FALSE 
  WHERE customer_id = 101 AND is_current = TRUE;

  -- Step 2: Insert new version
  INSERT INTO dim_customer (customer_id, address, start_date, end_date, is_current)
  VALUES (101, 'New York', CURRENT_DATE, '9999-12-31', TRUE);
  ```
- **SCD Type 3 (Add New Column)**: Tracks previous and current value side-by-side (limited history).
- **SCD Type 4 (History Table)**: Main table holds current state; companion table logs all historical mutations.
- **SCD Type 6 (Hybrid: 1 + 2 + 3)**: Row versioning with current attribute overwritten on historical rows.

---

## 3. Storage Formats & File Systems

| Format | Storage Paradigm | Splitable | Best For | Compression |
| :--- | :--- | :--- | :--- | :--- |
| **Parquet** | Columnar | Yes | Heavy OLAP aggregation, Spark, Hive | Snappy, Gzip, ZSTD |
| **ORC** | Columnar | Yes | Highly optimized for Hive & Presto | Zlib, Snappy |
| **Avro** | Row-oriented | Yes | Streaming ingestion (Kafka), schema evolution | Snappy, Deflate |
| **JSON/CSV** | Row-oriented | Limited | Interchange, raw staging | Gzip (non-splitable) |

---

## 4. PySpark & Distributed Processing Performance

### Narrow vs Wide Transformations
- **Narrow (No Shuffle)**: `map()`, `filter()`, `flatMap()`, `select()`, `union()` — executed in-partition.
- **Wide (Triggers Shuffle)**: `groupByKey()`, `reduceByKey()`, `join()`, `distinct()`, `repartition()`, `orderBy()` — data redistributed across cluster network.

### Performance Optimization Tactics
1. **Broadcast Join**: When joining a large dataset with a small dimension table (< 10-100MB), prevent shuffle:
   ```python
   from pyspark.sql.functions import broadcast

   df_joined = df_fact.join(broadcast(df_dim), "customer_id", "left")
   ```
2. **Data Skew Mitigation (Salting)**:
   - When a specific key dominates partitions (e.g. `user_id = NULL` or a massive power user), append random salt (e.g. `key_1`, `key_2`, ..., `key_N`) to spread rows evenly before joining.
3. **Partition Tuning**:
   - `repartition(N)`: Full network shuffle; increases or balances partition count.
   - `coalesce(N)`: Reduces partition count without full shuffle; merges existing partitions.
4. **Caching & Persistence**:
   - Use `df.persist(StorageLevel.MEMORY_AND_DISK)` only when an intermediate DataFrame is evaluated multiple times in separate downstream actions.

---

## 5. Pipeline Idempotency & Exactly-Once Semantics

### Idempotency Principles
- An ETL execution must produce identical target state whether run once or repeatedly.
- **Pattern**: Overwrite target partitions rather than appending directly:
  ```sql
  INSERT OVERWRITE TABLE daily_metrics PARTITION (report_date = '2026-11-09')
  SELECT ... FROM staging_data WHERE event_date = '2026-11-09';
  ```
- **Upsert / Merge Pattern**:
  ```sql
  MERGE INTO target_table t
  USING staging_table s
  ON t.id = s.id
  WHEN MATCHED THEN UPDATE SET t.val = s.val, t.updated_at = s.updated_at
  WHEN NOT MATCHED THEN INSERT (id, val, updated_at) VALUES (s.id, s.val, s.updated_at);
  ```

---

## 6. Medallion Architecture (Lakehouse)
- **Bronze (Raw)**: Append-only raw ingestion log, retaining source schema, immutable history.
- **Silver (Cleansed / Conformed)**: Deduplicated, enriched, validated data models, conformed dimensional structures.
- **Gold (Aggregated / Curated)**: Business-level aggregates, star schema marts, optimized for low-latency BI dashboards and ML feature stores.
