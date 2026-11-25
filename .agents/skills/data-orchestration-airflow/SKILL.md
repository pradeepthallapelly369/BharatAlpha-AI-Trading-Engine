---
name: data-orchestration-airflow
description: Production Apache Airflow workflow orchestration patterns. Covers Airflow 2.x/3.x TaskFlow API, dynamic task mapping, sensors and deferrable operators, backfills, idempotency, retry strategies, and DAG testing.
metadata:
  origin: custom
---

# Data Orchestration with Apache Airflow (`data-orchestration-airflow`)

Best practices and production patterns for orchestrating robust, idempotent ETL/ELT data pipelines using Apache Airflow.

---

## When to Activate

- Designing, writing, or reviewing Apache Airflow DAGs.
- Migrating classic operator DAGs to modern TaskFlow API (`@dag`, `@task`).
- Setting up dynamic task mapping (`expand()`) or data-driven scheduling.
- Debugging pipeline bottlenecks, scheduler latency, worker task slot exhaustion, or stuck sensors.
- Implementing safe backfills, idempotency, retries, and SLA monitoring.

---

## Modern TaskFlow API Pattern

The TaskFlow API eliminates boilerplate operators and manages XCom data passing seamlessly:

```python
from datetime import datetime, timedelta
from airflow.decorators import dag, task
import requests


@dag(
    dag_id="etl_customer_analytics_v1",
    description="Daily ETL pipeline extracting customer transactions and updating marts",
    start_date=datetime(2026, 1, 1),
    schedule="@daily",
    catchup=False,  # Prevent runaway executions of historic runs upon DAG creation
    default_args={
        "owner": "data-team",
        "depends_on_past": False,
        "retries": 3,
        "retry_delay": timedelta(minutes=5),
        "retry_exponential_backoff": True,
        "max_retry_delay": timedelta(minutes=30),
        "execution_timeout": timedelta(hours=2),
    },
    tags=["etl", "customers", "marts"],
)
def customer_pipeline():

    @task(task_id="extract_raw_orders")
    def extract() -> dict:
        # Extract metadata or small pointers, NEVER return large DataFrames via XCom
        return {"source_path": "s3://raw-bucket/orders/2026-11-08.json", "record_count": 14200}

    @task(task_id="transform_orders")
    def transform(meta: dict) -> dict:
        # Trigger transformation engine (e.g. Spark / dbt / SQL)
        print(f"Processing data from: {meta['source_path']}")
        return {"silver_path": "s3://silver-bucket/orders/2026-11-08.parquet"}

    @task(task_id="load_to_warehouse")
    def load(result: dict):
        print(f"Loading into data warehouse: {result['silver_path']}")

    raw_meta = extract()
    transformed = transform(raw_meta)
    load(transformed)


customer_pipeline_dag = customer_pipeline()
```

---

## Dynamic Task Mapping (`expand()`)
Process unknown or variable numbers of inputs at runtime in parallel without hardcoding tasks:

```python
from airflow.decorators import dag, task
from datetime import datetime


@dag(dag_id="dynamic_file_processor", start_date=datetime(2026, 1, 1), schedule=None)
def dynamic_dag():

    @task
    def get_source_files() -> list:
        # Discovers partitions/files dynamically
        return ["file_a.csv", "file_b.csv", "file_c.csv"]

    @task
    def process_file(filename: str):
        print(f"Processing {filename}")

    files = get_source_files()
    # Expands process_file across the list returned by get_source_files
    process_file.expand(filename=files)


dynamic_dag = dynamic_dag()
```

---

## Sensors & Deferrable Operators (Avoid Worker Slot Starvation)

Standard sensors continuously occupy an Airflow worker slot while waiting for files/events, starving the cluster.

### Best Practices:
1. **Always use `mode="reschedule"`** on standard sensors so the worker slot is released between checks:
```python
from airflow.sensors.filesystem import FileSensor

file_sensor = FileSensor(
    task_id="wait_for_incoming_file",
    filepath="s3://raw-landing/daily_feed.done",
    poke_interval=60,  # Check every 60 seconds
    timeout=3600,  # Fail if file does not arrive within 1 hour
    mode="reschedule",  # Releases worker slot between checks!
)
```
2. **Use Deferrable Operators / Async Triggers**:
   In Airflow 2.2+, use deferrable operators (e.g., `TimeSensorAsync`, `TriggerDagRunOperator(wait_for_completion=True, deferrable=True)`) which suspend tasks into the lightweight async triggerer process.

---

## Idempotency & Backfill Rules

1. **Deterministic Execution**:
   - Never use `datetime.now()` or `datetime.today()` inside task logic.
   - Always reference Airflow execution contexts: `data_interval_start`, `data_interval_end`, or `logical_date` (`ds`).
   ```python
   @task
   def process_partition(**context):
       # Safe, deterministic date for backfills:
       partition_date = context["ds"]  # Format: 'YYYY-MM-DD'
       print(f"Processing partition: {partition_date}")
```
2. **Partition Overwrites instead of Appends**:
   - Write output to target partition paths (`/year=2026/month=11/day=09/`).
   - Use `INSERT OVERWRITE` or `MERGE` to guarantee identical target state regardless of how many times a DAG run is retried.

---

## DAG Testing & CI/CD Quality Gates

Always validate DAG integrity with automated tests:

```python
import pytest
from airflow.models import DagBag


def test_dag_loaded_without_errors():
    dagbag = DagBag(dag_folder="dags/", include_examples=False)
    assert len(dagbag.import_errors) == 0, f"DAG import errors: {dagbag.import_errors}"


def test_dag_retries_configured():
    dagbag = DagBag(dag_folder="dags/", include_examples=False)
    for dag_id, dag in dagbag.dags.items():
        assert dag.default_args.get("retries", 0) >= 1, f"DAG {dag_id} has no retries configured"
```
