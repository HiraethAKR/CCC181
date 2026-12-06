# Week 4 Schema Self-Review

1. **Coverage:** Does every requirement with *Stores data? = Yes* have a table or column? Does each persona's top task have the data it needs? Is there any table or column that no requirement needs?
   - Answer: Yes for FR-01 to FR-08, FR-11, FR-12 and FR-13. Lina's tasks (log, check, cancel) and Bea's tasks (view sorted, filter, flag, totals) all have their data. I checked every column against a requirement and none is unused.

2. **One fact in one place:** Is any fact stored in more than one row or table?
   - Answer: No. An email is stored once in `users`, and a category name once in `services`. Trials only keep ids.

3. **Facts, not results:** Am I storing anything I could compute instead?
   - Answer: No. the days left, how many trials expire sooner, total at risk and total saved are all computed. (`status` is entered by a person intentionally since the app can't know if the user cancelled a subscription themselves.)

4. **Bad data:** What mistakes could Lina or Bea make, and which constraint stops each one?
   - Answer:
     - Price of 0 or negative: `CHECK (price > 0)`.
     - Same email in different cases: Flask lowercases it, and `UNIQUE` on `users.email` blocks a second row.
     - Wrong category: the foreign key and a Flask check.
     - Made-up status or payment method: `CHECK` constraints.
     - Double tap on submit: `main.js` disables the button and Flask redirects after saving, but the database does not stop a duplicate.

5. **Deletes:** For every foreign key, did I choose RESTRICT, CASCADE or SET NULL on purpose? Would any delete destroy history I need?
   - Answer: Both foreign keys use RESTRICT on purpose. No route deletes users. But FR-11 lets a watchdog hard-delete any trial, including a canceled one, which would lower "total saved" (see Entry 2).

6. **Types:** Is every moment in time a `timestamptz`? Is anything stored as text that should be a number, a date or a true/false value?
   - Answer:
      - `created_at` is `timestamptz`.
      - `end_date` is a `date`, because it is a calendar day, not a moment.
      - `price` is `numeric(10,2)`, so it can hold centavos.
      - `active` is a boolean.
      - Nothing is stored as text that should not be.

## Entries

### Entry 1

**Works well:** The status and payment method are limited by `CHECK` constraints, so the database refuses anything outside the four allowed values even if Flask is skipped (NFR-03).

**Problem:** (found by question 1) FR-15 is marked *Stores data? = Yes*, but no table or column supports it. Made it so it works with the `end_date` instead.

**Change:** In `docs/requirements.md`, FR-15 now says *No (computed from end_date)*. The schema stays the same.

### Entry 2

**Works well:** Both foreign keys use `ON DELETE RESTRICT`, so a category or account that still has trials cannot be deleted by accident.

**Problem:** (found by question 5) FR-11 allows a hard delete of any trial. Deleting a canceled trial would remove it from "total saved" (FR-09), and the history would be gone for good.

**Change:** FR-11 now only allows deleting a trial that is still active or warned. Canceled and charged trials stay as records. Flask refuses the delete with a message, and `requirements.md` is updated to say so.

### Entry 3

**Works well:** `UNIQUE` on `users.email` means one email is one account, which is what lets the dashboard show which login holds each trial (FR-02, NFR-02).

**Problem:** (found by question 4) Two quick submits of the same trial would both pass Flask and create two identical rows, because nothing in the database says they are the same trial.

**Change:** Added `UNIQUE (user_id, app_name, end_date)` to `trials`, named `uq_trials_user_app_end`. Flask will catch the `IntegrityError` and show a message. `schema.md`, the ERD notes and `erd.dbml` are updated.