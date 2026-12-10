import os
from datetime import date, timedelta, timezone
from decimal import Decimal, InvalidOperation

from dotenv import load_dotenv
from flask import Flask, abort, flash, redirect, render_template, request, url_for
from flask_migrate import Migrate
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from models import Service, Trial, User, db

from queries import (
    categories_summary,
    daily_summary,
    queue_position,
    saved_vs_charged,
    warn_next as warn_next_trial,
    watch_list,
)

from api import api

load_dotenv()

app = Flask(__name__)
app.secret_key = "dev-only-change-me"  # Week 11 moves this into an environment variable
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ["DATABASE_URL"]
app.config["SQLALCHEMY_ECHO"] = os.environ.get("SQLALCHEMY_ECHO") == "1"

db.init_app(app)
migrate = Migrate(app, db)
app.register_blueprint(api)

PAYMENT_METHODS = [
    ("gcash", "GCash"),
    ("maya", "Maya"),
    ("card", "Debit or credit card"),
    ("other", "Other"),
]

PH_TIME = timezone(timedelta(hours=8))  # Philippine time has no daylight saving


@app.cli.command("seed")
def seed():
    """Add the starting categories if they are not there yet."""
    starting = [
        "Design & Productivity",
        "Streaming & Entertainment",
        "Reading Apps",
        "Mobile Games",
    ]
    for name in starting:
        exists = db.session.scalar(db.select(Service).filter_by(name=name))
        if exists is None:
            db.session.add(Service(name=name))
    db.session.commit()
    print("Categories are ready.")


def days_until(end_date):
    """Return number of days remaining until a trial's end date."""
    return (end_date - date.today()).days


def all_services():
    return db.session.scalars(db.select(Service).order_by(Service.name)).all()

def active_services():
    stmt = db.select(Service).filter_by(active=True).order_by(Service.name)
    return db.session.scalars(stmt).all()

@app.template_filter("local")
def local_time(value):
    """Show a database time in Philippine time, e.g. Dec 07, 08:01 AM."""
    return value.astimezone(PH_TIME).strftime("%b %d, %I:%M %p") if value else ""


@app.route("/")
def index():
    return render_template("index.html")


# ---------------------------------------------------------------------------
# Create: log a trial
# ---------------------------------------------------------------------------
@app.get("/add")
def add_form():
    return render_template("add.html", services=active_services(),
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
    if service is None or not service.active:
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
        return render_template("add.html", services=active_services(),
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
        return render_template("add.html", services=active_services(),
                               payment_methods=PAYMENT_METHODS,
                               form=form, errors={}), 409

    flash(f"Trial logged. Watching {app_name} as Trial #{trial.id}.", "success")
    return redirect(url_for("trial_watch", trial_id=trial.id))


# ---------------------------------------------------------------------------
# Read: Trial Watch and the Watchdog Dashboard
# ---------------------------------------------------------------------------
@app.get("/dashboard")
def dashboard():
    service_id = request.args.get("service_id", type=int)
    queue = watch_list(service_id)

    total_at_risk = sum(t["price"] for t in queue)
    total_saved = db.session.scalar(
        db.select(func.coalesce(func.sum(Trial.price), 0))
        .where(Trial.status == "canceled"))

    return render_template(
        "dashboard.html",
        queue=queue,
        services=all_services(),
        selected=service_id,
        total_at_risk=total_at_risk,
        total_saved=total_saved,
        days_until=days_until,
    )
    
@app.get("/dashboard/reports")
def dashboard_reports():
    return render_template(
        "reports.html",
        days=daily_summary(),
        categories=categories_summary(),
        breakdown=saved_vs_charged(),
        payment_labels=dict(PAYMENT_METHODS),
    )

@app.get("/trial/<int:trial_id>")
def trial_watch(trial_id):
    t = db.get_or_404(Trial, trial_id)
    position, in_line = queue_position(t.id)
    return render_template("trial.html", trial=t, service=t.service,
                           position=position, in_line=in_line,
                           days_left=days_until(t.end_date))

@app.get("/trial/<int:trial_id>/status.json")
def trial_status(trial_id):
    t = db.get_or_404(Trial, trial_id)
    position, in_line = queue_position(t.id)
    return {"status": t.status, "position": position, "in_line": in_line}
    
# ---------------------------------------------------------------------------
# Update and delete. Every route that changes data is a POST.
# ---------------------------------------------------------------------------
@app.post("/dashboard/warn-next")
def warn_next():
    service_id = request.form.get("service_id", type=int)
    t = warn_next_trial(service_id) if service_id else None
    if t is None:
        flash("No active trials left to warn in that category.", "info")
    else:
        flash(f"Trial #{t.id} ({t.app_name}) marked warned.", "info")
    return redirect(url_for("dashboard", service_id=service_id))

@app.post("/dashboard/trials/<int:trial_id>/<action>")
def dashboard_action(trial_id, action):
    new_status = {
        "warn": "warned",
        "cancel": "canceled",
        "charged": "charged",
    }.get(action)
    if new_status is None:
        abort(404)
    t = db.get_or_404(Trial, trial_id)
    t.status = new_status
    db.session.commit()
    flash(f"Trial #{trial_id} ({t.app_name}) marked {new_status}.", "info")
    return redirect(url_for("dashboard"))


@app.post("/trial/<int:trial_id>/cancel")
def cancel_trial(trial_id):
    """Soft cancel: the row stays so it counts toward total saved."""
    t = db.get_or_404(Trial, trial_id)
    t.status = "canceled"
    db.session.commit()
    flash(f"Trial #{trial_id} ({t.app_name}) marked as canceled.", "success")
    return redirect(url_for("index"))


@app.post("/dashboard/trials/<int:trial_id>/delete")
def delete_trial(trial_id):
    """Hard delete: only for a trial that is still active or warned."""
    t = db.get_or_404(Trial, trial_id)
    if t.status not in ("active", "warned"):
        flash(f"Trial #{trial_id} is {t.status}, so it stays on record.", "danger")
        return redirect(url_for("dashboard"))
    db.session.delete(t)
    db.session.commit()
    flash(f"Trial #{trial_id} was deleted.", "warning")
    return redirect(url_for("dashboard"))

# ---------------------------------------------------------------------------
# Manage categories (FR-12)
# ---------------------------------------------------------------------------
@app.get("/dashboard/services")
def services_list():
    return render_template("services.html", services=all_services())


@app.post("/dashboard/services")
def service_create():
    name = request.form.get("name", "").strip()
    if not name or len(name) > 60:
        flash("Enter a category name (up to 60 characters).", "danger")
        return redirect(url_for("services_list"))
    db.session.add(Service(name=name))
    try:
        db.session.commit()
        flash(f'Category "{name}" added.', "success")
    except IntegrityError:
        db.session.rollback()
        flash(f'A category named "{name}" already exists.', "danger")
    return redirect(url_for("services_list"))


@app.post("/dashboard/services/<int:service_id>/edit")
def service_edit(service_id):
    s = db.get_or_404(Service, service_id)
    name = request.form.get("name", "").strip()
    if not name or len(name) > 60:
        flash("Enter a category name (up to 60 characters).", "danger")
        return redirect(url_for("services_list"))
    s.name = name
    s.active = request.form.get("active") == "on"
    try:
        db.session.commit()
        flash(f'Category "{s.name}" updated.', "success")
    except IntegrityError:
        db.session.rollback()
        flash(f'A category named "{name}" already exists.', "danger")
    return redirect(url_for("services_list"))


@app.post("/dashboard/services/<int:service_id>/delete")
def service_delete(service_id):
    s = db.get_or_404(Service, service_id)
    if s.trials:
        flash(
            f'"{s.name}" has trials, so it cannot be deleted. Switch it off instead.',
            "danger",
        )
        return redirect(url_for("services_list"))
    db.session.delete(s)
    db.session.commit()
    flash(f'Category "{s.name}" deleted.', "warning")
    return redirect(url_for("services_list"))