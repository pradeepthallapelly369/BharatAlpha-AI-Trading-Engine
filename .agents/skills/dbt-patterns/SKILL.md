---
name: dbt-patterns
description: Enterprise analytics engineering patterns with dbt (data build tool). Covers project modularity (staging, intermediate, marts), incremental models, merge strategies, snapshots for SCD Type 2, Jinja macros, and data testing.
metadata:
  origin: custom
---

# dbt Patterns & Analytics Engineering (`dbt-patterns`)

Industry best practices for building scalable, testable, and maintainable data transformation pipelines using dbt (Data Build Tool).

---

## When to Activate

- Designing or refactoring dbt models across Snowflake, BigQuery, Databricks, PostgreSQL, or Redshift.
- Writing incremental models (`incremental_strategy = 'merge' | 'delete+insert'`).
- Implementing SCD Type 2 dimensions using dbt snapshots.
- Setting up automated data quality tests, documentation, and lineage graphs.
- Authoring reusable Jinja macros and packages.

---

## Model Layering Architecture

Follow the standard 3-layer dbt convention:

```
models/
├── staging/       # stg_<source>__<entity>.sql (1-to-1 with raw sources, rename, cast, clean)
├── intermediate/  # int_<entity>__<transformation>.sql (Complex business logic, join intermediate entities)
└── marts/         # fct_<process>.sql & dim_<entity>.sql (Star schema consumption layer for BI/ML)
```

### 1. Staging Layer (`stg_stripe__payments.sql`)
- Source references (`{{ source('stripe', 'payment') }}`) only live in staging models.
- Cast data types, rename confusing source column names, filter deleted records.
- **Never perform multi-table joins in staging**.

```sql
with source as (
    select * from {{ source('stripe', 'payment') }}
),

renamed as (
    select
        id as payment_id,
        orderid as order_id,
        paymentmethod as payment_method,
        status as payment_status,
        -- Convert cents to dollars
        round(amount / 100.0, 2) as amount_usd,
        created as created_at
    from source
    where _fivetran_deleted is false
)

select * from renamed
```

---

## Incremental Models & Strategies

Incremental models only process new or modified data on each run, drastically reducing warehouse compute costs.

### Recommended Incremental Model Pattern:
```sql
{{
    config(
        materialized='incremental',
        unique_key='order_id',
        incremental_strategy='merge',
        on_schema_change='sync_all_columns'
    )
}}

with source_orders as (
    select * from {{ ref('stg_ecommerce__orders') }}
    {% if is_incremental() %}
        -- Lookback window of 3 days to catch late-arriving records or status updates
        where updated_at >= (select dateadd('day', -3, max(updated_at)) from {{ this }})
    {% endif %}
),

final as (
    select
        order_id,
        customer_id,
        order_status,
        total_amount,
        created_at,
        updated_at
    from source_orders
)

select * from final
```

### Incremental Strategies Comparison
- **`merge`** (Default on Snowflake, BigQuery, Databricks): Updates matching rows on `unique_key` and inserts new rows. Ideal for mutable data.
- **`delete+insert`**: Deletes records matching the batch before inserting new ones. Effective on Redshift or systems lacking native MERGE.
- **`append`**: Append-only; zero lookups on target table. Best for immutable clickstream or event logs.

---

## SCD Type 2 Snapshots

dbt snapshots automate Kimball Slowly Changing Dimension Type 2 tables natively.

### Defining a Snapshot (`snapshots/customers_snapshot.sql`):
```sql
{% snapshot customers_snapshot %}

{{
    config(
        target_schema='snapshots',
        unique_key='customer_id',
        strategy='timestamp',
        updated_at='updated_at',
        invalidate_hard_deletes=True
    )
}}

select
    customer_id,
    first_name,
    last_name,
    email,
    address,
    updated_at
from {{ source('crm', 'customers') }}

{% endsnapshot %}
```
*dbt automatically generates `dbt_scd_id`, `dbt_valid_from`, and `dbt_valid_to` columns.*

---

## Reusable Jinja Macros

Create DRY, reusable SQL snippets in `macros/`:

### Dollar Conversion Macro (`macros/cents_to_dollars.sql`):
```sql
{% macro cents_to_dollars(column_name, scale=2) %}
    round(cast({{ column_name }} as numeric) / 100.0, {{ scale }})
{% endmacro %}
```
*Usage in models:* `{{ cents_to_dollars('amount_in_cents') }} as amount_usd`

---

## Testing & Quality Assurance

Define schema tests in `.yml` files to catch data degradation early:

```yaml
version: 2

models:
  - name: fct_orders
    description: "Daily orders fact table"
    columns:
      - name: order_id
        tests:
          - unique
          - not_null
      - name: customer_id
        tests:
          - not_null
          - relationships:
              to: ref('dim_customers')
              field: customer_id
      - name: order_status
        tests:
          - accepted_values:
              values: ['placed', 'shipped', 'delivered', 'returned', 'cancelled']
      - name: total_amount
        tests:
          - dbt_expectations.expect_column_values_to_be_between:
              min_value: 0
```
