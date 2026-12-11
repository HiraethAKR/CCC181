# Week 6 Initial Presentation Plan — Expect The Unexpected (7 Minutes)

This plan covers the **initial presentation** (web app + database + REST API). For the **December 16 final demonstration**, I will add 2–3 minutes for the Flutter mobile app plus any fixes from initial presentation feedback.

## 7-Minute Timeline

| Time | Part | What I will show |
| --- | --- | --- |
| 1 min | **Problem** | Setting (personal/household free-trial tracking on GCash/Maya/card), personas (**Lina** = casual mobile user, **Bea** = multi-account student watchdog), core problem (forgotten logins + silent auto-debits), and MVP scope. |
| 2 min | **User flow** | At 375 px phone width: log a free trial on `/add` (using quick preset + account email + payment method), land on **Trial Watch** (`/trial/<id>`) showing days left and window-function position (`X of Y`), then switch to **Watchdog Dashboard** (`/dashboard`) to filter by category, click **Warn next**, and mark a trial **Canceled** (watching Trial Watch update within 10 seconds). |
| 1 min | **Data** | Show ERD (`docs/week4/erd.png`), query live rows in `psql` (`SELECT id, app_name, status, end_date FROM trials;`), and open `/dashboard/reports` to show Daily Summary, Active Risk by Category (including empty categories), and Bea's Saved vs. Charged breakdown. |
| 2 min | **API** | Open Postman and run the **Expect The Unexpected API** collection (23 requests, all tests passing), then send one intentional failure request (`POST /api/v1/trials` with bad fields → `422` or `PATCH` canceled → active → `409`) to show the unified JSON error format. |
| 1 min | **Code** | Walk through `queries.py` (`WATCH_LIST` 3-table JOIN + scalar subquery, or `warn_next` with `FOR UPDATE SKIP LOCKED`) and `api.py` (`trial_json` serializer + `problem()` error handler) in my own words. |

## Failure Plan

- Start Docker (`docker compose up -d`), confirm `docker compose ps` is `healthy`, run `flask --app app run --debug`, and seed/log sample trials across categories **before** my turn.
- Keep Postman already open with the collection imported and `base_url = http://127.0.0.1:5000`.
- Keep backup screenshots ready in `docs/week6/screenshots/` (dashboard, Trial Watch, reports, `EXPLAIN ANALYZE`, Postman Runner) in case Docker or the projector has issues.

## Practised Answers to Likely Questions

1. **Data — Why these tables and keys? What happens on delete?**
   - Three normalized tables: `users` (one row per lowercased email via `UNIQUE`), `services` (categories with `active` boolean), and `trials` (holds `user_id` and `service_id` foreign keys plus `price`, `payment_method`, `end_date`, `status`).
   - Both foreign keys use `ON DELETE RESTRICT` so deleting a category or user never silently wipes trial history or breaks Bea's "Saved from canceled" total. Categories with trials are switched off (`active = false`) instead of deleted, and hard-deleting a trial is only allowed while it is `active` or `warned` (`FR-11`).

2. **Queries — Walk me through this join. Where is your index used?**
   - `WATCH_LIST` in `queries.py` joins `trials t` to `users u` (`u.id = t.user_id`) and `services s` (`s.id = t.service_id`), filters `status IN ('active', 'warned')` plus an optional `:service_id` bound parameter, and sorts by `t.end_date, t.id`. That replaced the ORM N+1 lazy loads with one query for the dashboard table.
   - My partial composite index `ix_trials_active_end` on `(service_id, end_date, id) WHERE status = 'active'` is used by `warn_next` and active-category lookups. On 200,000 rows, `EXPLAIN ANALYZE` switched from a `Parallel Seq Scan` + `Sort` (`112.940 ms`) to an `Index Only Scan` (`4.179 ms`, ~27× faster).

3. **Concurrency — What if two users do this at the same moment?**
   - If two household members press **Warn next** in the same category at once, `warn_next(service_id)` uses `.with_for_update(skip_locked=True)` inside a short transaction. The first session locks the soonest active row, while the second skips the locked row and warns the next trial instead of duplicating or blocking.
   - If someone double-submits `/add` or two requests log the exact same trial or email at the same moment, PostgreSQL's `UNIQUE` constraints (`users_email_key` and `uq_trials_user_app_end`) reject the duplicate; Flask catches `IntegrityError`, rolls back, and returns `409 Conflict`.

4. **API design — Why this status code? Why `PATCH` and not `PUT`?**
   - `201 Created` (with `Location` header) for new resources, `204 No Content` for successful deletes, `400` when the request body isn't valid JSON or a query param is unknown, `422` when JSON parses fine but field values fail validation, `404` when an ID doesn't exist, and `409 Conflict` when a request clashes with current state (duplicate record, illegal status transition like `canceled → active`, or nothing left to warn).
   - I used `PATCH` instead of `PUT` because `PUT` means replacing the entire resource, whereas we only update specific fields (`status` on a trial, or `name`/`active` on a category).

5. **Validation — What stops bad data if someone skips your form?**
   - Three layers: HTML form attributes in the browser, server-side checks in Flask (`app.py` and `api.py` return `400`/`422` JSON/errors even via `curl` or Postman), and PostgreSQL constraints (`CHECK (price > 0)`, `CHECK` on `payment_method` and `status`, `NOT NULL`, `FOREIGN KEY`, and `UNIQUE`) as the last line of defense even if Flask is bypassed.

6. **Process — Show the issue, branch, and pull request for this feature.**
   - GitHub Issue **#6** (`Week 6: queries, reports and REST API`), implemented on branch `feature/week6-api` with incremental checkpoint commits referencing `#6`, merged into `main` via Pull Request, and tagged `week6`.