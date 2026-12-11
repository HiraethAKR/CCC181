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
| Before (ORM, lazy loads) | 7 | 4 |
| After (one JOIN) | 3 | 4 |

### Row-count check

`SELECT count(*) FROM trials WHERE status IN ('active', 'warned');` returned **4**, and the dashboard shows **4** rows. They match.

## Part 3: Window function — position in category

**Question:** Where is my trial in its category's line, for example "2 of 2"? (Lina, FR-03)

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

- Verified in two browser windows: canceling the soonest trial in a category automatically updated the next trial's **Trial Watch** page within 10 seconds without a reload, and trials in other categories were counted independently.

## Part 4: Reports and scalar subquery

### 4a. Daily summary (CTE + `FILTER`)

**Question:** For each day, how many trials were logged, and how many are now active, warned, canceled or charged? (Bea, FR-16)

```sql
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
LIMIT 7
```

### 4b. Active risk by category (`LEFT JOIN` + `GROUP BY`)

**Question:** For each category, how many active/warned trials and how many pesos at risk, including categories with none? (Bea, FR-16)

```sql
SELECT s.name,
       COUNT(t.id)                   AS active_trials,
       COALESCE(SUM(t.price), 0)     AS at_risk,
       ROUND(AVG(t.price), 2)        AS avg_price
FROM services s
LEFT JOIN trials t
       ON t.service_id = s.id
      AND t.status IN ('active', 'warned')
GROUP BY s.id, s.name
ORDER BY active_trials DESC, s.name
```

### 4c. Above-average cost flag (Scalar subquery)

**Question:** Which active or warned trials cost more than the average active or warned trial? (Bea, FR-09)

```sql
t.price > (
    SELECT AVG(price)
    FROM trials
    WHERE status IN ('active', 'warned')
) AS high_cost
```

### 4d. Bea's report: Saved vs. Charged by category and payment method

**Question:** How many pesos were saved (canceled) versus lost (charged), by category and payment method? (Bea, FR-09, FR-13, FR-16)

```sql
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
ORDER BY charged_amount DESC, saved_amount DESC, s.name, t.payment_method
```

### 4e. Expected vs. actual check (by hand)

Checked on 5 trials logged on `2026-12-11` (`#1 Canva Pro ₱800 active`, `#2 Figma Pro ₱600 warned`, `#3 Spotify Premium ₱149 active`, `#4 Reading App ₱299 canceled`, `#5 Netflix Mobile ₱149 charged`):

| Query | Expected (by hand) | Actual | Match? |
| --- | --- | --- | --- |
| Daily summary (`2026-12-11`) | logged 5, active 2, warned 1, canceled 1, charged 1, 20.0% | logged 5, active 2, warned 1, canceled 1, charged 1, 20.0% | Yes |
| Active risk by category | Design & Productivity: 2 (`₱1400.00`, avg `₱700.00`); Streaming & Entertainment: 1 (`₱149.00`, avg `₱149.00`); Mobile Games: 0 (`₱0.00`, `—`); Reading Apps: 0 (`₱0.00`, `—`) | Design & Productivity: 2 (`₱1400.00`, avg `₱700.00`); Streaming & Entertainment: 1 (`₱149.00`, avg `₱149.00`); Mobile Games: 0 (`₱0.00`, `—`); Reading Apps: 0 (`₱0.00`, `—`) | Yes |
| High cost badge (`/dashboard`) | Active/warned avg = `(800 + 600 + 149) / 3 = ₱516.33`; flags `#1 Canva Pro (₱800)` and `#2 Figma Pro (₱600)`; does not flag `#3 Spotify Premium (₱149)` | `#1 Canva Pro` and `#2 Figma Pro` show **High cost**; `#3 Spotify Premium` does not | Yes |
| Saved vs. Charged (Bea's report) | Streaming & Entertainment · Maya: 0 canceled (`₱0.00`), 1 charged (`₱149.00`); Reading Apps · GCash: 1 canceled (`₱299.00`), 0 charged (`₱0.00`) | Streaming & Entertainment · Maya: 0 canceled (`₱0.00`), 1 charged (`₱149.00`); Reading Apps · GCash: 1 canceled (`₱299.00`), 0 charged (`₱0.00`) | Yes |