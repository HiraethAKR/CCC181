"""SQL queries for Expect The Unexpected, written with text() and named parameters."""
from sqlalchemy import text

from models import Trial, db

WATCH_LIST = text("""
    SELECT t.id,
           t.app_name,
           u.email   AS email,
           s.name    AS service,
           t.price,
           t.end_date,
           t.status,
           t.created_at,
           t.price > (
               SELECT AVG(price)
               FROM trials
               WHERE status IN ('active', 'warned')
           ) AS high_cost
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

DAILY_SUMMARY = text("""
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
""")

CATEGORIES_SUMMARY = text("""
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
""")

SAVED_VS_CHARGED = text("""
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
""")


def watch_list(service_id=None):
    return db.session.execute(WATCH_LIST, {"service_id": service_id}).mappings().all()


def queue_position(trial_id):
    """Return (position, in_line) for an active or warned trial, else (None, None)."""
    row = db.session.execute(POSITION, {"trial_id": trial_id}).first()
    return (row.position, row.in_line) if row else (None, None)


def daily_summary():
    return db.session.execute(DAILY_SUMMARY).mappings().all()


def categories_summary():
    return db.session.execute(CATEGORIES_SUMMARY).mappings().all()


def saved_vs_charged():
    return db.session.execute(SAVED_VS_CHARGED).mappings().all()

def warn_next(service_id):
    """Warn the soonest-ending active trial in a category.
    Two watchdogs pressing it at the same moment never get the same trial.
    """
    stmt = (
        db.select(Trial)
        .filter_by(service_id=service_id, status="active")
        .order_by(Trial.end_date, Trial.id)
        .limit(1)
        .with_for_update(skip_locked=True)
    )
    t = db.session.scalars(stmt).first()
    if t is None:
        return None
    t.status = "warned"
    db.session.commit()
    return t