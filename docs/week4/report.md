# Week 4 Report — Expect The Unexpected

## Title details

- **App name:** Expect The Unexpected
- **Setting:** Personal and household free-trial and subscription tracking (students and home phone users with GCash, Maya or card auto-debit)
- **Student name:** Senica, Brent Jehu
- **Student ID:** 2024-1714
- **Section:** CS3B
- **Date:** 2026-12-09
- **Pull Request:** https://github.com/HiraethAKR/CCC181/pull/5

## Requirements

Full document: [docs/requirements.md](../requirements.md)

- Wrote **15 functional requirements** (`FR-01` to `FR-15`, including **5 setting-specific ★** requirements) and **7 non-functional requirements** (`NFR-01` to `NFR-07`).
- **MVP:** `FR-01, FR-02, FR-03, FR-04, FR-06, FR-07, FR-08, FR-13, FR-14`, backed by `NFR-01, NFR-02, NFR-03, NFR-05, NFR-07`.
- **Feedback from real users:** Checked the list with two people from my setting (a multi-account student user and a regular mobile user). Both said knowing *which wallet* (GCash, Maya, or debit card) a trial will charge matters just as much as which email holds it, and the multi-account user also asked for a way to delete a mistyped entry. Based on their feedback, I promoted **FR-13 (payment method)** from *Should* to **Must** and added it to the MVP, while confirming **FR-11 (delete mistaken active/warned trials)**.

## ERD

Full design notes: [docs/week4/schema.md](schema.md)

![ERD](erd.png)

Relationships:
- One user has many trials. Each trial belongs to exactly one user (`1 : N`, foreign key `trials.user_id`, `ON DELETE RESTRICT`).
- One service (category) has many trials. Each trial belongs to exactly one service (`1 : N`, foreign key `trials.service_id`, `ON DELETE RESTRICT`).

## Schema

Output of `\d users`, `\d services`, and `\d trials` in `psql`:

```text
                                    Table "public.users"
 Column |          Type          | Collation | Nullable |              Default
--------+------------------------+-----------+----------+-----------------------------------
 id     | integer                |           | not null | nextval('users_id_seq'::regclass)
 email  | character varying(120) |           | not null |
Indexes:
    "users_pkey" PRIMARY KEY, btree (id)
    "users_email_key" UNIQUE CONSTRAINT, btree (email)
Referenced by:
    TABLE "trials" CONSTRAINT "trials_user_id_fkey" FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE RESTRICT

                                   Table "public.services"
 Column |         Type          | Collation | Nullable |               Default
--------+-----------------------+-----------+----------+--------------------------------------
 id     | integer               |           | not null | nextval('services_id_seq'::regclass)
 name   | character varying(60) |           | not null |
 active | boolean               |           | not null | true
Indexes:
    "services_pkey" PRIMARY KEY, btree (id)
    "services_name_key" UNIQUE CONSTRAINT, btree (name)
Referenced by:
    TABLE "trials" CONSTRAINT "trials_service_id_fkey" FOREIGN KEY (service_id) REFERENCES services(id) ON DELETE RESTRICT

                                         Table "public.trials"
     Column     |           Type           | Collation | Nullable |              Default
----------------+--------------------------+-----------+----------+------------------------------------
 id             | integer                  |           | not null | nextval('trials_id_seq'::regclass)
 app_name       | character varying(80)    |           | not null |
 price          | numeric(10,2)            |           | not null |
 payment_method | character varying(10)    |           | not null | 'other'::character varying
 end_date       | date                     |           | not null |
 status         | character varying(20)    |           | not null | 'active'::character varying
 created_at     | timestamp with time zone |           | not null | now()
 user_id        | integer                  |           | not null |
 service_id     | integer                  |           | not null |
Indexes:
    "trials_pkey" PRIMARY KEY, btree (id)
    "uq_trials_user_app_end" UNIQUE CONSTRAINT, btree (user_id, app_name, end_date)
Check constraints:
    "ck_trials_payment_method" CHECK (payment_method::text = ANY (ARRAY['gcash'::character varying, 'maya'::character varying, 'card'::character varying, 'other'::character varying]::text[]))
    "ck_trials_price" CHECK (price > 0::numeric)
    "ck_trials_status" CHECK (status::text = ANY (ARRAY['active'::character varying, 'warned'::character varying, 'canceled'::character varying, 'charged'::character varying]::text[]))
Foreign-key constraints:
    "trials_service_id_fkey" FOREIGN KEY (service_id) REFERENCES services(id) ON DELETE RESTRICT
    "trials_user_id_fkey" FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE RESTRICT
```

## Design decisions

1. **Stored `payment_method` on `trials` instead of `users`:** Bea and Lina can link different trials to GCash, Maya, or a debit card depending on the app (`FR-13`), so the payment method is a fact about each trial rather than a fixed attribute of an email account.
2. **Used `ON DELETE RESTRICT` on both foreign keys and restricted hard-delete to active/warned trials:** Deleting a category or a canceled trial would break Bea's `"Saved from canceled"` total (`FR-09`) and wipe historical records. Instead, categories with trials must be switched off (`services.active = false`, `FR-12`) and canceled trials stay in the table (`FR-07`).
3. **Computed `days_left`, `trials_sooner`, `total_at_risk`, and `total_saved` instead of storing them:** Following the rule to store facts (`end_date`, `price`, `status`, `created_at`) rather than derived results keeps the schema normalized and avoids updating multiple rows every time a day passes or a trial is added or canceled (`FR-03`, `FR-09`).

## Self-review

Full review: [docs/week4/schema-review.md](schema-review.md)

- **Mismatch on `FR-15`:** `FR-15` (in-app reminders) was originally marked *Stores data? = Yes* even though no table or column stored reminder records. Updated `requirements.md` so `FR-15` is computed from `end_date`.
- **Hard delete risking savings history:** `FR-11` originally allowed hard-deleting any trial, which could delete canceled rows and lower `total_saved` (`FR-09`). Restricted hard-delete to `active` or `warned` trials only.
- **Duplicate submits at the database layer:** Double-submitting the same trial could pass Flask checks and create duplicate rows. Added `UNIQUE (user_id, app_name, end_date)` (`uq_trials_user_app_end`) and caught `IntegrityError` with `db.session.rollback()` in `app.py`.

## Migrations

1. `migrations/versions/b716998324c1_initial_tables.py` — Creates the `users`, `services`, and `trials` tables with all primary keys, foreign keys (`ON DELETE RESTRICT`), `CHECK` constraints, `UNIQUE` constraints, and defaults.
2. `migrations/versions/1a22078bf1e4_add_services_active.py` — Adds the non-null `active` boolean column (`server_default=true`) to `services` so categories can be switched off without breaking existing rows.

## CRUD

| Operation | Route | Requirement | Screenshot |
| --- | --- | --- | --- |
| **Create** | `POST /add` | FR-01, FR-13 | ![Create trial](screenshots/crud-create.png) |
| **Read** | `GET /trial/<id>` (and `GET /dashboard`) | FR-02, FR-03, FR-04 | ![Read trial](screenshots/crud-read.png) |
| **Update** | `POST /dashboard/trials/<id>/<action>` | FR-06, FR-08 | ![Update trial status](screenshots/crud-update.png) |
| **Soft delete** | `POST /trial/<id>/cancel` & `POST /dashboard/trials/<id>/cancel` | FR-07 | ![Soft delete / cancel trial](screenshots/crud-soft-delete.png) |
| **Hard delete** | `POST /dashboard/trials/<id>/delete` | FR-11 | ![Hard delete mistaken trial](screenshots/crud-hard-delete.png) |

## Validation

Full test log: [docs/week4/validation.md](validation.md)

- **Browser:** Form inputs in `add.html` and `services.html` use `required`, `type="email"`, `min="0.01"`, and `maxlength` matching the column sizes (`80`, `120`, `60`).
- **Flask (`curl`):** Four direct `POST /add` requests skipping the browser (empty/invalid fields, 100-char app name, past end date, and a switched-off category) all returned `HTTP/1.1 400 BAD REQUEST` and left `SELECT count(*) FROM trials;` unchanged at `2`. `IntegrityError` conflicts trigger `db.session.rollback()`.
- **Database (`psql`):** Tested every constraint type directly (`FOREIGN KEY`, `CHECK` on price/payment_method/status, `UNIQUE` on `users.email` and `uq_trials_user_app_end`, `NOT NULL`, and `ON DELETE RESTRICT`), and confirmed `git grep` found zero SQL strings in f-strings.
- **Most useful PostgreSQL error:** `ERROR: duplicate key value violates unique constraint "uq_trials_user_app_end"` — it catches duplicate trial submissions right at the database layer even if two requests arrive at the exact same moment.

## Persistence

Full log: [docs/week4/persistence.md](persistence.md)

| Before restart | After restart |
| --- | --- |
| ![Dashboard before restart](screenshots/before-restart-dashboard.png) | ![Dashboard after restart](screenshots/after-restart-dashboard.png) |
| ![psql before restart](screenshots/before-restart-psql.png) | ![psql after restart](screenshots/after-restart-psql.png) |

- **NFR-01 passed:** Stopping Flask and running `docker compose down` followed by `docker compose up -d` preserved all 7 trials, statuses, timestamps, and dashboard totals identically.
- **Rebuild from scratch passed:** Running `docker compose down -v`, `docker compose up -d`, `flask --app app db upgrade`, and `flask --app app seed` rebuilt the entire schema and seeded all 4 categories cleanly on an empty volume.

## Reflection

- **Hardest part this week:** Connecting all three layers cleanly (Docker port `5433`, migrations, and keeping `models.py`, `schema.md`, and `app.py` in sync when dropping unused columns and adding `services.active` in a second migration).
- **Hardest requirement to write in a testable way:** `NFR-02` and `NFR-03` — turning vague ideas like "keep the data clean" into concrete rules that can actually be tested with `curl` and `psql` (e.g., case-insensitive email reuse and exact rejected values).
- **Report Bea would want next week (Week 5):** *"How much money did I save from canceled trials versus lose to charged trials, grouped by category and payment method, per month?"*

## Declaration

- Used an AI coding assistant (Gemini) to review SQLAlchemy model syntax, plan `curl` and `psql` validation commands, and structure documentation checklists. All requirements, real-user feedback, schema decisions, testing, screenshots, and verification were done by me.