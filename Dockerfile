# Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install DuckDB and pytest
RUN pip install --no-cache-dir duckdb==0.9.2 pytest==7.4.3 pytz

# Copy application code
COPY src/ /app/src/
COPY tests/ /app/tests/

# Default command
CMD ["python", "-c", "import duckdb; print('DuckDB version:', duckdb.__version__)"]
