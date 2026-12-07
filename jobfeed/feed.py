"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def normalize_city(city):
    c = " ".join(city.split())
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city, ignoring case and city aliases)."""
    seen, out = set(), []
    for j in jobs:
        k = (" ".join(j["company"].split()).casefold(),
             " ".join(j["title"].split()).casefold(),
             normalize_city(j["city"]).casefold())
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]

def _blank(s):
    return s is None or not str(s).strip()

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Clean, filter and sort jobs, newest first (ties broken by id).

    city: case-insensitive, alias-aware ("bangalore" finds Bengaluru). None/blank = any.
    role_contains: case-insensitive substring of the title. None/blank = any.
    fresher_only: keep only posts where is_fresher() is true.
    """
    rows = [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)
            if not fresher_only or is_fresher(j)]
    if not _blank(city):
        want = normalize_city(city).casefold()
        rows = [j for j in rows if j["city"].casefold() == want]
    if not _blank(role_contains):
        needle = " ".join(role_contains.split()).casefold()
        rows = [j for j in rows if needle in j["title"].casefold()]
    rows.sort(key=lambda j: j["id"])
    rows.sort(key=lambda j: j["posted_on"], reverse=True)
    return rows
