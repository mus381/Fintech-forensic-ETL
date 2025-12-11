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
