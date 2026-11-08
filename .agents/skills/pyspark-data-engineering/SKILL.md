---
name: pyspark-data-engineering
description: Production PySpark, Spark SQL, and distributed data processing engine patterns. Covers DataFrame optimization, shuffle tuning, broadcast joins, data skew handling, Delta Lake/Iceberg ACID merges, and Structured Streaming.
metadata:
  origin: custom
---

# PySpark Data Engineering (`pyspark-data-engineering`)

Comprehensive guide and patterns for designing, optimizing, and debugging distributed data pipelines using Apache Spark and PySpark.

---

## When to Activate

- Writing or reviewing PySpark batch or streaming pipelines.
- Diagnosing Spark execution failures: Out Of Memory (OOM), executor loss, spill to disk, or long-running skewed tasks.
- Implementing Lakehouse table formats (Delta Lake, Apache Iceberg) with ACID merges and schema evolution.
- Building real-time streaming jobs with Spark Structured Streaming and Kafka.
- Answering Data Engineering assessment questions on Spark internals, Catalyst optimizer, and shuffle mechanics.

---

## Core Architecture & Execution Model

- **Driver vs Executors**: Driver coordinates the SparkContext, creates DAGs, plans stages, and schedules tasks. Executors execute tasks and store cached data.
- **Transformations vs Actions**:
  - *Narrow Transformations (No Shuffle)*: `map()`, `filter()`, `select()`, `withColumn()`, `union()` — executed in-partition.
  - *Wide Transformations (Shuffle Required)*: `groupBy()`, `join()`, `distinct()`, `repartition()`, `orderBy()` — data redistributed across nodes.
  - *Actions (Trigger DAG Evaluation)*: `count()`, `collect()`, `write`, `take()`, `show()`, `first()`. Never call `.collect()` on large datasets.

---

## Performance Optimization Patterns

### 1. Broadcast Joins (Avoid Shuffle)
When joining a large fact dataset with a small dimension table (< 10MB default, tunable up to 100MB):

```python
from pyspark.sql.functions import broadcast

# Forces Spark to broadcast the small dimension to all executors, eliminating network shuffle
df_joined = df_fact.join(broadcast(df_dim), "customer_id", "left")
```

### 2. Handling Data Skew with Salting
When a single join key has millions of records (e.g. `user_id = NULL` or a power user), causing one task to stall at 99%:

```python
import pyspark.sql.functions as F

# Step 1: Add a random salt (e.g. 0 to 9) to the skewed key on the large table
SALT_BUCKETS = 10
df_skewed = df_fact.withColumn("salt", F.concat(F.col("key"), F.lit("_"), F.floor(F.rand() * SALT_BUCKETS)))

# Step 2: Replicate the lookup dimension table across all salt values
df_dim_exploded = (
    df_dim.withColumn("salt_id", F.explode(F.array([F.lit(i) for i in range(SALT_BUCKETS)])))
    .withColumn("salt", F.concat(F.col("key"), F.lit("_"), F.col("salt_id")))
)

# Step 3: Join on the salted key
df_result = df_skewed.join(df_dim_exploded, "salt", "inner").drop("salt", "salt_id")
```

### 3. Repartition vs Coalesce
- **`repartition(n, *cols)`**: Full shuffle across the cluster. Use to increase partition count, balance partition sizes, or partition by high-cardinality keys.
- **`coalesce(n)`**: Minimizes data movement by merging existing local partitions. **Never shuffles**. Only use to *decrease* partition count (e.g., right before writing output files to prevent the "small files problem").

### 4. Adaptive Query Execution (AQE)
Enable AQE in Spark 3.x+ for dynamic runtime optimizations:
```python
spark.conf.set("spark.sql.adaptive.enabled", "true")
spark.conf.set("spark.sql.adaptive.coalescePartitions.enabled", "true")
spark.conf.set("spark.sql.adaptive.skewJoin.enabled", "true")
spark.conf.set("spark.sql.adaptive.localShuffleReader.enabled", "true")
```

---

## Window Functions in PySpark

Common analytical patterns (Ranking, Running Total, Lag/Lead):

```python
from pyspark.sql.window import Window
import pyspark.sql.functions as F

# Define window specification
window_dept = Window.partitionBy("department_id").orderBy(F.col("salary").desc())
window_running = (
    Window.partitionBy("customer_id")
    .orderBy("order_date")
    .rowsBetween(Window.unboundedPreceding, Window.currentRow)
)

# Apply window functions
df_enriched = (
    df.withColumn("dense_rank", F.dense_rank().over(window_dept))
    .withColumn("running_total", F.sum("amount").over(window_running))
    .withColumn("prev_order_date", F.lag("order_date", 1).over(Window.partitionBy("customer_id").orderBy("order_date")))
)
```

---

## Lakehouse ACID Merges (Delta Lake / Iceberg)

### Delta Lake Upsert / Merge
```python
from delta.tables import DeltaTable

delta_target = DeltaTable.forPath(spark, "/data/lakehouse/silver/customers")

delta_target.alias("t").merge(
    source=df_updates.alias("s"),
    condition="t.customer_id = s.customer_id",
).whenMatchedUpdate(
    condition="s.updated_at > t.updated_at",
    set={
        "name": "s.name",
        "email": "s.email",
        "status": "s.status",
        "updated_at": "s.updated_at",
    },
).whenNotMatchedInsert(
    values={
        "customer_id": "s.customer_id",
        "name": "s.name",
        "email": "s.email",
        "status": "s.status",
        "created_at": "s.created_at",
        "updated_at": "s.updated_at",
    }
).execute()
```

### Table Maintenance & Compaction
```python
# Compact small files into optimal 128MB-1GB files
delta_target.optimize().executeCompaction()

# Remove deleted files older than retention threshold (default 7 days)
delta_target.vacuum(retentionHours=168)
```

---

## Structured Streaming with Kafka

```python
# Read stream from Kafka
df_kafka = (
    spark.readStream.format("kafka")
    .option("kafka.bootstrap.servers", "localhost:9092")
    .option("subscribe", "orders_topic")
    .option("startingOffsets", "latest")
    .load()
)

# Parse JSON payload with watermarking for late-arriving events
df_parsed = (
    df_kafka.selectExpr("CAST(value AS STRING) as json_payload", "timestamp")
    .select(F.from_json("json_payload", order_schema).alias("data"), "timestamp")
    .select("data.*", "timestamp")
    .withWatermark("timestamp", "10 minutes")
)

# Write stream to Delta sink with checkpointing
query = (
    df_parsed.writeStream.format("delta")
    .outputMode("append")
    .option("checkpointLocation", "/data/checkpoints/orders_stream")
    .start("/data/lakehouse/silver/orders")
)
query.awaitTermination()
```
