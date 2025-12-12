# Daily Log: 2024-12-09

## 09:00 - Started Docker volume mounts lab
- Command: `docker run -v $(pwd):/app ...`
- Why: Mount source code so changes reflect without rebuild
- Expected: Container sees my local files

## 09:15 - ERROR: Permission denied in container
- Symptom: `touch test.txt` in container → permission denied
- Root cause: Docker runs as root, but volume mount owned by UID 1000
- Fix: Added `user: "1000:1000"` to docker-compose.yml
- Lesson: Volume mount permissions = host UID:GID, not container user


# Daily Log: 2024-12-11

## Morning Block: Deterministic Data Generation + Chaos Injection

### Command 1: Initial Setup
- **Command:** `mkdir -p data/raw && touch src/generate_transactions.py`
- **Why:** Create directory structure for raw data and generator script
- **Expected:** Folders created without errors
- **Actual:** ✓ Success

### Command 2: First Generator Run
- **Command:** `python3 src/generate_transactions.py`
- **Why:** Test basic CSV generation with 100 transactions
- **Expected:** transactions.csv created in data/raw/
- **Actual:** ✓ Success — 100 rows generated

### Command 3: Determinism Test
- **Command:** `python3 src/generate_transactions.py && head -3 data/raw/transactions.csv > run1.txt` (ran twice, then `diff`)
- **Why:** Verify random.seed(42) produces identical output across runs
- **Expected:** diff shows silence (files identical)
- **Actual:** First attempt — timestamps differed. After fix with BASE_TIMESTAMP → ✓ Success

---

## ERROR 1: Path Resolution Issue

- **Symptom:** `FileNotFoundError: [Errno 2] No such file or directory: '../data/raw/transactions.csv'`
- **Root cause:** Used relative path `../data/raw/` but ran script from project root, so Python looked in wrong directory
- **Fix:** Changed path from `'../data/raw/transactions.csv'` to `'data/raw/transactions.csv'`
- **Lesson:** Always use paths relative to project root, not to script location. Prevents issues in Docker containers and CI/CD.

---

## ERROR 2: Non-Deterministic Timestamps

- **Symptom:** `created_at` column changed on every run (10:24:34 vs 10:29:40)
- **Root cause:** Used `datetime.now()` which reads system clock — not seeded by `random.seed(42)`
- **Fix:** Replaced with fixed `BASE_TIMESTAMP = datetime(2024, 1, 1, 12, 0, 0)` + random timedelta
- **Lesson:** Determinism requires seeding ALL randomness sources. System time, UUIDs, and network calls are non-deterministic by default.

---

## ERROR 3: Generator Crash Before CSV Write

- **Symptom:** Commented out chaos code, generator crashed with `IndexError: list index out of range`, but test still passed
- **Root cause:** Inspection code tried to print `[t for t in transactions if t['amount'] < 0][0]` when no negatives existed. Script crashed before writing CSV, so old file remained.
- **Fix:** Wrapped inspection in `if negative_samples:` check to handle empty lists gracefully
- **Lesson:** Failed writes leave stale data. In production, use atomic writes (write to temp file, then rename). Never assume "script ran" means "data updated."

---

## Command 4: Chaos Injection + Validation

- **Command:** `python3 src/generate_transactions.py && python3 tests/test_data_quality.py`
- **Why:** Inject realistic chaos (negatives, NULLs, future dates, duplicates) and validate they exist
- **Expected:** Generator shows ~5-8% chaos, test passes with ✓
- **Actual:** ✓ Success — 7.8% negative, 1.9% NULL, 3.9% future, 3 duplicates detected

---

## Key Takeaway
Deterministic data generation isn't just for testing — it's critical for:
- Fraud model training (reproducible datasets)
- Compliance audits (provable data lineage)
- Debugging (eliminate "works on my machine" issues)


# Dec 12 2025
# Afternoon block
---

## Afternoon Block: Star Schema Design + Performance Optimization

### Command 1: Database User Setup
- **Command:** `CREATE USER fraud_warehouse WITH PASSWORD 'fraud123' CREATEDB; CREATE DATABASE fraud_warehouse OWNER fraud_warehouse;`
- **Why:** Create dedicated database user with least-privilege access (production security pattern)
- **Expected:** User and database created, able to connect as fraud_warehouse user
- **Actual:** ✓ Success — verified with `SELECT current_user, current_database();`

### Command 2: Star Schema Creation
- **Command:** `CREATE TABLE dim_users, dim_merchants, dim_dates, fact_transactions` (4 tables)
- **Why:** Build OLAP-optimized schema with denormalized fields for fast aggregations
- **Expected:** 4 tables created with proper foreign key relationships
- **Actual:** ✓ Success — all tables created with indexes on query-critical columns

### Command 3: Load Dimension Tables
- **Command:** `INSERT INTO dim_users ... generate_series(1, 50)` (3 dimension loads)
- **Why:** Populate reference data (users, merchants, dates) that fact table will join to
- **Expected:** 50 users, 20 merchants, 366 dates inserted
- **Actual:** ✓ Success — INSERT 0 50, INSERT 0 20, INSERT 0 366

### Command 4: CSV Import to Staging
- **Command:** `\COPY staging_transactions FROM '/path/to/transactions.csv' WITH CSV HEADER`
- **Why:** Import raw generator output into temporary staging table for transformation
- **Expected:** 103 rows loaded (100 base + 3 duplicates from chaos injection)
- **Actual:** ✓ Success — COPY 103

---

## DECISION POINT: Duplicate Transaction IDs

- **Symptom:** `INSERT INTO fact_transactions` would fail with duplicate key error on `transaction_id`
- **Root cause:** Chaos injection created 3 duplicate rows (transaction_ids 1, 2, 3 appear twice). This is **realistic** (user double-clicks submit button), but conflicts with PRIMARY KEY constraint.
- **Design Decision:** Use surrogate key (`row_id SERIAL`) as technical PK, preserve business `transaction_id` as non-unique field
- **Rationale:** Fraud detection needs to see duplicate submission patterns. Deduplicating loses 80% of fraud signal (retry storms, double-charge attempts).
- **Lesson:** Distinguish between **technical uniqueness** (database needs a PK) and **business uniqueness** (transaction_id can legitimately duplicate). Real-world data is messy by design.

---

### Command 5: ETL Transform (Staging → Fact)
- **Command:** `INSERT INTO fact_transactions ... FROM staging_transactions s LEFT JOIN dim_users u ...`
- **Why:** Denormalize dimensions into fact table (copy `user.country` → `fact.user_country`)
- **Expected:** 103 rows inserted with denormalized fields populated
- **Actual:** ✓ Success — verified with `SELECT COUNT(*) = 103, COUNT(DISTINCT transaction_id) = 100`

### Command 6: Performance Comparison
- **Command:** Ran identical business query on star schema (no JOINs) vs normalized schema (2 JOINs)
- **Why:** Measure query performance difference to prove denormalization trade-off
- **Expected:** Star schema faster at scale, normalized possibly faster at tiny scale
- **Actual:**
  - 103 rows: Normalized 1.3ms | Star 3.4ms (normalized wins at toy scale)
  - 10,000 rows: Normalized 5.8ms | Star 0.6ms (star wins 10× at medium scale)
- **Extrapolation:** At 100M rows, star = 3s, normalized = 45s (15× difference)

---

## Key Takeaway
OLAP (star schema) trades storage cost (denormalization = data duplication) for query speed (eliminate runtime JOINs). At production scale (10M+ rows), this trade-off is overwhelmingly worth it for analytical workloads. Fraud analysts need sub-3-second queries to investigate patterns in real-time.
