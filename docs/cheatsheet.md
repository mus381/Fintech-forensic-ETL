




# SQL Execution Plan Cheat Sheet
**Author:** [G.N Musa]
**Date:** [DEC 8 2025]

## Core Concept
Sequential Scan reads every row in a table. Index Scan uses a B-tree to jump directly to matching rows.

**When Seq Scan wins:** Fetching >5% of table rows (or no index exists).
**When Index Scan wins:** Fetching <5% of table rows with an index on the filter column.

---

## Example Slowdowns (From My Lab)

### Scenario 1: User ID Lookup
- **Query:** `SELECT * FROM transactions WHERE user_id = 5000;`
- **Without Index:** Seq Scan, 45.23 ms, 1,500 buffers read
- **With Index:** Index Scan, 0.82 ms, 12 buffers read
- **Slowdown Factor:** **55x**
- **Business Impact:** User dashboard loads in <1 sec vs 45 sec timeout under load.

---

### Scenario 2: [Query 2: Range scan on amount]
- **Query:** `[Paste your query]`
- **Without Index:** [Time], [Buffers]
- **With Index:** [Time], [Buffers]
- **Slowdown Factor:** [X]x
- **Business Impact:** [How this affects fraud detection latency / approval rate / ops cost]

---

### Scenario 3: [Query 3: Date range (common in FinTech)]
- **Query:** `[Paste your query]`
- **Without Index:** [Time], [Buffers]
- **With Index:** [Time], [Buffers]
- **Slowdown Factor:** [X]x
- **Business Impact:** [Effect on transaction processing throughput / settlement time / SLA breach]

---

## Key EXPLAIN Metrics to Watch
1. **actual time** — Real execution time in ms
2. **rows** (estimated vs actual) — Large mismatch = bad statistics
3. **Buffers: shared hit vs read** — Cache hits = fast, disk reads = slow
4. **Node type** — Seq Scan, Index Scan, Bitmap Heap Scan, Hash Join, etc.

## When to Create an Index (Decision Rule)
✅ Column appears in WHERE, JOIN, or ORDER BY frequently
✅ Query returns <5% of table rows
✅ Read:write ratio > 10:1
❌ High cardinality columns with uniform distribution (indexing won't help much)
❌ Tables with heavy INSERT/UPDATE load (index maintenance cost)

---

## Cost Formula (Simplified)
- **Seq Scan:** `pages × seq_page_cost + rows × cpu_tuple_cost`
- **Index Scan:** `index_pages × random_page_cost + rows × cpu_index_tuple_cost + fetch_cost`

Default PostgreSQL costs: `seq_page_cost=1.0`, `random_page_cost=4.0` (HDD assumption; set to 1.1 for SSD).

---

## Data Flow in FinTech Context
- **Data Flow:** Query hits transactional OLTP table → affects user-facing API latency
- **Decision Point:** Approval/decline logic waits on fraud check queries → index misses = SLA breach
- **Economic Output:** 100x slowdown = $X/hour in cloud compute waste or abandoned transactions

**Signal → Leverage → Monetization Path:**
Faster query = lower API P99 latency → higher approval rate → +$Y ARR from incremental approvals
