---
name: data-quality-testing
description: Data quality engineering, automated testing, and observability for enterprise pipelines. Covers Great Expectations, Soda Core, PyDeequ for Spark, the 6 core quality dimensions, schema drift detection, and quarantine dead-letter queues.
metadata:
  origin: custom
---

# Data Quality & Observability (`data-quality-testing`)

Architectural patterns for enforcing data contracts, validating inputs and outputs, and preventing silent data corruption across ETL/ELT pipelines.

---

## When to Activate

- Designing automated data validation suites for batch or streaming pipelines.
- Implementing data quality gates using Great Expectations, Soda Core, or PyDeequ.
- Handling schema drift, null rate spikes, volume anomalies, or duplicate records.
- Building quarantine and Dead Letter Queue (DLQ) isolation workflows.
- Answering questions on data governance, data observability, or pipeline testing.

---

## The Six Core Dimensions of Data Quality

| Dimension | Description | Typical Test / Expectation |
| :--- | :--- | :--- |
| **Completeness** | No missing or null values in required attributes | `expect_column_values_to_not_be_null` |
| **Uniqueness** | No duplicate records for primary / business keys | `expect_column_values_to_be_unique` |
| **Validity** | Data adheres to defined formats, types, and domains | `expect_column_values_to_match_regex`, `accepted_values` |
| **Accuracy** | Data values reflect real-world values within boundaries | `expect_column_values_to_be_between(min=0, max=100000)` |
| **Consistency** | Referential integrity between facts and dimensions | `expect_column_values_to_be_in_set`, Foreign Key tests |
| **Timeliness** | Data lands within expected SLA freshness window | `max(event_timestamp) >= NOW() - INTERVAL '2 hours'` |

---

## Great Expectations Implementation Pattern

Define declarative expectation suites in Python:

```python
import great_expectations as gx

context = gx.get_context()
validator = context.sources.pandas_default.read_parquet("s3://silver-bucket/orders.parquet")

# 1. Uniqueness & Completeness
validator.expect_column_values_to_be_unique(column="order_id")
validator.expect_column_values_to_not_be_null(column="order_id")
validator.expect_column_values_to_not_be_null(column="customer_id")

# 2. Value Boundaries & Accepted Domains
validator.expect_column_values_to_be_between(column="total_amount", min_value=0.01, max_value=50000.00)
validator.expect_column_values_to_be_in_set(
    column="order_status", value_set=["placed", "processing", "shipped", "delivered", "cancelled"]
)

# 3. Format & Regex Validation
validator.expect_column_values_to_match_regex(
    column="customer_email", regex=r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
)

# 4. Volume Sanity Check (Prevent zero-byte or truncated loads)
validator.expect_table_row_count_to_be_between(min_value=1000, max_value=500000)

# Run checkpoint
results = validator.validate()
if not results.success:
    raise ValueError(f"Data quality checks failed: {results.statistics}")
```

---

## PyDeequ for Big Data (PySpark at Scale)

When verifying billions of rows where in-memory validation is impossible, run PyDeequ on Apache Spark:

```python
from pydeequ.checks import Check, CheckLevel
from pydeequ.verification import VerificationEngine, VerificationSuite

check = (
    Check(spark, CheckLevel.Error, "Orders Silver Layer Constraints")
    .isComplete("order_id")
    .isUnique("order_id")
    .isComplete("customer_id")
    .isNonNegative("total_amount")
    .isContainedIn("status", ["ACTIVE", "PENDING", "CLOSED"])
    .hasCompleteness("shipping_address", lambda x: x >= 0.95)  # Allow at most 5% nulls
)

verification_result = (
    VerificationEngine(spark).onData(df_orders).addCheck(check).run()
)

if verification_result.status != "Success":
    print("Verification failed! Inspect details:")
    for check_result in verification_result.checkResults:
        print(check_result)
```

---

## Quarantine & Dead Letter Queue (DLQ) Architecture

Never let bad data fail an entire multi-million row batch silently or halt critical analytics.

### Quarantine Pattern:
```python
# Split incoming data into Clean vs Quarantined
df_validated = df_raw.withColumn(
    "is_valid",
    (F.col("order_id").isNotNull())
    & (F.col("customer_id").isNotNull())
    & (F.col("total_amount") > 0)
    & (F.col("order_date") <= F.current_date()),
)

df_clean = df_validated.filter("is_valid = true").drop("is_valid")
df_quarantine = (
    df_validated.filter("is_valid = false")
    .withColumn("rejection_timestamp", F.current_timestamp())
    .withColumn("rejection_reason", F.lit("Failed schema or negative total_amount"))
)

# Load clean records to production Silver mart
df_clean.write.format("delta").mode("append").save("/lakehouse/silver/orders")

# Route quarantined records to DLQ table for alert investigation
df_quarantine.write.format("delta").mode("append").save("/lakehouse/quarantine/orders_dlq")
```
