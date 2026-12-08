# Week 4 Validation in Three Layers — Expect The Unexpected

Validation is enforced in three places:

1. **Browser (HTML attributes):** Fast feedback for honest users on `/add` (`required`, `type="email"`, `maxlength="80"`, `maxlength="120"`, `min="0.01"`, `step="0.01"`) and `/dashboard/services` (`required`, `maxlength="60"`).
2. **Flask (server-side checks):** Runs even when the browser form is skipped (tested with `curl`). Duplicate database conflicts (`IntegrityError`) are caught with `db.session.rollback()` in `add_trial()`, `service_create()`, and `service_edit()` so the session stays usable.
3. **PostgreSQL (schema constraints):** Last line of defense even if Flask is skipped (tested directly in `psql`).

## Test results

Before and after all `curl` tests, `SELECT count(*) FROM trials;` stayed at `2`.

| Rule | Layer | How I tested it | What happened |
| --- | --- | --- | --- |
| Required fields, email format, max lengths (80 / 120 / 60), price > 0 | Browser | Checked form attributes in `templates/add.html` and `templates/services.html` and submitted invalid inputs in Chrome | Inputs match column limits (`maxlength="80"`, `maxlength="120"`, `maxlength="60"`, `min="0.01"`, `required`); Bootstrap invalid feedback blocks empty or malformed entries |
| Empty app name, invalid email, missing category (`999`), bad payment method (`cash`), price `0`, past date | Flask | `curl -s -i -X POST http://127.0.0.1:5000/add -d "app_name=" -d "account_email=not-an-email" -d "service_id=999" -d "payment_method=cash" -d "price=0" -d "end_date=2020-01-01"` | `HTTP/1.1 400 BAD REQUEST`; trial count stayed `2` |
| App name must be 80 characters or fewer | Flask | `curl -s -i -X POST http://127.0.0.1:5000/add` with a 100-character `app_name` (`AAA...`) and valid other fields | `HTTP/1.1 400 BAD REQUEST`; trial count stayed `2` |
| End date cannot be in the past | Flask | `curl -s -i -X POST http://127.0.0.1:5000/add` with `end_date=2025-01-01` and valid other fields | `HTTP/1.1 400 BAD REQUEST`; trial count stayed `2` |
| Switched-off category cannot be chosen on `/add` | Flask | Switched off `Mobile Games` (`id = 4`, `active = f`) on `/dashboard/services`, then sent `curl -s -i -X POST http://127.0.0.1:5000/add` with `service_id=4` | `HTTP/1.1 400 BAD REQUEST`; trial count stayed `2` |
| Category must exist (`FOREIGN KEY`) | Database | `INSERT INTO trials (app_name, price, end_date, user_id, service_id) VALUES ('Test', 100, '2026-12-25', 1, 999);` | `ERROR: insert or update on table "trials" violates foreign key constraint "trials_service_id_fkey"` |
| Price must be greater than 0 (`CHECK`) | Database | `INSERT INTO trials (app_name, price, end_date, user_id, service_id) VALUES ('Test', 0, '2026-12-25', 1, 1);` | `ERROR: new row for relation "trials" violates check constraint "ck_trials_price"` |
| Payment method must be one of four allowed values (`CHECK`) | Database | `INSERT INTO trials (app_name, price, payment_method, end_date, user_id, service_id) VALUES ('Test', 100, 'crypto', '2026-12-25', 1, 1);` | `ERROR: new row for relation "trials" violates check constraint "ck_trials_payment_method"` |
| Status must be one of four allowed values (`CHECK`) | Database | `UPDATE trials SET status = 'expired' WHERE id = 1;` | `ERROR: new row for relation "trials" violates check constraint "ck_trials_status"` |
| One account per email (`UNIQUE`) | Database | Inserted `('existing@email.com')` into `users` a second time | `ERROR: duplicate key value violates unique constraint "users_email_key"` |
| No duplicate trial for same user, app and end date (`UNIQUE`) | Database | Inserted `('Canva Pro', 800, '2026-12-20', 1, 1)` into `trials` a second time | `ERROR: duplicate key value violates unique constraint "uq_trials_user_app_end"` |
| App name cannot be empty (`NOT NULL`) | Database | `INSERT INTO trials (app_name, price, end_date, user_id, service_id) VALUES (NULL, 100, '2026-12-25', 1, 1);` | `ERROR: null value in column "app_name" of relation "trials" violates not-null constraint` |
| Category with trials cannot be deleted (`ON DELETE RESTRICT`) | Database | `DELETE FROM services WHERE id = 1;` | `ERROR: update or delete on table "services" violates foreign key constraint "trials_service_id_fkey" on table "trials"` |

## Database defaults check

Inserted one valid row directly in `psql` without specifying `payment_method`, `status`, or `created_at`:

```sql
INSERT INTO trials (app_name, price, end_date, user_id, service_id)
VALUES ('PSQL Default Test', 199.50, '2026-12-28', 1, 1)
RETURNING id, payment_method, status, created_at;
```

Result:

```text
 id | payment_method | status |          created_at
----+----------------+--------+-------------------------------
  9 | other          | active | 2026-12-08 15:21:53.273343+00
```

PostgreSQL generated `id = 9` and filled in `payment_method = 'other'`, `status = 'active'`, and `created_at` in UTC (`timestamptz`). The test row was deleted afterward.

## SQL injection check

Ran:

```bash
git grep -nE "f[\"'].*(SELECT|INSERT|UPDATE|DELETE)" -- "*.py"
```

Output: none. All queries in `app.py` use SQLAlchemy ORM (`db.select`, `db.session.get`, `db.get_or_404`) with bound parameters.