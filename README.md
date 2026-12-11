# Expect The Unexpected

**Expect The Unexpected** is a web-based free-trial and subscription countdown tracker built for everyday digital users, college students juggling multiple email accounts, and less media-literate mobile users who want to stop surprise auto-debits on GCash, Maya, or linked cards before they happen.

## How to run

```bash
# 1. Copy the environment file and set your local password
cp .env.example .env

# 2. Start PostgreSQL 17 in Docker
docker compose up -d

# 3. Create and activate a virtual environment
python -m venv .venv
source .venv/Scripts/activate    # Git Bash on Windows
# source .venv/bin/activate      # macOS/Linux

# 4. Install packages, run migrations, seed categories, and start Flask
pip install -r requirements.txt
flask --app app db upgrade
flask --app app seed
flask --app app run --debug
```

## Documentation

- [Requirements](docs/requirements.md) — functional and non-functional requirements with IDs and priorities
- [REST API Reference](docs/api.md) — `/api/v1` endpoints, request/response examples, and error format
- [Week 4 Report](docs/week4/report.md) — schema, migrations, validation, and persistence proof