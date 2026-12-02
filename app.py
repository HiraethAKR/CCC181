from datetime import date
from flask import Flask, abort, flash, redirect, render_template, request, url_for

app = Flask(__name__)
app.secret_key = "dev-only-change-me"  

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


@app.route("/add")
def add_form():
    return render_template("add.html")


@app.route("/dashboard")
def dashboard():
    return render_template("base.html")