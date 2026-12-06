import os
from datetime import date

from dotenv import load_dotenv
from flask import Flask, abort, flash, redirect, render_template, request, url_for
from flask_migrate import Migrate

from models import Service, db

load_dotenv()

app = Flask(__name__)
app.secret_key = "dev-only-change-me"  # Week 11 moves this into an environment variable
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ["DATABASE_URL"]
app.config["SQLALCHEMY_ECHO"] = os.environ.get("SQLALCHEMY_ECHO") == "1"

db.init_app(app)
migrate = Migrate(app, db)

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

SERVICES = [
    {"id": 1, "name": "Design & Productivity"},
    {"id": 2, "name": "Streaming & Entertainment"},
    {"id": 3, "name": "Reading & Bible Apps"},
    {"id": 4, "name": "Mobile Games"},
]

# Each trial: number, app_name, account_email, price, end_date (YYYY-MM-DD), service_id, status
# status is one of: active, warned, canceled, charged
TRIALS = [
    {
        "number": 1,
        "app_name": "Canva Pro",
        "account_email": "bea.school@gmail.com",
        "price": 800,
        "end_date": "2026-12-04",
        "service_id": 1,
        "status": "active",
    },
    {
        "number": 2,
        "app_name": "Daily Bible Audio",
        "account_email": "mom.phone@gmail.com",
        "price": 299,
        "end_date": "2026-12-06",
        "service_id": 3,
        "status": "active",
    },
    {
        "number": 3,
        "app_name": "Spotify Premium",
        "account_email": "bea.personal@gmail.com",
        "price": 149,
        "end_date": "2026-12-15",
        "service_id": 2,
        "status": "active",
    },
]


def days_until(end_date_str):
    """Return number of days remaining until a trial's end_date."""
    target = date.fromisoformat(end_date_str)
    return (target - date.today()).days


@app.route("/")
def index():
    return render_template("index.html")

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

@app.get("/add")
def add_form():
    return render_template("add.html", services=SERVICES, form={}, errors={})


@app.post("/add")
def add_trial():
    form = request.form
    app_name = form.get("app_name", "").strip()
    account_email = form.get("account_email", "").strip().lower()
    service_id = form.get("service_id", type=int)
    price_raw = form.get("price", "").strip()
    end_date = form.get("end_date", "").strip()

    errors = {}
    if not app_name:
        errors["app_name"] = "Enter the app or service name."
    if "@" not in account_email or "." not in account_email.split("@")[-1]:
        errors["account_email"] = "Enter the valid email address tied to this trial."
    if service_id not in [s["id"] for s in SERVICES]:
        errors["service_id"] = "Choose a category."

    # Validate price (setting-specific field)
    price = None
    try:
        price = int(price_raw)
        if price <= 0:
            errors["price"] = "Enter a peso amount greater than 0."
    except ValueError:
        errors["price"] = "Enter a valid whole number amount in pesos."

    # Validate end date (setting-specific field)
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
        return render_template("add.html", services=SERVICES, form=form, errors=errors), 400

    number = TRIALS[-1]["number"] + 1 if TRIALS else 1
    TRIALS.append({
        "number": number,
        "app_name": app_name,
        "account_email": account_email,
        "price": price,
        "end_date": end_date,
        "service_id": service_id,
        "status": "active",
    })
    flash(f"Trial logged. Watching {app_name} as Trial #{number}.", "success")
    return redirect(url_for("trial_watch", trial_id=number))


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