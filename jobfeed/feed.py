"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, os, re
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

# data/jobs.json next to the package, so load() works from any working directory.
DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "jobs.json")

def load(path=DATA_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def normalize_city(city):
    c = " ".join(str(city or "").split())  # trim and collapse inner spaces
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = str(experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def _clean_url(url):
    """Drop tracking params (utm_*, etc.) so the same post's links compare equal."""
    parts = urlsplit(str(url or "").strip())
    query = [(k, v) for k, v in parse_qsl(parts.query) if not k.lower().startswith("utm_")]
    return urlunsplit((parts.scheme, parts.netloc.lower(), parts.path.rstrip("/"), urlencode(query), ""))

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city, or the same link).

    Case, extra spaces, city spellings and tracking params are ignored. The first copy wins.
    """
    seen, out = set(), []
    for j in jobs:
        k = (" ".join(j["company"].lower().split()),
             " ".join(j["title"].lower().split()),
             normalize_city(j["city"]))
        u = _clean_url(j.get("url"))
        if k in seen or (u and u in seen):
            continue
        seen.add(k)
        if u:
            seen.add(u)
        out.append(j)
    return out

def fresher_feed(jobs):
    # Filter first, then dedupe: otherwise a senior post with the same company/title/city
    # listed earlier "wins" and hides the fresher one (12 posts in data/jobs.json).
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe([j for j in jobs if is_fresher(j)])]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter the cleaned feed by city and a title substring (both case-insensitive), newest first."""
    if fresher_only:
        results = fresher_feed(jobs)
    else:
        results = [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]
    if city and str(city).strip():
        want = normalize_city(city).lower()
        results = [j for j in results if j["city"].lower() == want]
    if role_contains and str(role_contains).strip():
        needle = " ".join(str(role_contains).lower().split())
        results = [j for j in results if needle in " ".join(j["title"].lower().split())]
    return sorted(results, key=lambda j: j.get("posted_on") or "", reverse=True)
