# Notes
**What broke:** `min_years` read the *last* number ("0-2 yrs" → 2), so "0-2"/"1-3" fresher posts were dropped; `normalize_city` looked up aliases case-sensitively ("Bangalore" missed); `dedupe` keyed on raw strings, so "DATA ANALYST"/"pune" duplicates survived.
**Changed (feed.py):** `min_years` takes the smallest number; `normalize_city` collapses whitespace and matches aliases case-insensitively; `dedupe` keys on casefolded company/title + normalized city (so "bangalore" = "Bengaluru"); `load` reads UTF-8. No signatures changed, `tests/` untouched.
**Added:** `search()` reuses the repo's own cleaning (`dedupe`, `normalize_city`, `is_fresher`); city match is alias-aware, `q` is a case-insensitive title substring, blank = no filter; sorted newest `posted_on` first, `id` as tie-break.
**API:** Flask `app.py` → `GET /jobs?city=&q=&fresher_only=` (+ `/healthz`); gunicorn + Dockerfile + `render.yaml`. 21 own tests in `extra_tests/` (kept outside `tests/`).
**Threw away:** FastAPI (more deps for one endpoint); deduping by URL with utm params stripped (company+title+city already catches those dupes); a response envelope `{count, jobs}` (ISSUE asks for plain JSON list); the frontend track (backend track chosen).
**Data quirks left as-is:** some "Senior" titles are tagged "Fresher" — the repo defines fresher by experience text, so I didn't second-guess it.
