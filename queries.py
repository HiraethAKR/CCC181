"""SQL queries for Expect The Unexpected, written with text() and named parameters."""
from sqlalchemy import text

from models import db

WATCH_LIST = text("""
    SELECT t.id,
           t.app_name,
           u.email   AS email,
           s.name    AS service,
           t.price,
           t.end_date,
           t.status,
           t.created_at
    FROM trials t
    JOIN users u    ON u.id = t.user_id
    JOIN services s ON s.id = t.service_id
    WHERE t.status IN ('active', 'warned')
      AND (CAST(:service_id AS integer) IS NULL OR t.service_id = :service_id)
    ORDER BY t.end_date, t.id
""")

POSITION = text("""
    WITH line AS (
        SELECT id,
               ROW_NUMBER() OVER (PARTITION BY service_id ORDER BY end_date, id) AS position,
               COUNT(*)     OVER (PARTITION BY service_id)                       AS in_line
        FROM trials
        WHERE status IN ('active', 'warned')
    )
    SELECT position, in_line FROM line WHERE id = :trial_id
""")

def queue_position(trial_id):
    """Return (position, in_line) for an active or warned trial, else (None, None)."""
    row = db.session.execute(POSITION, {"trial_id": trial_id}).first()
    return (row.position, row.in_line) if row else (None, None)

def watch_list(service_id=None):
    return db.session.execute(WATCH_LIST, {"service_id": service_id}).mappings().all()