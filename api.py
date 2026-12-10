"""JSON REST API for Expect The Unexpected (/api/v1)."""
from flask import Blueprint, current_app, request
from sqlalchemy import func
from werkzeug.exceptions import HTTPException

from models import Service, Trial, db
from queries import queue_position

api = Blueprint("api", __name__, url_prefix="/api/v1")

STATUSES = {"active", "warned", "canceled", "charged"}


def problem(status, title, errors=None):
    """Return every API error in one consistent JSON shape."""
    body = {"title": title, "status": status}
    if errors:
        body["errors"] = errors
    return body, status


@api.errorhandler(HTTPException)
def http_error(e):
    return problem(e.code, e.name)


@api.app_errorhandler(404)
@api.app_errorhandler(405)
def routing_error(e):
    # Wrong URLs or methods never reach the blueprint, so catch them app-wide
    # and answer in JSON only for /api/v1 paths. HTML pages stay normal HTML.
    if request.path.startswith(api.url_prefix):
        return problem(e.code, e.name)
    return e


@api.errorhandler(Exception)
def server_error(e):
    db.session.rollback()
    current_app.logger.exception(e)
    return problem(500, "Something went wrong.")


def service_json(s):
    return {
        "id": s.id,
        "name": s.name,
        "active": s.active,
    }


def trial_json(t):
    position, in_line = queue_position(t.id)
    return {
        "id": t.id,
        "app_name": t.app_name,
        "email": t.user.email,
        "service_id": t.service_id,
        "service": t.service.name,
        "price": float(t.price),
        "payment_method": t.payment_method,
        "end_date": t.end_date.isoformat(),
        "status": t.status,
        "position": position,
        "in_line": in_line,
        "created_at": t.created_at.isoformat(),
    }


# ---------------------------------------------------------------------------
# Read endpoints
# ---------------------------------------------------------------------------
@api.get("/services")
def list_services():
    stmt = db.select(Service).filter_by(active=True).order_by(Service.name)
    return [service_json(s) for s in db.session.scalars(stmt)]


@api.get("/trials")
def list_trials():
    status = request.args.get("status", "active")
    if status not in STATUSES:
        return problem(400, f"Unknown status '{status}'.")

    limit = min(max(request.args.get("limit", 20, type=int), 1), 100)
    offset = max(request.args.get("offset", 0, type=int), 0)

    base = db.select(Trial).filter_by(status=status)
    service_id = request.args.get("service_id", type=int)
    if service_id:
        base = base.filter_by(service_id=service_id)

    total = db.session.scalar(db.select(func.count()).select_from(base.subquery()))
    items = db.session.scalars(
        base.order_by(Trial.end_date, Trial.id).limit(limit).offset(offset)
    ).all()

    return {
        "items": [trial_json(t) for t in items],
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@api.get("/trials/<int:trial_id>")
def get_trial(trial_id):
    return trial_json(db.get_or_404(Trial, trial_id))