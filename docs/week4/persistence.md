# Week 4 Persistence Proof — Expect The Unexpected

Checks **NFR-01**: *No trial is lost when Flask or the database restarts.*

## 1. Restart test (Flask + Docker)

### Steps
1. Logged trials across all four categories (`Design & Productivity`, `Streaming & Entertainment`, `Reading Apps`, `Mobile Games`) so there were 7 rows in `trials`: 2 `warned`, 1 `active`, 3 `canceled`, and 1 `charged`.
2. Captured the Watchdog Dashboard (`/dashboard`) and the `psql` output of `SELECT id, app_name, status, service_id, created_at FROM trials ORDER BY id;`.
3. Stopped Flask with `Ctrl+C`, ran `docker compose down` (keeping the named `pgdata` volume), and checked `docker compose ps` to confirm nothing was running.
4. Started PostgreSQL again with `docker compose up -d`, waited for `docker compose ps` to show `healthy`, and restarted Flask with `flask --app app run --debug`.
5. Reloaded `/dashboard` and ran the exact same `SELECT` query in `psql`.

### Before vs. After Restart

| Before restart | After restart |
| --- | --- |
| ![Dashboard before restart](screenshots/before-restart-dashboard.png) | ![Dashboard after restart](screenshots/after-restart-dashboard.png) |
| ![psql before restart](screenshots/before-restart-psql.png) | ![psql after restart](screenshots/after-restart-psql.png) |

**Result:** Passed. Every trial ID (`1, 12, 13, 14, 15, 16, 17`), status, `service_id`, `created_at` timestamp, and dashboard total (`₱1498.00` risk, `3` watched, `₱1749.00` saved) was identical after restarting both Docker and Flask.

## 2. Rebuild from scratch

Ran:

```bash
docker compose down -v
docker compose up -d
flask --app app db upgrade
flask --app app seed
```

**Result:** Passed. Both migrations (`initial tables` and `add services.active`) applied cleanly onto an empty volume, `flask --app app seed` inserted all 4 starting categories (`active = true`), `/add` loaded all 4 categories in the dropdown, and logging a new trial saved to PostgreSQL without errors.