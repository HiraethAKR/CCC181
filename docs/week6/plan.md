# Week 6 Plan: Expect The Unexpected

Week 6 adds multi-table SQL queries, a safe "Warn next" action under concurrency, and a JSON REST API. Personas are the same as in Weeks 3 and 4: **Lina** (casual mobile user who logs trials) and **Bea** (multi-account student and household watchdog).

## 1a. The questions the app asks

| Question | Who asks | Requirement | Kind of query |
| --- | --- | --- | --- |
| Which active and warned trials are there, with account email and category name on each row, soonest end date first? | Bea | FR-02, FR-04, FR-05 | JOIN of three tables (`trials`, `users`, `services`) |
| Where is my trial in its category's line, for example "2 of 5"? | Lina | FR-03 | Window functions: `ROW_NUMBER()` and `COUNT(*)` with `OVER (PARTITION BY service_id ...)` |
| For each day, how many trials were logged, and how many are now active, warned, canceled or charged? | Bea | FR-16 | Aggregate with `FILTER`, in a CTE |
| For each category, how many trials and how many pesos at risk, including categories with none? | Bea | FR-16 | `LEFT JOIN` with `GROUP BY` |
| Which trials cost more than the average active or warned trial? | Bea | FR-09 | Scalar subquery |
| **Bea's report:** how many pesos were saved (canceled) versus lost (charged), by category and payment method? | Bea | FR-09, FR-13, FR-16 | `GROUP BY` with `FILTER` and `COALESCE(SUM(price), 0)` |
| When two people press "Warn next urgent" at the same moment, does each warn a different trial? | Bea and household | FR-06 | Transaction with `FOR UPDATE SKIP LOCKED` |
| Does the dashboard stay fast with 200,000 trials? | Everyone | NFR-04 | Indexes and `EXPLAIN ANALYZE` |

## 1b. API endpoints

Plural nouns, action in the HTTP method, every path starts with `/api/v1`. The category (`services`) resource is this setting's own resource: it has a list endpoint and endpoints that change data.

| Method and path | Purpose | Success | Errors | Requirement |
| --- | --- | --- | --- | --- |
| `GET /api/v1/services` | List active categories | 200 | | FR-12 |
| `POST /api/v1/services` | Create a category | 201 | 400, 409, 422 | FR-12 |
| `PATCH /api/v1/services/{id}` | Rename or switch a category on or off | 200 | 400, 404, 409, 422 | FR-12 |
| `GET /api/v1/trials?status=active` | List trials, filtered and paged | 200 | 400 | FR-04, FR-05 |
| `POST /api/v1/trials` | Log a trial | 201 | 400, 409, 422 | FR-01, FR-13 |
| `GET /api/v1/trials/{id}` | One trial with email, category and position in line | 200 | 404 | FR-02, FR-03 |
| `PATCH /api/v1/trials/{id}` | Change status (warn, cancel, charged) | 200 | 400, 404, 409, 422 | FR-06, FR-07, FR-08 |
| `DELETE /api/v1/trials/{id}` | Remove a mistaken trial | 204 | 404, 409 | FR-11 |
| `POST /api/v1/services/{id}/warn-next` | Warn the soonest-ending active trial in a category | 200 | 404, 409 | FR-06 |

### Allowed status changes (PATCH)

| From | Allowed to |
| --- | --- |
| `active` | `warned`, `canceled`, `charged` |
| `warned` | `canceled`, `charged` |
| `canceled` | nothing (409) |
| `charged` | nothing (409) |

Canceled and charged are final because they feed "total saved" (FR-09) and must stay on record, the same reason FR-11 only deletes active or warned trials.

### One error format

```json
{ "title": "Invalid trial.", "status": 422, "errors": { "price": "Enter an amount greater than 0." } }
```

| Code | Meaning in this API |
| --- | --- |
| 400 | Body is not a JSON object, or a query value (like `status`) is unknown |
| 404 | Trial or category does not exist |
| 405 | Wrong method for the path |
| 409 | Valid request that conflicts with current data (duplicate, illegal status change, nothing to warn) |
| 422 | Valid JSON but a field fails validation (bad price, past date, unknown payment method) |
| 500 | Unexpected error, same JSON shape, no stack trace |

## Order of work

Part 2 JOIN and dashboard, Part 3 window function, Part 4 reports, Part 5 `warn_next`, Part 6 indexes, Parts 7-8 `api.py`, Part 9 `docs/api.md` and Postman, Part 10 demo plan, report, PR.