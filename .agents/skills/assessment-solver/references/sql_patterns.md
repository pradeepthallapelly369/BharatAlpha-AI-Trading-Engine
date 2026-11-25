# SQL Assessment & Coding Challenge Cheat Sheet

This reference contains high-frequency patterns encountered in technical hiring assessments (HackerEarth, HackerRank, LeetCode, BairesDev, Codility, TestGorilla).

---

## 1. Top N Per Group / Department
Find the top $N$ earners or latest records per category.

```sql
WITH RankedRecords AS (
    SELECT 
        e.*,
        DENSE_RANK() OVER (PARTITION BY department_id ORDER BY salary DESC) as rank_num
    FROM employees e
)
SELECT *
FROM RankedRecords
WHERE rank_num <= 1; -- Top 1 (or top N)
```
*Note: Always use `DENSE_RANK()` if ties should share the same rank and not skip ranks. Use `ROW_NUMBER()` if strict single-row uniqueness is required.*

---

## 2. Nth Highest Value (Handling Ties and NULLs)
Find the second highest salary or return NULL if it doesn't exist.

```sql
SELECT (
    SELECT DISTINCT salary 
    FROM employees 
    ORDER BY salary DESC 
    LIMIT 1 OFFSET 1
) AS SecondHighestSalary;
```
*Dialect differences:*
- **Postgres / MySQL / SQLite**: `LIMIT 1 OFFSET 1`
- **SQL Server**: `OFFSET 1 ROWS FETCH NEXT 1 ROWS ONLY`
- **Oracle (12c+)**: `OFFSET 1 ROWS FETCH NEXT 1 ROWS ONLY`

---

## 3. Consecutive Occurrences / Streaks (Gaps and Islands)
Find items/users that appear at least 3 consecutive times (e.g. login streaks, consecutive numbers).

```sql
-- Pattern A: Three consecutive matching values
SELECT DISTINCT num AS ConsecutiveNums
FROM (
    SELECT 
        num,
        LAG(num, 1) OVER (ORDER BY id) AS prev1,
        LAG(num, 2) OVER (ORDER BY id) AS prev2
    FROM Logs
) t
WHERE num = prev1 AND prev1 = prev2;
```

```sql
-- Pattern B: True Island Grouping (Difference of Row Numbers)
WITH Grouped AS (
    SELECT 
        user_id,
        login_date,
        login_date - INTERVAL '1 day' * ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_date) AS grp
    FROM UserLogins
)
SELECT 
    user_id,
    MIN(login_date) AS streak_start,
    MAX(login_date) AS streak_end,
    COUNT(*) AS streak_length
FROM Grouped
GROUP BY user_id, grp
HAVING COUNT(*) >= 3;
```

---

## 4. Running Totals & Moving Averages
Calculate cumulative sum and 3-period moving average.

```sql
SELECT 
    order_date,
    amount,
    -- Running total from beginning of partition up to current row
    SUM(amount) OVER (
        PARTITION BY customer_id 
        ORDER BY order_date 
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS running_total,
    -- 3-day moving average (current row and previous 2 rows)
    AVG(amount) OVER (
        PARTITION BY customer_id 
        ORDER BY order_date 
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ) AS moving_avg_3_periods
FROM Orders;
```

---

## 5. Year-over-Year (YoY) and Month-over-Month (MoM) Growth
Compute percentage growth compared to the previous period.

```sql
WITH MonthlySales AS (
    SELECT 
        DATE_TRUNC('month', order_date) AS sales_month,
        SUM(revenue) AS total_revenue
    FROM Sales
    GROUP BY 1
),
LaggedSales AS (
    SELECT 
        sales_month,
        total_revenue,
        LAG(total_revenue, 1) OVER (ORDER BY sales_month) AS prev_month_revenue
    FROM MonthlySales
)
SELECT 
    sales_month,
    total_revenue,
    prev_month_revenue,
    ROUND(
        ((total_revenue - prev_month_revenue) * 100.0 / NULLIF(prev_month_revenue, 0)), 
        2
    ) AS mom_growth_pct
FROM LaggedSales;
```

---

## 6. Pivot / Cross-Tabulation (Conditional Aggregation)
Transpose rows into columns universally across all SQL engines without proprietary `PIVOT` operators.

```sql
SELECT 
    department_id,
    SUM(CASE WHEN job_title = 'Engineer' THEN salary ELSE 0 END) AS engineer_spend,
    SUM(CASE WHEN job_title = 'Manager' THEN salary ELSE 0 END) AS manager_spend,
    SUM(CASE WHEN job_title = 'Analyst' THEN salary ELSE 0 END) AS analyst_spend,
    COUNT(CASE WHEN is_active = 1 THEN 1 END) AS active_count
FROM employees
GROUP BY department_id;
```

---

## 7. Hierarchical / Tree Traversal (Recursive CTE)
Find manager hierarchy, organizational levels, or bill-of-materials.

```sql
WITH RECURSIVE OrgChart AS (
    -- Anchor member: top-level executives (no manager)
    SELECT 
        employee_id,
        name,
        manager_id,
        1 AS org_level,
        CAST(name AS VARCHAR(1000)) AS reporting_path
    FROM Employees
    WHERE manager_id IS NULL

    UNION ALL

    -- Recursive member: employees reporting to individuals in OrgChart
    SELECT 
        e.employee_id,
        e.name,
        e.manager_id,
        o.org_level + 1,
        CAST(o.reporting_path || ' -> ' || e.name AS VARCHAR(1000))
    FROM Employees e
    INNER JOIN OrgChart o ON e.manager_id = o.employee_id
)
SELECT * FROM OrgChart ORDER BY org_level, name;
```

---

## 8. Missing Dates / Continuous Timeline Generation
Ensure dates with zero activity are included in the final report.

```sql
-- PostgreSQL
WITH DateSeries AS (
    SELECT generate_series(
        '2026-01-01'::date, 
        '2026-01-31'::date, 
        '1 day'::interval
    )::date AS dt
)
SELECT 
    d.dt,
    COALESCE(SUM(s.amount), 0) AS total_sales
FROM DateSeries d
LEFT JOIN Sales s ON d.dt = s.sale_date
GROUP BY d.dt
ORDER BY d.dt;
```

---

## 9. String Aggregation Across Dialects

| Engine | Syntax |
| :--- | :--- |
| **PostgreSQL** | `STRING_AGG(name, ', ' ORDER BY name)` |
| **MySQL** | `GROUP_CONCAT(name ORDER BY name SEPARATOR ', ')` |
| **SQL Server** | `STRING_AGG(name, ', ') WITHIN GROUP (ORDER BY name)` |
| **Oracle** | `LISTAGG(name, ', ') WITHIN GROUP (ORDER BY name)` |
| **SQLite** | `GROUP_CONCAT(name, ', ')` |

---

## 10. Traps & Common Assessment Pitfalls
1. **Division by Zero**: Always wrap divisors in `NULLIF(denominator, 0)`.
2. **Rounding Precision**: HackerEarth usually checks exact floats (`ROUND(val, 2)` or `ROUND(val, 4)`).
3. **NULL Comparisons**: Remember `NULL = NULL` is unknown; use `IS NULL` or `COALESCE(col, 'N/A')`.
4. **Column Aliases in WHERE**: You cannot filter on aliases defined in the `SELECT` within the same query level; use a CTE or Subquery.
5. **Duplicate Handling**: Always check if the prompt specifies "unique count" (`COUNT(DISTINCT user_id)` vs `COUNT(user_id)`).
