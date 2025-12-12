# Common Errors & Fixes

## PostgreSQL: Peer authentication failed
**Symptom:** `psql -U postgres` → "Peer authentication failed"
**Root cause:** OS user ≠ DB user under peer auth
**Quick fix:** `sudo -u postgres psql`
**Permanent fix:** Configure password auth in pg_hba.conf
**Related errors:** "role does not exist", "Ident authentication failed"
**When this matters:** Local dev, CI/CD pipelines, Docker containers

## Python: ModuleNotFoundError
**Symptom:** `import xyz` → "No module named 'xyz'"
**Root cause:** Package not in Dockerfile or requirements.txt
**Quick fix:** `pip install xyz` (temporary)
**Permanent fix:** Add to Dockerfile RUN line, rebuild image
**Related errors:** "ImportError", "AttributeError on import"
**When this matters:** Deploying to new environments, Docker builds
```

**Why this matters:**
Six months from now, you'll hit the same error on a different project. Instead of re-learning, you'll have a searchable knowledge base. This compounds—after 2 years, you'll have 100+ solved problems at your fingertips.

---

#### 4. **Time-box unknowns, then ask for help**
**Today:** You spent ~15 minutes debugging peer auth before asking.

**Better approach:**
- Set a timer: "I'll try to solve this for 10 minutes"
- If stuck after 10 min, ask for help *with your attempted solutions*
- Don't ask "Why doesn't this work?" Ask "I tried X, Y, Z—why did they all fail?"

**Why this matters:**
Struggling builds resilience, but infinite struggle builds frustration. The 10-minute rule balances learning and momentum.

**Example of a good help request:**
```
I'm trying to connect to PostgreSQL as 'postgres' user.

What I tried:
1. psql -U postgres → "Peer authentication failed"
2. psql postgres → Same error
3. Checked pg_hba.conf → Shows "peer" for all local connections

What I think is happening:
Peer auth requires my OS user to match DB user, but I'm 'g-n-musa' not 'postgres'.

What I'm not sure about:
Should I create a 'g-n-musa' PostgreSQL user, or change auth method to md5?
```

This shows effort, reasoning, and a specific question—making it easy for others to help you.

---

## V. What Seniors Miss (The Hidden Lessons)

### 1. **The Three-Layer Mental Model**
Most developers think of databases as a single entity. You now know there are three layers:
```
┌─────────────────────────────────────┐
│   Layer 3: Application Config       │  ← .env, connection strings
│   (How app tells DB who to be)      │
├─────────────────────────────────────┤
│   Layer 2: Authorization            │  ← GRANT/REVOKE, permissions
│   (What authenticated user can do)  │
├─────────────────────────────────────┤
│   Layer 1: Authentication           │  ← pg_hba.conf, passwords, certs
│   (Proving you are who you claim)   │
└─────────────────────────────────────┘



# DAY 2

# Common Errors Reference

---

## ERROR: FileNotFoundError with relative paths
**Symptom:**
```
FileNotFoundError: [Errno 2] No such file or directory: '../data/raw/transactions.csv'
```

**Cause:** Relative path `../` assumes parent directory from execution point, not script location

**Fix:**
```python
# BAD
with open('../data/raw/file.csv', 'w') as f:

# GOOD
with open('data/raw/file.csv', 'w') as f:  # Relative to project root
```

**Live by:** Always run scripts from project root. Document this in README.

---

## ERROR: IndexError on empty list access
**Symptom:**
```
IndexError: list index out of range
```

**Cause:** Accessing `some_list[0]` when list is empty

**Fix:**
```python
# BAD
print([t for t in transactions if condition][0])

# GOOD
samples = [t for t in transactions if condition]
if samples:
    print(samples[0])
else:
    print("No samples found")
```

**Live by:** Never assume filtered lists are non-empty. Always check length first.

---

## ERROR: Non-deterministic test data
**Symptom:** Tests pass Monday, fail Tuesday with identical code

**Cause:** Using `datetime.now()`, `uuid.uuid4()`, or unseeded randomness in test data

**Fix:**
```python
# BAD
created_at = datetime.now() - timedelta(days=random.randint(0, 30))

# GOOD
BASE_TIME = datetime(2024, 1, 1, 12, 0, 0)
random.seed(42)
created_at = BASE_TIME + timedelta(days=random.randint(0, 30))
```

**Live by:** Seed ALL randomness in test/training data. Production can be random; testing must be deterministic.

---

## ERROR: Stale data after failed writes
**Symptom:** Script crashes, but old CSV file remains. Downstream consumers read stale data.

**Cause:** Writing directly to final filename. Crash mid-write leaves partial or old file.

**Fix:**
```python
# GOOD (atomic write pattern)
temp_file = 'data/raw/transactions_temp.csv'
final_file = 'data/raw/transactions.csv'

with open(temp_file, 'w') as f:
    writer.writerows(data)

os.rename(temp_file, final_file)  # Atomic operation
```


**Live by:** Use atomic writes for critical data files. Either complete success or complete failure.



## DEC 12 2025
# Afternoon block


---

## ERROR: Duplicate Key on Business ID

**Symptom:**
```
ERROR: duplicate key value violates unique constraint "fact_transactions_pkey"
DETAIL: Key (transaction_id)=(1) already exists.
```

**Cause:** Used business identifier (`transaction_id`) as PRIMARY KEY, but business logic allows duplicates (user retries, double-click).

**Fix:**
```sql
-- BAD: Business ID as PK
CREATE TABLE fact_transactions (
    transaction_id INTEGER PRIMARY KEY,  -- Fails on duplicates
    ...
);

-- GOOD: Surrogate key as PK
CREATE TABLE fact_transactions (
    row_id SERIAL PRIMARY KEY,           -- Always unique
    transaction_id INTEGER NOT NULL,     -- Can duplicate
    ...
);
CREATE INDEX idx_transaction_id ON fact_transactions(transaction_id);
```

**Live by:** Use surrogate keys (auto-increment integers) for fact tables. Business IDs are for querying, not for enforcing uniqueness.

---

## ERROR: Slow Analytical Queries on Normalized Schema

**Symptom:** Fraud analyst query takes 45+ seconds on 10M rows

**Cause:** OLTP schema optimized for writes (normalized). Analytical queries require multiple JOINs across large tables.

**Fix:**
```sql
-- BAD: Normalized (requires JOIN at query time)
SELECT u.country, COUNT(*)
FROM transactions t
JOIN users u ON t.user_id = u.id
WHERE ...

-- GOOD: Denormalized (no JOIN needed)
SELECT user_country, COUNT(*)
FROM fact_transactions
WHERE ...
```

**Live by:** OLTP ≠ OLAP. Don't force analytical workloads onto transactional schemas. Build separate star schemas for reporting/dashboards. Accept data duplication as the cost of query speed.
