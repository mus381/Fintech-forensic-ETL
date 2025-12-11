#!/usr/bin/env python3
"""
Hello World ETL stub for fintech-forensic-etl pipeline.
"""

import duckdb

def main():
    # Connect to in-memory DuckDB
    conn = duckdb.connect(':memory:')

    # Simple test query
    result = conn.execute("""
        SELECT
            'Hello from FinTech ETL!' AS message,
            current_timestamp AS timestamp
    """).fetchone()

    print(f"Message: {result[0]}")
    print(f"Timestamp: {result[1]}")

    conn.close()
    return 0

if __name__ == "__main__":
    exit(main())
