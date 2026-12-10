# Week 6 Queries

## Part 2: Watchdog dashboard JOIN

**Question:** Which active and warned trials are there, with the account email and category on each row, soonest end date first? (Bea, FR-02, FR-04, FR-05)

```sql
SELECT t.id, t.app_name, u.email AS email, s.name AS service,
       t.price, t.end_date, t.status, t.created_at
FROM trials t
JOIN users u    ON u.id = t.user_id
JOIN services s ON s.id = t.service_id
WHERE t.status IN ('active', 'warned')
  AND (CAST(:service_id AS integer) IS NULL OR t.service_id = :service_id)
ORDER BY t.end_date, t.id
```

### N+1 before and after

| | SELECT statements for one `/dashboard` load | Rows on dashboard |
| --- | --- | --- |
| Before (ORM, lazy loads) | <your number> | <N> |
| After (one JOIN) | <your number> | <N> |

### Row-count check

`SELECT count(*) FROM trials WHERE status IN ('active', 'warned');` returned **<n>**, and the dashboard shows **<n>** rows. They match.