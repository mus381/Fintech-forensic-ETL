# BEFORE running:
# Prediction: This will fail because labuser doesn't exist yet
psql -U labuser -d execution_plan_lab

# AFTER running:
# Actual: ✅ Correct! "role 'labuser' does not exist"
# Lesson: PostgreSQL checks users before databases


# day 2
# Predictions Log: 2024-12-11

---

## Prediction 1: Path Fix
**BEFORE running:**
- Prediction: Changing `'../data/raw/'` to `'data/raw/'` will resolve FileNotFoundError

**Command:** `python3 src/generate_transactions.py`

**AFTER running:**
- Actual: ✓ Correct — CSV created successfully
- Lesson: Relative paths must be from execution directory, not script location

---

## Prediction 2: Determinism After random.seed() Removal
**BEFORE running:**
- Prediction: Commenting out `random.seed(42)` will make diff output noisy (files will differ)

**Command:** `python3 src/generate_transactions.py` (twice) + `diff run3.txt run4.txt`

**AFTER running:**
- Actual: ✓ Correct — Every field differed (user_id, amount, currency, status, date)
- Lesson: Without seed, Python's random generator uses system entropy. Every run produces different sequence.

---

## Prediction 3: Test Failure After Removing Chaos
**BEFORE running:**
- Prediction: Test will fail on first assertion (negative amount rate check)

**Command:** `python3 tests/test_data_quality.py`

**AFTER running:**
- Actual: ✓ Correct — `AssertionError: Negative amount rate 0.0% outside 3-10% range`
- Error: Expected, intentional failure to prove test guards against missing chaos
- Lesson: Tests should fail loudly when data quality degrades. Silent failures are the enemy.

---

## Prediction Accuracy: 3/3 (100%)
**Meta-lesson:** Accurate predictions signal deep understanding. When predictions fail, that's where learning accelerates.


## DEC 12 2025
# Afternoon block

---

## Afternoon Predictions: Star Schema Performance

---

## Prediction 1: Denormalization Speed Impact
**BEFORE running:**
- Prediction: Star schema will be faster than normalized schema because it avoids JOINs

**Command:** Performance comparison at 103 rows and 10,000 rows

**AFTER running:**
- Actual: Partially correct — at 103 rows, normalized was FASTER (1.3ms vs 3.4ms). At 10k rows, star was 10× faster (0.6ms vs 5.8ms).
- Lesson: At tiny scale, JOIN overhead is negligible. Optimization only matters at scale. "Premature optimization is the root of all evil" — measure first, optimize later.

---

## Prediction 2: Duplicate Key Constraint
**BEFORE running:**
- Prediction: `INSERT INTO fact_transactions` will fail because transaction_id has duplicates from chaos injection

**Command:** `INSERT INTO fact_transactions (transaction_id, ...) SELECT ... FROM staging_transactions`

**AFTER running:**
- Actual: ✓ Correct — initial attempt would have failed with duplicate key error
- Fix: Changed PRIMARY KEY from `transaction_id` to `row_id SERIAL`, kept `transaction_id` as non-unique business field
- Lesson: Surrogate keys separate technical constraints (DB needs unique PK) from business reality (legitimate duplicates exist). Don't force business data into technical patterns.

---

## Prediction Accuracy: 1.5/2 (75%)
**Meta-lesson:** The "wrong" prediction (normalized faster at 103 rows) was the most valuable — it taught me that optimization has a **threshold**. Below the threshold, simpler wins. Above it, optimized wins.
