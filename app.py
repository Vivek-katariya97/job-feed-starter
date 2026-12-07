"""HTTP API for the job feed.  GET /jobs?city=Pune&q=analyst

Run locally:   python app.py            (http://127.0.0.1:8000/jobs)
Production:    gunicorn -b 0.0.0.0:$PORT app:app
"""
import os
from pathlib import Path

from flask import Flask, jsonify, request

from jobfeed.feed import load, search

DATA_PATH = Path(__file__).resolve().parent / "data" / "jobs.json"
FALSY = {"0", "false", "no", "off"}


def create_app(jobs=None):
    app = Flask(__name__)
    app.json.sort_keys = False
    app.config["JOBS"] = jobs if jobs is not None else load(str(DATA_PATH))

    @app.get("/jobs")
    def jobs_endpoint():
        fresher_only = request.args.get("fresher_only", "true").strip().lower() not in FALSY
        return jsonify(search(app.config["JOBS"],
                              city=request.args.get("city"),
                              role_contains=request.args.get("q"),
                              fresher_only=fresher_only))

    @app.get("/healthz")
    def healthz():
        return {"status": "ok"}

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 8000)))
