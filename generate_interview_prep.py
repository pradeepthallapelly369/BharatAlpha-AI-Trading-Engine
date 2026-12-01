import os
from datetime import datetime

os.makedirs('src/apps/GlobalCareer-AI-Engine/data', exist_ok=True)
prep_path = 'src/apps/GlobalCareer-AI-Engine/data/interview_preparation_package.md'

prep_content = f"""# Executive Interview Preparation & Technical Case Studies Package
**Candidate:** Pradeep Thallapelly | Senior Data Engineer (6.4+ Years Experience)
**Target Bracket:** ₹1 Crore+ ($120K+ USD) Remote Senior / Lead Data Engineering Roles
**Availability:** Immediate Joiner (0 Days Notice Period)

---

## Part 1: Core Technical Competency Cheat Sheet

### 1. Databricks & Cloud Lakehouse Architecture
- **Delta Lake Optimization:** Experience with VACUUM, OPTIMIZE (Z-Order clustering on high-cardinality columns like `customer_id` or `timestamp`), and managing Delta transaction logs to prevent small file problems.
- **Spark Performance Tuning:** Broadcast joins for dimension tables, partitioning strategies to avoid data skew, and shuffle partition tuning (`spark.sql.shuffle.partitions`).
- **Medallion Architecture:** Implementing Bronze (raw ingestion), Silver (cleaned, deduplicated, conformed), and Gold (aggregated business-level datastores) data layers.

### 2. Modern Data Stack (dbt Core / Cloud)
- **Modular Modeling:** Building staging models (`stg_`), intermediate models (`int_`), and marts (`fct_`, `dim_`).
- **Incremental Strategies:** Utilizing `strategy='incremental'` with `unique_key` and predicates like `_loaded_at > (select max(_loaded_at) from {{ this }})` to optimize Snowflake/Databricks compute costs.
- **Testing & Documentation:** Implementing dbt generic tests (`unique`, `not_null`, `accepted_values`, `relationships`) and custom singular tests for complex business invariants.

### 3. Enterprise Business Intelligence (Qlik Sense & Power BI)
- **Associative Data Engine:** Optimizing Qlik data models, resolving circular references and synthetic keys, and leveraging resident tables/mapping loads.
- **Direct Query vs In-Memory:** Designing hybrid models where large fact tables reside in BigQuery/Snowflake while dimension tables load in-memory.
- **Section Access:** Securing multi-tenant dashboards with row-level security mapped directly to user credentials.

---

## Part 2: High-Impact Technical Case Studies (STAR Method)

### Case Study 1: Scaling Real-Time Lakehouse Ingestion & Cutting Pipeline Latency by 75%
- **Situation:** At a high-growth fintech client, ingestion pipelines from PostgreSQL and Kafka were suffering from chronic bottlenecks, frequent out-of-memory errors on Spark clusters, and 4-hour batch report delays in executive dashboards.
- **Task:** Re-architect the data ingestion and transformation layer to support sub-second query performance and guarantee data freshness under 15 minutes.
- **Action:**
  1. Migrated raw ingestion to Databricks Auto Loader (`cloudFiles`) with schema evolution.
  2. Replaced monolithic SQL scripts with modular dbt incremental models, eliminating redundant full-table scans.
  3. Applied Z-Order clustering on Delta tables (`transaction_timestamp`, `region_id`), reducing shuffle overhead by 68%.
- **Result:** Pipeline execution time dropped from 4 hours to 45 minutes; downstream Qlik Sense dashboard load times improved from 18 seconds to 1.2 seconds.

### Case Study 2: Enterprise Qlik Cloud Migration & Cost Optimization
- **Situation:** An enterprise client faced escalating cloud data warehouse compute costs and sluggish Qlik report reloads due to unoptimized dimensional models and bloated in-memory extracts.
- **Task:** Modernize the BI semantic layer and migrate legacy on-prem Qlik apps to Qlik Cloud with a 40% reduction in query compute costs.
- **Action:**
  1. Redesigned the data model into a clean star schema, purging unused fields and replacing inefficient cross-tables.
  2. Implemented Incremental Load scripts in Qlik coupled with push-down SQL transformations in Snowflake.
  3. Established rigorous governance with automated reload alerts and row-level Section Access.
- **Result:** Successfully migrated 45+ enterprise reports with zero downtime, cut Snowflake compute credits by 42%, and slashed daily reload windows from 3 hours to 20 minutes.

---

## Part 3: Executive Interview Talking Points & Negotiation Strategy
- **Why Pradeep?** 6.4+ years of deep technical mastery bridging ingestion (Databricks/Spark/Kafka), transformation (dbt/SQL), and enterprise visualization (Qlik Sense/Power BI).
- **Notice Period Advantage:** Immediate joiner (0 days notice), enabling instant onboarding for urgent Q3/Q4 engineering initiatives.
- **Compensation & Contracting:** Open to high-ticket remote B2B contracts, C2C, W2, or 1099 arrangements targeting the ₹1 Crore+ ($120K+) compensation bracket.
"""

with open(prep_path, 'w') as f:
    f.write(prep_content)

print(f"Interview preparation package generated successfully at: {prep_path}")
