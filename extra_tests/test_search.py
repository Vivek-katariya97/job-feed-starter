"""My tests for search() and the /jobs endpoint. The provided tests/ are untouched."""
import pytest

from jobfeed.feed import is_fresher, load, search

JOBS = [
    {"id": "A1", "title": "Data Analyst", "company": "Acme", "city": "PUNE", "experience": "0-2 yrs", "posted_on": "2026-11-10", "url": "u1"},
    {"id": "A2", "title": "DATA ANALYST", "company": "Acme", "city": "pune", "experience": "0-2 yrs", "posted_on": "2026-11-10", "url": "u1?utm_source=feed"},
    {"id": "B1", "title": "Senior Analyst", "company": "Beta", "city": "bangalore", "experience": "5+ years", "posted_on": "2026-11-20", "url": "u2"},
    {"id": "C1", "title": "Marketing Intern", "company": "Gamma", "city": "Pune", "experience": "Internship", "posted_on": "2026-11-25", "url": "u3"},
    {"id": "D1", "title": "Frontend Developer", "company": "Delta", "city": "Bengaluru", "experience": "Fresher", "posted_on": "2026-11-25", "url": "u4"},
    {"id": "E1", "title": "Backend Engineer", "company": "Eps", "city": "Gurgaon", "experience": "1-3 years", "posted_on": "2026-11-01", "url": "u5"},
]


def ids(rows):
    return [r["id"] for r in rows]


def test_no_filters_returns_deduped_freshers_newest_first():
    # A2 is a case-variant duplicate of A1; B1 needs 5 yrs. C1/D1 tie on date -> id order.
    assert ids(search(JOBS)) == ["C1", "D1", "A1", "E1"]


def test_city_only_is_alias_aware_and_normalizes_output():
    rows = search(JOBS, city="Bengaluru")
    assert ids(rows) == ["D1"]
    assert ids(search(JOBS, city="Pune")) == ["C1", "A1"]
    assert {r["city"] for r in search(JOBS)} == {"Pune", "Bengaluru", "Gurugram"}


def test_q_only_substring_on_title():
    assert ids(search(JOBS, role_contains="analyst")) == ["A1"]
    assert ids(search(JOBS, role_contains="eng")) == ["E1"]


def test_city_and_q_together():
    assert ids(search(JOBS, city="pune", role_contains="intern")) == ["C1"]
    assert search(JOBS, city="Pune", role_contains="frontend") == []


def test_fresher_only_false_includes_experienced():
    assert ids(search(JOBS, fresher_only=False)) == ["C1", "D1", "B1", "A1", "E1"]
    assert ids(search(JOBS, role_contains="analyst", fresher_only=False)) == ["B1", "A1"]


@pytest.mark.parametrize("city", ["pune", "PUNE", " Pune ", "pUnE"])
@pytest.mark.parametrize("q", ["ANALYST", "analyst", "Data  Analyst"])
def test_case_insensitive(city, q):
    assert ids(search(JOBS, city=city, role_contains=q)) == ["A1"]


def test_blank_filters_mean_no_filter_and_unknown_city_is_empty():
    assert search(JOBS, city="", role_contains="  ") == search(JOBS)
    assert search(JOBS, city="Atlantis") == []


def test_does_not_mutate_input_and_is_deterministic():
    before = [dict(j) for j in JOBS]
    first = search(JOBS)
    assert search(list(reversed(JOBS)))[0]["id"] == first[0]["id"]
    assert JOBS == before


def test_real_data_sorted_and_all_fresher():
    rows = search(load("data/jobs.json"))
    assert rows and all(is_fresher(r) for r in rows)
    keys = [(r["posted_on"], r["id"]) for r in rows]
    assert [k[0] for k in keys] == sorted((k[0] for k in keys), reverse=True)


def test_http_endpoint():
    from app import create_app
    client = create_app(JOBS).test_client()
    r = client.get("/jobs?city=Pune&q=analyst")
    assert r.status_code == 200 and ids(r.get_json()) == ["A1"]
    assert ids(client.get("/jobs").get_json()) == ["C1", "D1", "A1", "E1"]
    assert "B1" in ids(client.get("/jobs?fresher_only=false").get_json())
    assert client.get("/healthz").get_json() == {"status": "ok"}
