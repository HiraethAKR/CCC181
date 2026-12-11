# Week 6 Concurrency — Expect The Unexpected

## 1. Two-terminal lock test (`psql`)

Tested on `trials` with two `active` rows in `service_id = 1` (`#9 Canva Pro` ending sooner, `#8 Canva Pro` next).

### With `FOR UPDATE` (waits)

**Terminal 1:**
```text
trialwatch=# BEGIN;
BEGIN
trialwatch=*# SELECT id, app_name FROM trials
trialwatch-*# WHERE service_id = 1 AND status = 'active'
trialwatch-*# ORDER BY end_date, id
trialwatch-*# LIMIT 1
trialwatch-*# FOR UPDATE;
 id | app_name
----+-----------
  9 | Canva Pro
(1 row)

trialwatch=*# COMMIT;
COMMIT
```

**Terminal 2** *(blocked on `SELECT` until Terminal 1 ran `COMMIT`)*:
```text
trialwatch=# BEGIN;
BEGIN
trialwatch=*# SELECT id, app_name FROM trials
trialwatch-*# WHERE service_id = 1 AND status = 'active'
trialwatch-*# ORDER BY end_date, id
trialwatch-*# LIMIT 1
trialwatch-*# FOR UPDATE;
 id | app_name
----+-----------
  9 | Canva Pro
(1 row)

trialwatch=*# COMMIT;
COMMIT
```

### With `FOR UPDATE SKIP LOCKED` (skips locked row)

**Terminal 1:**
```text
trialwatch=# BEGIN;
BEGIN
trialwatch=*# SELECT id, app_name FROM trials
trialwatch-*# WHERE service_id = 1 AND status = 'active'
trialwatch-*# ORDER BY end_date, id
trialwatch-*# LIMIT 1
trialwatch-*# FOR UPDATE SKIP LOCKED;
 id | app_name
----+-----------
  9 | Canva Pro
(1 row)

trialwatch=*# COMMIT;
COMMIT
```

**Terminal 2** *(did not wait — skipped `#9` and immediately returned `#8`)*:
```text
trialwatch=# BEGIN;
BEGIN
trialwatch=*# SELECT id, app_name FROM trials
trialwatch-*# WHERE service_id = 1 AND status = 'active'
trialwatch-*# ORDER BY end_date, id
trialwatch-*# LIMIT 1
trialwatch-*# FOR UPDATE SKIP LOCKED;
 id | app_name
----+-----------
  8 | Canva Pro
(1 row)

trialwatch=*# COMMIT;
COMMIT
```

**What changed:** With plain `FOR UPDATE`, Terminal 2 waited until Terminal 1 committed and then read the same row (`#9`). With `FOR UPDATE SKIP LOCKED`, Terminal 2 did not block—it skipped the locked row (`#9`) and immediately selected the next soonest-ending active trial (`#8`).

## 2. Races in Expect The Unexpected and how they are prevented

| Race condition in our setting | What would go wrong without protection | Protection used |
| --- | --- | --- |
| **Two household watchdogs press "Warn next" in the same category at the same moment** (e.g., Bea on laptop and a family member on phone) | Both read the same soonest `active` trial before either commits, warning the same trial twice and leaving the next urgent trial unwarned. | **Row lock (`FOR UPDATE SKIP LOCKED`)** inside a short transaction in `warn_next(service_id)`. The transaction locks the first row, updates `status = 'warned'`, and commits immediately. |
| **Double-submit on `/add` or two requests logging the exact same trial or new email simultaneously** (e.g., Lina taps submit twice on slow mobile data) | Both pass Flask's `SELECT` check before either inserts, creating duplicate user rows for the same email or duplicate trial rows for the same app and end date. | **`UNIQUE` constraints** in PostgreSQL: `users_email_key` on `users(email)` and `uq_trials_user_app_end` on `trials(user_id, app_name, end_date)`. Flask catches `IntegrityError`, rolls back, and returns `409 Conflict`. |