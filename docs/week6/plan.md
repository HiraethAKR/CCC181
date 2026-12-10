# Week 6 Plan: Expect The Unexpected

Week 6 adds three things to the Week 4 app: multi-table SQL queries, a safe "warn next" action under concurrency, and a JSON REST API. The two personas are the same as in Weeks 3 and 4: **Lina** (casual mobile user who logs trials) and **Bea** (multi-account student).

## 1. Questions the app must answer

| # | Question | Who asks | SQL feature | Where it shows up | Replaces |
| --- | --- | --- | --- | --- | --- |
| Q1 | Which active and warned trials are there, with the account email and category name on each row, soonest end date first? | Bea | 3-table `JOIN` (`trials`, `users`, `services`) | `/dashboard` | One query for trials plus two lazy loads per row (`t.user`, `t.service`), the N+1 problem |
| Q2 | Where is this trial in its category's queue, for example "2 of 5"? | Lina | Window functions: `ROW_NUMBER()` and `COUNT(*)` with `OVER (PARTITION BY service_id ...)` | `/trial/<id>` and `/trial/<id>/status.json` | `trials_sooner()` in `app.py` |
| Q3 | For each day, how many trials were logged, and how many are now active, warned, canceled, or charged? What share was canceled? | Bea | CTE with `COUNT(*) FILTER (WHERE ...)` grouped by Manila date | `/dashboard/reports` | Nothing (new) |
| Q4 | For each category, how many trials are there and what is the total at risk, including categories with zero trials? | Bea | `LEFT JOIN` with the status filter in the `ON` clause | `/dashboard/reports` | Nothing (new) |
| Q5 | Which trials cost more than the average active or warned trial? | Bea | Scalar subquery in the `SELECT` list | High cost badge on `/dashboard` | Nothing (new) |
| Q6 | How many pesos were saved (canceled) versus lost (charged), by category and payment method? | Bea | `GROUP BY` with `FILTER` and `COALESCE(SUM(price), 0)` | `/dashboard/reports` | Nothing (new). This is the report Bea asked for in the Week 4 reflection |
| Q7 | When two watchdogs press "Warn next urgent" at the same moment, can each one flag a different trial? | Bea and her household | Transaction with `SELECT ... FOR UPDATE SKIP LOCKED` | `POST /dashboard/warn-next` and the API | The current "warn next" button, which warns whatever `next_active` was when the page loaded |
| Q8 | Does the dashboard stay fast with 200,000 trials? | Everyone | Indexes and `EXPLAIN ANALYZE` | Not visible, measured in `performance.md` | Sequential scans |

## 2. REST API (`/api/v1`)

Two resources: **trials** and **services** (categories). All bodies are JSON. All errors use one shape:

```json
{"error": {"status": 404, "title": "Not Found", "detail": "Trial 999 does not exist."}}
```

### Services

| Method | Path | What it does | Success | Errors |
| --- | --- | --- | --- | --- |
| GET | `/api/v1/services` | List categories. Optional `?active=true` | 200 | none expected |
| POST | `/api/v1/services` | Create a category from `{"name": "..."}` | 201 + `Location` | 400 bad JSON, 409 duplicate name, 422 invalid name |
| PATCH | `/api/v1/services/<id>` | Rename or switch a category on or off (`name`, `active`) | 200 | 400, 404, 409 duplicate name, 422 |
| POST | `/api/v1/services/<id>/warn-next` | Warn the soonest-ending active trial in this category using `FOR UPDATE SKIP LOCKED` | 200 with the warned trial | 404 no such category, 409 nothing left to warn |

### Trials

| Method | Path | What it does | Success | Errors |
| --- | --- | --- | --- | --- |
| GET | `/api/v1/trials` | List trials with `status`, `service_id`, `limit`, `offset` filters. Returns `total`, `limit`, `offset`, `items` | 200 | 422 bad filter or paging value |
| POST | `/api/v1/trials` | Log a trial: `app_name`, `account_email`, `service_id`, `payment_method`, `price`, `end_date` | 201 + `Location` | 400 bad JSON, 409 duplicate trial, 422 validation |
| GET | `/api/v1/trials/<id>` | One trial with email, category, and queue position | 200 | 404 |
| PATCH | `/api/v1/trials/<id>` | Change `status` (state machine below) | 200 | 400, 404, 409 illegal transition, 422 unknown status |
| DELETE | `/api/v1/trials/<id>` | Hard delete a trial logged by mistake | 204 | 404, 409 if canceled or charged |

### Status rules for PATCH

| From | Allowed to |
| --- | --- |
| `active` | `warned`, `canceled`, `charged` |
| `warned` | `canceled`, `charged` |
| `canceled` | nothing (409) |
| `charged` | nothing (409) |

Canceled and charged are final because they feed "total saved" (FR-09) and must stay on record. This is the same reasoning as FR-11.

### Error codes used

| Code | Meaning in this API |
| --- | --- |
| 400 | Body is not valid JSON |
| 404 | Trial or category does not exist |
| 405 | Wrong method for the path |
| 409 | Valid request that conflicts with current data (duplicate, illegal status move, nothing to warn) |
| 422 | Valid JSON but a field fails validation (bad price, past date, unknown payment method) |
| 500 | Unexpected server error, same JSON shape, no stack trace |

## 3. Order of work

1. Part 2: JOIN query in `queries.py`, wire into `/dashboard`
2. Part 3: window-function position, wire into `/trial/<id>`
3. Part 4: reports page and High cost badge
4. Part 5: `warn_next()` and the two-terminal lock test
5. Part 6: 200k rows, indexes, `EXPLAIN ANALYZE`
6. Parts 7-8: `api.py` blueprint
7. Part 9: `docs/api.md` and Postman collection
8. Part 10: demo plan, report, PR, tag `week6`