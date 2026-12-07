# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed,
and `app.py` serves it over HTTP. See `ISSUE.md` for the task and `NOTES.md` for what changed.

## Setup & tests
```bash
python -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m pytest -q                # provided tests/ + extra_tests/
```

## Run the API locally
```bash
python app.py                      # dev server on http://127.0.0.1:8000  (PORT env var to change)
# or, on Linux/macOS:  gunicorn -b 0.0.0.0:8000 app:app
curl "http://127.0.0.1:8000/jobs?city=Pune&q=analyst"
```
`GET /jobs` params: `city` (case-insensitive, aliases like `bangalore` work), `q` (case-insensitive title substring),
`fresher_only` (default `true`; `false` includes experienced posts). Returns a JSON list, newest `posted_on` first.
`GET /healthz` → `{"status": "ok"}`.

## Docker
```bash
docker build -t job-feed-api .
docker run --rm -p 8000:8000 job-feed-api
```

## Deploy to Render
Push this repo to GitHub, then in Render: **New → Blueprint → pick the repo** (it reads `render.yaml`, builds the
Dockerfile, health-checks `/healthz`). The service URL is `https://job-feed-api-<id>.onrender.com/jobs`.
