# Week 6 Report — Expect The Unexpected

## Title details

- **App name:** Expect The Unexpected
- **Setting:** Personal and household free-trial and subscription tracking (students and home phone users with GCash, Maya, or card auto-debit)
- **Student name:** Senica, Brent Jehu
- **Student ID:** 2024-1714
- **Section:** CS3B
- **Date:** 2026-12-11
- **Pull Request:** https://github.com/HiraethAKR/CCC181/pull/7

## Plan

Full plan: [docs/week6/plan.md](plan.md) · Full API reference: [docs/api.md](../api.md)

Before writing code, I mapped every question Lina and Bea ask the app to a requirement ID (`FR-01`–`FR-13`, `FR-16`, `FR-17`, `NFR-04`) and a SQL technique (3-table `JOIN`, window function, CTE + `FILTER`, `LEFT JOIN`, scalar subquery, `FOR UPDATE SKIP LOCKED`, and indexes). I also planned 9 REST endpoints under `/api/v1`—covering trials, `warn-next`, and this setting's own category resource (`/api/v1/services`)—with one JSON error format and a strict status state machine (`active → warned/canceled/charged`, `warned → canceled/charged`; `canceled` and `charged` are final).

## Queries

Full query notes: [docs/week6/queries.md](queries.md)

### 1. Watchdog dashboard 3-table JOIN + scalar subquery (`FR-02`, `FR-04`, `FR-05`, `FR-09`)

```sql
SELECT t.id,
       t.app_name,
       u.email   AS email,
       s.name    AS service,
       t.price,
       t.end_date,
       t.status,
       t.created_at,
       t.price > (
           SELECT AVG(price)
           FROM trials
           WHERE status IN ('active', 'warned')
       ) AS high_cost
FROM trials t
JOIN users u    ON u.id = t.user_id
JOIN services s ON s.id = t.service_id
WHERE t.status IN ('active', 'warned')
  AND (CAST(:service_id AS integer) IS NULL OR t.service_id = :service_id)
ORDER BY t.end_date, t.id
```

- Eliminated the ORM N+1 lazy-loading problem on `/dashboard` (reduced `SELECT` statements per page load from **7** down to **3** for 4 rows) and flags trials priced above the active/warned average with a **High cost** badge.

![Watchdog Dashboard with JOIN rows and High cost badge](screenshots/dashboard.png)

### 2. Window function — position in category (`FR-03`)

```sql
WITH line AS (
    SELECT id,
           ROW_NUMBER() OVER (PARTITION BY service_id ORDER BY end_date, id) AS position,
           COUNT(*)     OVER (PARTITION BY service_id)                       AS in_line
    FROM trials
    WHERE status IN ('active', 'warned')
)
SELECT position, in_line FROM line WHERE id = :trial_id
```

- Computes each trial's exact rank within its category (with `id` breaking same-day ties) and updates live every 10 seconds on **Trial Watch** (`/trial/<id>`).

![Trial Watch showing window-function position](screenshots/trial-watch.png)

### 3. Daily summary (CTE + `FILTER`), Active risk by category (`LEFT JOIN`), and Bea's Saved vs. Charged report (`FR-09`, `FR-13`, `FR-16`)

```sql
-- Daily summary (CTE + FILTER, Philippine time)
WITH daily AS (
    SELECT (created_at AT TIME ZONE 'Asia/Manila')::date       AS day,
           COUNT(*)                                            AS logged,
           COUNT(*) FILTER (WHERE status = 'active')           AS active,
           COUNT(*) FILTER (WHERE status = 'warned')           AS warned,
           COUNT(*) FILTER (WHERE status = 'canceled')         AS canceled,
           COUNT(*) FILTER (WHERE status = 'charged')          AS charged
    FROM trials
    GROUP BY 1
)
SELECT day, logged, active, warned, canceled, charged,
       ROUND(100.0 * canceled / logged, 1) AS canceled_pct
FROM daily
ORDER BY day DESC
LIMIT 7;

-- Active risk by category (LEFT JOIN keeps categories with 0 active/warned trials)
SELECT s.name,
       COUNT(t.id)                   AS active_trials,
       COALESCE(SUM(t.price), 0)     AS at_risk,
       ROUND(AVG(t.price), 2)        AS avg_price
FROM services s
LEFT JOIN trials t
       ON t.service_id = s.id
      AND t.status IN ('active', 'warned')
GROUP BY s.id, s.name
ORDER BY active_trials DESC, s.name;

-- Bea's report: Saved vs. Charged by category and payment method
SELECT s.name AS category,
       t.payment_method,
       COUNT(*) FILTER (WHERE t.status = 'canceled')                  AS canceled_count,
       COALESCE(SUM(t.price) FILTER (WHERE t.status = 'canceled'), 0) AS saved_amount,
       COUNT(*) FILTER (WHERE t.status = 'charged')                   AS charged_count,
       COALESCE(SUM(t.price) FILTER (WHERE t.status = 'charged'), 0)  AS charged_amount
FROM trials t
JOIN services s ON s.id = t.service_id
WHERE t.status IN ('canceled', 'charged')
GROUP BY s.name, t.payment_method
ORDER BY charged_amount DESC, saved_amount DESC, s.name, t.payment_method;
```

![Watchdog Reports page](screenshots/reports.png)

## Correctness

Verified against a small, hand-counted dataset before running the 200,000-row performance test (details in [docs/week6/queries.md](queries.md)):

| Query | Expected (by hand) | Actual | Match? |
| --- | --- | --- | --- |
| Daily summary (`2026-12-11`) | logged 5, active 2, warned 1, canceled 1, charged 1, 20.0% | logged 5, active 2, warned 1, canceled 1, charged 1, 20.0% | Yes |
| Active risk by category | Design & Productivity: 2 (`₱1400.00`, avg `₱700.00`); Streaming & Entertainment: 1 (`₱149.00`, avg `₱149.00`); Mobile Games: 0 (`₱0.00`, `—`); Reading Apps: 0 (`₱0.00`, `—`) | Design & Productivity: 2 (`₱1400.00`, avg `₱700.00`); Streaming & Entertainment: 1 (`₱149.00`, avg `₱149.00`); Mobile Games: 0 (`₱0.00`, `—`); Reading Apps: 0 (`₱0.00`, `—`) | Yes |
| High cost badge (`/dashboard`) | Active/warned avg = `(800 + 600 + 149) / 3 = ₱516.33`; flags `#1 Canva Pro (₱800)` and `#2 Figma Pro (₱600)`; does not flag `#3 Spotify Premium (₱149)` | `#1 Canva Pro` and `#2 Figma Pro` show **High cost**; `#3 Spotify Premium` does not | Yes |
| Saved vs. Charged (Bea's report) | Streaming & Entertainment · Maya: 0 canceled (`₱0.00`), 1 charged (`₱149.00`); Reading Apps · GCash: 1 canceled (`₱299.00`), 0 charged (`₱0.00`) | Streaming & Entertainment · Maya: 0 canceled (`₱0.00`), 1 charged (`₱149.00`); Reading Apps · GCash: 1 canceled (`₱299.00`), 0 charged (`₱0.00`) | Yes |

## Concurrency

Full test log: [docs/week6/concurrency.md](concurrency.md)

- **Two-terminal `psql` test on `service_id = 1`:**
  - With **`FOR UPDATE`**: Terminal 1 locked Trial `#9` (`Canva Pro`); Terminal 2 blocked until Terminal 1 ran `COMMIT`, then returned the same row (`#9`).
  - With **`FOR UPDATE SKIP LOCKED`**: Terminal 1 locked Trial `#9`; Terminal 2 did not wait—it skipped `#9` and immediately returned the next active trial (`#8`).
- **Races in Expect The Unexpected:**
  1. Two household watchdogs clicking **Warn next** in the same category at once → prevented by `warn_next(service_id)` using `.with_for_update(skip_locked=True)` inside a short transaction (shared by both `/dashboard/warn-next` and `POST /api/v1/services/<id>/warn-next`).
  2. Double-submitting `/add` or concurrent inserts of the same trial/email → prevented by PostgreSQL `UNIQUE` constraints (`users_email_key` and `uq_trials_user_app_end`), caught with `db.session.rollback()` and `409 Conflict`.

## Performance

Full plans: [docs/week6/performance.md](performance.md)

Tested on **50 users** and **200,000 trials** across 90 days for `SELECT id FROM trials WHERE service_id = 1 AND status = 'active' ORDER BY end_date, id;`:

| Run | Plan | Execution Time |
| --- | --- | --- |
| **Before indexes** | `Parallel Seq Scan on trials` (filtered ~195,028 rows) → `Sort` → `Gather Merge` | **112.940 ms** |
| **After migration (`add trial indexes`)** | `Index Only Scan using ix_trials_active_end on trials` (`Heap Fetches: 1`, no sort) | **4.179 ms** |

Adding the three indexes via migration (`ix_trials_user_id`, partial composite `ix_trials_active_end` on `(service_id, end_date, id) WHERE status = 'active'`, and `ix_trials_created_at`) made the active-line query roughly **27× faster**. Afterward, I rebuilt the database from scratch (`docker compose down -v`, `up -d`, `db upgrade`, `seed`) and confirmed all three migrations applied cleanly.

## API

Full documentation: [docs/api.md](../api.md)

| Method and path | Purpose | Success | Errors | Requirement |
| --- | --- | --- | --- | --- |
| `GET /api/v1/services` | List active categories | 200 | 405 | FR-12 |
| `POST /api/v1/services` | Create a category | 201 | 400, 409, 422 | FR-12 |
| `PATCH /api/v1/services/{id}` | Rename or switch category on/off | 200 | 400, 404, 409, 422 | FR-12 |
| `POST /api/v1/services/{id}/warn-next` | Warn soonest active trial in category | 200 | 404, 409 | FR-06 |
| `GET /api/v1/trials` | List trials, filtered & paged | 200 | 400 | FR-04, FR-05 |
| `POST /api/v1/trials` | Log a trial | 201 | 400, 409, 422 | FR-01, FR-13 |
| `GET /api/v1/trials/{id}` | Get one trial with email & position | 200 | 404 | FR-02, FR-03 |
| `PATCH /api/v1/trials/{id}` | Update status (state machine) | 200 | 400, 404, 409, 422 | FR-06, FR-07, FR-08 |
| `DELETE /api/v1/trials/{id}` | Delete mistaken active/warned trial | 204 | 404, 409 | FR-11 |

| Success response (`201 Created`) | Error response (`422` / `409` JSON) |
| --- | --- |
| ![API success response](screenshots/api-success.png) | ![API error response](screenshots/api-error.png) |

## Tests

Exported Postman collection: [docs/week6/trialwatch.postman_collection.json](trialwatch.postman_collection.json)

The collection runs 23 sequential requests testing both success and failure responses (`200`, `201`, `204`, `400`, `404`, `405`, `409`, `422`) across all 9 endpoints, using a temporary timestamped category and a dynamically computed future date so the suite passes reliably on repeated runs.

![Postman Collection Runner results](screenshots/postman-runner.png)

## Reflection

- **Hardest part this week:** Keeping all the moving pieces consistent across SQL, migrations, Flask HTML routes, and the REST API—especially matching every constraint and business rule (like protecting canceled/charged trials from hard delete and enforcing the status transition rules) consistently between web forms and JSON endpoints.
- **One thing I would improve before the Flutter app uses this API:** Right now `GET /api/v1/trials` calls `queue_position()` once per trial in the page (a small N+1 inside the serializer) and doesn't return `days_left` or dashboard totals (`total_at_risk`, `total_saved`). Before Flutter consumes it, I would compute `position`/`in_line` in a single window-function query for list responses and add a summary endpoint (e.g., `GET /api/v1/summary`) so the mobile dashboard can load totals in one request.

## Declaration

- Used an AI coding assistant (Gemini) for guidance on SQL query patterns (CTEs, window functions, partial indexes), Flask Blueprint/error-handler structure, Postman test scripting, and documentation formatting. All database tests, `psql` concurrency and `EXPLAIN ANALYZE` runs, Postman executions, screenshots, and final verification were run and checked by me.