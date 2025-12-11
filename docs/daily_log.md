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
