import os
from datetime import date
from decimal import Decimal, InvalidOperation

from dotenv import load_dotenv
from flask import Flask, abort, flash, redirect, render_template, request, url_for
from flask_migrate import Migrate
from sqlalchemy.exc import IntegrityError

from models import Service, Trial, User, db

load_dotenv()

app = Flask(__name__)
app.secret_key = "dev-only-change-me"  # Week 11 moves this into an environment variable
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ["DATABASE_URL"]
app.config["SQLALCHEMY_ECHO"] = os.environ.get("SQLALCHEMY_ECHO") == "1"

db.init_app(app)
migrate = Migrate(app, db)

PAYMENT_METHODS = [
    ("gcash", "GCash"),
    ("maya", "Maya"),
    ("card", "Debit or credit card"),
    ("other", "Other"),
]


@app.cli.command("seed")
def seed():
    """Add the starting categories if they are not there yet."""
    starting = [
        "Design & Productivity",
        "Streaming & Entertainment",
        "Reading & Bible Apps",
        "Mobile Games",
    ]
    for name in starting:
        exists = db.session.scalar(db.select(Service).filter_by(name=name))
        if exists is None:
            db.session.add(Service(name=name))
    db.session.commit()
    print("Categories are ready.")


def days_until(end_date_str):
    """Return number of days remaining until a trial's end_date."""
    target = date.fromisoformat(end_date_str)
    return (target - date.today()).days


def all_services():
    return db.session.scalars(db.select(Service).order_by(Service.name)).all()


@app.route("/")
def index():
    return render_template("index.html")


# ---------------------------------------------------------------------------
# Part 7: Create. Log a trial in PostgreSQL.
# ---------------------------------------------------------------------------
@app.get("/add")
def add_form():
    return render_template("add.html", services=all_services(),
                           payment_methods=PAYMENT_METHODS, form={}, errors={})


@app.post("/add")
def add_trial():
    form = request.form
    app_name = form.get("app_name", "").strip()
    account_email = form.get("account_email", "").strip().lower()
    service_id = form.get("service_id", type=int)
    payment_method = form.get("payment_method", "")
    price_raw = form.get("price", "").strip()
    end_date = form.get("end_date", "").strip()

    service = db.session.get(Service, service_id) if service_id else None

    errors = {}
    if not app_name or len(app_name) > 80:
        errors["app_name"] = "Enter the app or service name (up to 80 characters)."
    if ("@" not in account_email or "." not in account_email.split("@")[-1]
            or len(account_email) > 120):
        errors["account_email"] = "Enter the valid email address tied to this trial."
    if service is None:
        errors["service_id"] = "Choose a category."
    if payment_method not in [value for value, _ in PAYMENT_METHODS]:
        errors["payment_method"] = "Choose how this trial will be paid."

    price = None
    try:
        price = Decimal(price_raw)
        if not price.is_finite() or price <= 0 or price >= 10**8:
            errors["price"] = "Enter an amount in pesos greater than 0."
        elif price.as_tuple().exponent < -2:
            errors["price"] = "Use at most 2 decimal places, like 299.99."
    except InvalidOperation:
        errors["price"] = "Enter a valid amount in pesos, like 299.99."

    parsed_date = None
    if not end_date:
        errors["end_date"] = "Pick the date when the free trial ends."
    else:
        try:
            parsed_date = date.fromisoformat(end_date)
            if parsed_date < date.today():
                errors["end_date"] = "End date cannot be in the past."
        except ValueError:
            errors["end_date"] = "Enter a valid date (YYYY-MM-DD)."

    if errors:
        flash("Please fix the highlighted fields.", "danger")
        return render_template("add.html", services=all_services(),
                               payment_methods=PAYMENT_METHODS,
                               form=form, errors=errors), 400

    user = db.session.scalar(db.select(User).filter_by(email=account_email))
    if user is None:
        user = User(email=account_email)
    trial = Trial(user=user, service=service, app_name=app_name, price=price,
                  payment_method=payment_method, end_date=parsed_date)
    db.session.add(trial)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        flash("You already logged this trial (same email, app and end date).", "danger")
        return render_template("add.html", services=all_services(),
                               payment_methods=PAYMENT_METHODS,
                               form=form, errors={}), 409

    flash(f"Trial logged. Watching {app_name} as Trial #{trial.id}.", "success")
    return redirect(url_for("trial_watch", trial_id=trial.id))


# ---------------------------------------------------------------------------
# OLD WEEK 3 ROUTES. They still use the deleted SERVICES and TRIALS lists, so
# they will error until Part 8 (read) and Part 9 (update and delete) replace them.
# ---------------------------------------------------------------------------
@app.get("/dashboard")
def dashboard():
    service_id = request.args.get("service_id", type=int)
    queue = [t for t in TRIALS if t["status"] in ("active", "warned")]
    if service_id:
        queue = [t for t in queue if t["service_id"] == service_id]

    # Sort by soonest end_date first (Bea's persona rule)
    queue.sort(key=lambda t: (t["end_date"], t["number"]))

    names = {s["id"]: s["name"] for s in SERVICES}
    total_at_risk = sum(t["price"] for t in queue)
    total_saved = sum(t["price"] for t in TRIALS if t["status"] == "canceled")
    next_active = next((t for t in queue if t["status"] == "active"), None)

    return render_template(
        "dashboard.html",
        queue=queue,
        services=SERVICES,
        names=names,
        selected=service_id,
        total_at_risk=total_at_risk,
        total_saved=total_saved,
        next_active=next_active,
        days_until=days_until,
    )


@app.post("/dashboard/trials/<int:trial_id>/<action>")
def dashboard_action(trial_id, action):
    new_status = {
        "warn": "warned",
        "cancel": "canceled",
        "charged": "charged",
    }.get(action)
    t = next((t for t in TRIALS if t["number"] == trial_id), None)
    if t is None or new_status is None:
        abort(404)
    t["status"] = new_status
    flash(f"Trial #{trial_id} ({t['app_name']}) marked {new_status}.", "info")
    return redirect(url_for("dashboard"))


@app.get("/trial/<int:trial_id>")
def trial_watch(trial_id):
    t = next((t for t in TRIALS if t["number"] == trial_id), None)
    if t is None:
        abort(404)
    ahead = [
        x for x in TRIALS
        if x["status"] in ("active", "warned")
        and x["number"] != t["number"]
        and (x["end_date"], x["number"]) < (t["end_date"], t["number"])
    ]
    service = next(s for s in SERVICES if s["id"] == t["service_id"])
    days_left = days_until(t["end_date"])
    return render_template(
        "trial.html",
        trial=t,
        service=service,
        ahead=len(ahead),
        days_left=days_left,
    )


@app.post("/trial/<int:trial_id>/cancel")
def cancel_trial(trial_id):
    t = next((t for t in TRIALS if t["number"] == trial_id), None)
    if t is None:
        abort(404)
    t["status"] = "canceled"
    flash(f"Trial #{trial_id} ({t['app_name']}) marked as canceled.", "success")
    return redirect(url_for("index"))


@app.get("/trial/<int:trial_id>/status.json")
def trial_status(trial_id):
    t = next((t for t in TRIALS if t["number"] == trial_id), None)
    if t is None:
        abort(404)
    ahead = sum(
        1 for x in TRIALS
        if x["status"] in ("active", "warned")
        and x["number"] != t["number"]
        and (x["end_date"], x["number"]) < (t["end_date"], t["number"])
    )
    return {"status": t["status"], "ahead": ahead}