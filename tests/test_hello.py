"""
Test suite for hello.py
"""

import sys
sys.path.insert(0, '/app/src')

import duckdb

def test_duckdb_connection():
    """Verify DuckDB can connect and execute queries."""
    conn = duckdb.connect(':memory:')
    result = conn.execute("SELECT 42 AS answer").fetchone()
    assert result[0] == 42, "DuckDB query failed"
    conn.close()

def test_timestamp_query():
    """Verify timestamp function works."""
    conn = duckdb.connect(':memory:')
    result = conn.execute("SELECT current_timestamp").fetchone()
    assert result is not None, "Timestamp query returned None"
    conn.close()
