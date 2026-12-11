"""JSON REST API for Expect The Unexpected (/api/v1)."""
from datetime import date
from decimal import Decimal, InvalidOperation

from flask import Blueprint, current_app, request, url_for
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from werkzeug.exceptions import HTTPException

from models import Service, Trial, User, db
from queries import queue_position, warn_next

api = Blueprint("api", __name__, url_prefix="/api/v1")

STATUSES = {"active", "warned", "canceled", "charged"}
PAYMENT_METHODS = {"gcash", "maya", "card", "other"}
NEXT_STATUS = {
    "active": {"warned", "canceled", "charged"},
    "warned": {"canceled", "charged"},
}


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


def validate_trial(data):
    """Validate POST /api/v1/trials payload. Returns (cleaned_dict, errors_dict)."""
    errors = {}
    cleaned = {}

    app_name = data.get("app_name")
    if not isinstance(app_name, str) or not app_name.strip() or len(app_name.strip()) > 80:
        errors["app_name"] = "Required, up to 80 characters."
    else:
        cleaned["app_name"] = app_name.strip()

    email = data.get("email")
    if (
        not isinstance(email, str)
        or "@" not in email.strip()
        or "." not in email.strip().split("@")[-1]
        or len(email.strip()) > 120
    ):
        errors["email"] = "Enter a valid email address (up to 120 characters)."
    else:
        cleaned["email"] = email.strip().lower()

    sid = data.get("service_id")
    if not isinstance(sid, int) or isinstance(sid, bool):
        errors["service_id"] = "Required integer."
    else:
        s = db.session.get(Service, sid)
        if s is None or not s.active:
            errors["service_id"] = "No active category with that id."
        else:
            cleaned["service"] = s

    pm = data.get("payment_method")
    if not isinstance(pm, str) or pm not in PAYMENT_METHODS:
        errors["payment_method"] = f"Must be one of {sorted(PAYMENT_METHODS)}."
    else:
        cleaned["payment_method"] = pm

    price_raw = data.get("price")
    if price_raw is None or isinstance(price_raw, bool):
        errors["price"] = "Enter an amount greater than 0."
    else:
        try:
            price = Decimal(str(price_raw))
            if not price.is_finite() or price <= 0 or price >= 10**8:
                errors["price"] = "Enter an amount greater than 0."
            elif price.as_tuple().exponent < -2:
                errors["price"] = "Use at most 2 decimal places, like 299.99."
            else:
                cleaned["price"] = price
        except InvalidOperation:
            errors["price"] = "Enter a valid amount in pesos, like 299.99."

    end_raw = data.get("end_date")
    if not isinstance(end_raw, str) or not end_raw.strip():
        errors["end_date"] = "Required date in YYYY-MM-DD format."
    else:
        try:
            parsed_date = date.fromisoformat(end_raw.strip())
            if parsed_date < date.today():
                errors["end_date"] = "End date cannot be in the past."
            else:
                cleaned["end_date"] = parsed_date
        except ValueError:
            errors["end_date"] = "Enter a valid date (YYYY-MM-DD)."

    return cleaned, errors


# ---------------------------------------------------------------------------
# Categories (services) — setting's own resource (FR-12)
# ---------------------------------------------------------------------------
@api.get("/services")
def list_services():
    stmt = db.select(Service).filter_by(active=True).order_by(Service.name)
    return [service_json(s) for s in db.session.scalars(stmt)]


@api.post("/services")
def create_service():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return problem(400, "Body must be a JSON object.")

    name = data.get("name")
    if not isinstance(name, str) or not name.strip() or len(name.strip()) > 60:
        return problem(422, "Invalid category.", {"name": "Required, up to 60 characters."})

    s = Service(name=name.strip())
    db.session.add(s)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return problem(409, f'A category named "{s.name}" already exists.')

    return service_json(s), 201, {"Location": url_for("api.list_services")}


@api.patch("/services/<int:service_id>")
def update_service(service_id):
    s = db.get_or_404(Service, service_id)
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return problem(400, "Body must be a JSON object.")

    if "name" not in data and "active" not in data:
        return problem(422, "Invalid change.", {"body": "Provide 'name' or 'active'."})

    errors = {}
    if "name" in data:
        name = data["name"]
        if not isinstance(name, str) or not name.strip() or len(name.strip()) > 60:
            errors["name"] = "Must be a non-empty string up to 60 characters."
    if "active" in data and not isinstance(data["active"], bool):
        errors["active"] = "Must be a boolean (true or false)."

    if errors:
        return problem(422, "Invalid change.", errors)

    if "name" in data:
        s.name = data["name"].strip()
    if "active" in data:
        s.active = data["active"]

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return problem(409, f'A category named "{s.name}" already exists.')

    return service_json(s)


@api.post("/services/<int:service_id>/warn-next")
def api_warn_next(service_id):
    db.get_or_404(Service, service_id)
    t = warn_next(service_id)
    if t is None:
        return problem(409, "No active trials left to warn in this category.")
    return trial_json(t)


# ---------------------------------------------------------------------------
# Trials CRUD + status transitions
# ---------------------------------------------------------------------------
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


@api.post("/trials")
def create_trial():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return problem(400, "Body must be a JSON object.")

    cleaned, errors = validate_trial(data)
    if errors:
        return problem(422, "Invalid trial.", errors)

    user = db.session.scalar(db.select(User).filter_by(email=cleaned["email"]))
    if user is None:
        user = User(email=cleaned["email"])

    t = Trial(
        user=user,
        service=cleaned["service"],
        app_name=cleaned["app_name"],
        price=cleaned["price"],
        payment_method=cleaned["payment_method"],
        end_date=cleaned["end_date"],
    )
    db.session.add(t)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return problem(409, "You already logged this trial (same email, app and end date).")

    return trial_json(t), 201, {"Location": url_for("api.get_trial", trial_id=t.id)}


@api.get("/trials/<int:trial_id>")
def get_trial(trial_id):
    return trial_json(db.get_or_404(Trial, trial_id))


@api.patch("/trials/<int:trial_id>")
def update_trial(trial_id):
    t = db.get_or_404(Trial, trial_id)
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return problem(400, "Body must be a JSON object.")
    if "status" not in data:
        return problem(422, "Invalid change.", {"status": "Required."})

    new = data["status"]
    if not isinstance(new, str) or new not in STATUSES:
        return problem(422, "Invalid change.", {"status": f"Must be one of {sorted(STATUSES)}."})
    if new not in NEXT_STATUS.get(t.status, set()):
        return problem(409, f"Cannot go from {t.status} to {new}.")

    t.status = new
    db.session.commit()
    return trial_json(t)


@api.delete("/trials/<int:trial_id>")
def delete_trial(trial_id):
    t = db.get_or_404(Trial, trial_id)
    if t.status not in ("active", "warned"):
        return problem(409, f"Trial #{t.id} is {t.status}, so it stays on record.")
    db.session.delete(t)
    db.session.commit()
    return "", 204