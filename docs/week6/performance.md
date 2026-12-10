# Week 6 Performance — Indexes and `EXPLAIN ANALYZE`

Tested on PostgreSQL 17 with **50 test users** and **200,000 trials** spread across 90 days (~10% `active`, ~10% `warned`, ~60% `canceled`, ~20% `charged`).

## Query measured

```sql
EXPLAIN ANALYZE
SELECT id FROM trials
WHERE service_id = 1 AND status = 'active'
ORDER BY end_date, id;
```

## Before indexes

```text
                                                           QUERY PLAN
-------------------------------------------------------------------------------------------------------------------------------
 Gather Merge  (cost=5288.00..5631.16 rows=2984 width=8) (actual time=103.663..107.020 rows=4980 loops=1)
   Workers Planned: 1
   Workers Launched: 1
   ->  Sort  (cost=4287.99..4295.45 rows=2984 width=8) (actual time=60.620..60.966 rows=2490 loops=2)
         Sort Key: end_date, id
         Sort Method: quicksort  Memory: 190kB
         Worker 0:  Sort Method: quicksort  Memory: 48kB
         ->  Parallel Seq Scan on trials  (cost=0.00..4115.77 rows=2984 width=8) (actual time=0.285..57.079 rows=2490 loops=2)
               Filter: ((service_id = 1) AND ((status)::text = 'active'::text))
               Rows Removed by Filter: 97514
 Planning Time: 0.583 ms
 Execution Time: 112.940 ms
(12 rows)
```

## Indexes added (via migration)

| Index | Columns / Condition | Purpose |
| --- | --- | --- |
| `ix_trials_user_id` | `(user_id)` | Foreign key join from `trials` to `users` on `/dashboard` |
| `ix_trials_active_end` | `(service_id, end_date, id) WHERE status = 'active'` | Partial composite index for `warn_next` and active-category queries |
| `ix_trials_created_at` | `(created_at)` | Date grouping/filtering for daily summary reports |

## After indexes

```text
                                                                QUERY PLAN
------------------------------------------------------------------------------------------------------------------------------------------
 Index Only Scan using ix_trials_active_end on trials  (cost=0.29..172.56 rows=5044 width=8) (actual time=0.070..3.810 rows=4980 loops=1)
   Index Cond: (service_id = 1)
   Heap Fetches: 1
 Planning Time: 1.143 ms
 Execution Time: 4.179 ms
(5 rows)
```

## Comparison

Before adding indexes, PostgreSQL ran a `Parallel Seq Scan` over all 200,000 rows (filtering out ~195,000 non-matching rows) and then had to `Sort` and `Gather Merge` the 4,980 matching rows, taking **112.940 ms**. After adding the partial composite index `ix_trials_active_end` on `(service_id, end_date, id) WHERE status = 'active'`, PostgreSQL switched to an **Index Only Scan** with no sort step at all—bringing execution time down to **4.179 ms** (about **27× faster**). Because the index only stores `active` rows, it stays small while keeping write overhead low.