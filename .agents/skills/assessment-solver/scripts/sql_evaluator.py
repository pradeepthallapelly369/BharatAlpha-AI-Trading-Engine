#!/usr/bin/env python3
"""
SQL Assessment Local Evaluator
Validates SQL queries against in-memory SQLite schema and sample data.
"""

import sqlite3
import sys
import argparse
import json


def evaluate_sql(schema_sql: str, data_sql: str, query_sql: str):
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()
    try:
        if schema_sql.strip():
            cursor.executescript(schema_sql)
        if data_sql.strip():
            cursor.executescript(data_sql)
        cursor.execute(query_sql)
        columns = [desc[0] for desc in cursor.description] if cursor.description else []
        rows = cursor.fetchall()
        return {
            "status": "SUCCESS",
            "columns": columns,
            "row_count": len(rows),
            "rows": rows,
        }
    except Exception as e:
        return {
            "status": "ERROR",
            "error": str(e),
        }
    finally:
        conn.close()


def main():
    parser = argparse.ArgumentParser(description="Evaluate SQL query locally.")
    parser.add_argument("--schema", default="", help="DDL schema script")
    parser.add_argument("--data", default="", help="DML data insertion script")
    parser.add_argument("--query", required=True, help="SQL query to evaluate")
    args = parser.parse_args()

    res = evaluate_sql(args.schema, args.data, args.query)
    print(json.dumps(res, indent=2, default=str))


if __name__ == "__main__":
    main()
