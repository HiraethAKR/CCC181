# Expect The Unexpected

**Expect The Unexpected** is a web-based free-trial and subscription countdown tracker built for everyday digital users, college students juggling multiple email accounts, and less media-literate mobile users who want to stop surprise auto-debits on GCash, Maya, or linked cards before they happen. Instead of relying on buried post-deduction emails or cluttered calendars, users log active trials in seconds and monitor upcoming charge deadlines on one high-contrast watchdog dashboard.

## How to run

```bash
# create virtual environment (once)
python -m venv .venv

# activate (every new terminal)
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS/Linux

# install packages and start the server
pip install -r requirements.txt
flask --app app run --debug

## Documentation

- [Requirements](docs/requirements.md): what the app must do, with IDs and priorities