## Retrieval anchor: "Seq Scan reads all rows; Index Scan jumps to matches. Cost model decides based on % of table fetched."
Query 1: Simple filter on user_id

without index

EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM transactions WHERE user_id = 5000;
                                                 QUERY PLAN
------------------------------------------------------------------------------------------------------------
 Seq Scan on transactions  (cost=0.00..2185.00 rows=10 width=38) (actual time=1.874..9.000 rows=14 loops=1)
   Filter: (user_id = 5000)
   Rows Removed by Filter: 99986
   Buffers: shared hit=935
 Planning:
   Buffers: shared hit=24 dirtied=1
 Planning Time: 0.182 ms
 Execution Time: 9.037 ms
(8 rows)


with index

CREATE INDEX idx_user_id ON transactions(user_id);

EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM transactions WHERE user_id = 5000;
CREATE INDEX
                                                      QUERY PLAN
----------------------------------------------------------------------------------------------------------------------
 Bitmap Heap Scan on transactions  (cost=4.37..41.39 rows=10 width=38) (actual time=0.182..0.201 rows=14 loops=1)
   Recheck Cond: (user_id = 5000)
   Heap Blocks: exact=14
   Buffers: shared hit=14 read=2
   ->  Bitmap Index Scan on idx_user_id  (cost=0.00..4.37 rows=10 width=0) (actual time=0.172..0.172 rows=14 loops=1)
         Index Cond: (user_id = 5000)
         Buffers: shared read=2
 Planning:
   Buffers: shared hit=15 read=1
 Planning Time: 0.280 ms
 Execution Time: 0.222 ms
(11 rows)

Query 2: Range scan on amount

without index

EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM transactions WHERE amount > 950.00;
                                                   QUERY PLAN
-----------------------------------------------------------------------------------------------------------------
 Seq Scan on transactions  (cost=0.00..2185.00 rows=4947 width=38) (actual time=0.012..23.827 rows=4909 loops=1)
   Filter: (amount > 950.00)
   Rows Removed by Filter: 95091
   Buffers: shared hit=935
 Planning:
   Buffers: shared hit=12 dirtied=2
 Planning Time: 0.148 ms
 Execution Time: 24.173 ms
(8 rows)


with index

CREATE INDEX idx_amount ON transactions(amount);

EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM transactions WHERE amount > 950.00;
CREATE INDEX
                                                        QUERY PLAN
--------------------------------------------------------------------------------------------------------------------------
 Bitmap Heap Scan on transactions  (cost=94.76..1091.59 rows=4947 width=38) (actual time=0.793..2.344 rows=4909 loops=1)
   Recheck Cond: (amount > 950.00)
   Heap Blocks: exact=930
   Buffers: shared hit=930 read=17
   ->  Bitmap Index Scan on idx_amount  (cost=0.00..93.52 rows=4947 width=0) (actual time=0.657..0.657 rows=4909 loops=1)
         Index Cond: (amount > 950.00)
         Buffers: shared read=17
 Planning:
   Buffers: shared hit=18 read=1
 Planning Time: 0.217 ms
 Execution Time: 2.560 ms
(11 rows)

Query 3: Date range (common in FinTech)

without index

Seq Scan on transactions  (cost=0.00..2435.00 rows=1 width=38) (actual time=10.410..10.411 rows=0 loops=1)
   Filter: ((transaction_date >= '2024-06-01 00:00:00'::timestamp without time zone) AND (transaction_date <= '2024-06-30 00:00:00'::timestamp without time zone))
   Rows Removed by Filter: 100000
   Buffers: shared hit=935
 Planning:
   Buffers: shared hit=15
 Planning Time: 0.145 ms
 Execution Time: 10.426 ms
(8 rows)

with index

 Index Scan using idx_transaction_date on transactions  (cost=0.29..8.31 rows=1 width=38) (actual time=0.004..0.004 rows=0 loops=1)
   Index Cond: ((transaction_date >= '2024-06-01 00:00:00'::timestamp without time zone) AND (transaction_date <= '2024-06-30 00:00:00'::timestamp without time zone))
   Buffers: shared hit=2
 Planning:
   Buffers: shared hit=22 read=3
 Planning Time: 0.253 ms
 Execution Time: 0.019 ms
(7 rows)

### Others
Query 4: JOIN without index
sql-- Create a small merchants table
CREATE TABLE merchants (
    merchant_id INT PRIMARY KEY,
    merchant_name VARCHAR(100)
);

INSERT INTO merchants
SELECT id, 'Merchant_' || id
FROM generate_series(1, 5000) AS id;

-- WITHOUT INDEX on transactions.merchant_id
EXPLAIN (ANALYZE, BUFFERS)
SELECT t.id, t.amount, m.merchant_name
FROM transactions t
JOIN merchants m ON t.merchant_id = m.merchant_id
WHERE t.amount > 500;
What to observe: Hash Join or Nested Loop. Record total time.
sql-- WITH INDEX
CREATE INDEX idx_merchant_id ON transactions(merchant_id);

EXPLAIN (ANALYZE, BUFFERS)
SELECT t.id, t.amount, m.merchant_name
FROM transactions t
JOIN merchants m ON t.merchant_id = m.merchant_id
WHERE t.amount > 500;
Record: Join method change? Execution time improvement.
sqlDROP INDEX idx_merchant_id;

Query 5: Aggregation with GROUP BY
sql-- WITHOUT INDEX
EXPLAIN (ANALYZE, BUFFERS)
SELECT status, COUNT(*), AVG(amount)
FROM transactions
GROUP BY status;
Record: Sequential scan + HashAggregate time.
sql-- WITH INDEX (less impactful here but document it)
CREATE INDEX idx_status ON transactions(status);

EXPLAIN (ANALYZE, BUFFERS)
SELECT status, COUNT(*), AVG(amount)
FROM transactions
GROUP BY status;
Observe: Index scan may not help aggregations much—document why (still needs to scan all rows for COUNT/AVG).
sqlDROP INDEX idx_status;
