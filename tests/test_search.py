"""Extra tests for the edge cases in data/jobs.json and the /jobs API (the original tests are untouched)."""
from jobfeed.feed import load, normalize_city, min_years, is_fresher, dedupe, fresher_feed, search

JOBS = load()


def test_more_city_aliases():
    assert normalize_city("  Gurgaon ") == "Gurugram"
    assert normalize_city("DELHI") == "New Delhi"
    assert normalize_city("new   delhi") == "New Delhi"
    assert normalize_city("Remote") == "Remote"


def test_experience_wordings():
    assert min_years("Freshers welcome") == 0
    assert min_years("0 to 1 year") == 0
    assert min_years("2+ years") == 2
    assert min_years("") is None
    assert not is_fresher({"experience": "2+ years"})
    assert is_fresher({"experience": "1-3 years"})


def test_dedupe_keeps_first_and_matches_city_spellings():
    a = {"company": "Acme", "title": "Analyst", "city": "Bangalore", "url": "https://x/1"}
    b = {"company": "acme ", "title": "ANALYST", "city": "Bengaluru", "url": "https://x/2"}
    assert dedupe([a, b]) == [a]


def test_senior_twin_does_not_hide_fresher_post():
    senior = {"company": "Acme", "title": "Analyst", "city": "Pune", "experience": "3-5 years", "url": "https://x/1"}
    fresher = {"company": "Acme", "title": "Analyst", "city": "Pune", "experience": "Fresher", "url": "https://x/2"}
    assert [j["url"] for j in fresher_feed([senior, fresher])] == ["https://x/2"]


def test_real_data_has_no_duplicates_or_raw_cities_left():
    feed = fresher_feed(JOBS)
    keys = [(j["company"].lower(), j["title"].lower(), j["city"]) for j in feed]
    assert len(keys) == len(set(keys))
    assert {j["city"] for j in feed} <= {"Pune", "Bengaluru", "Mumbai", "Gurugram", "Hyderabad", "Remote", "New Delhi"}
    assert all(is_fresher(j) for j in feed)


def test_search_filters_and_sorts_newest_first():
    res = search(JOBS, city="pune", role_contains="ANALYST")
    assert res and all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in res)
    dates = [j["posted_on"] for j in res]
    assert dates == sorted(dates, reverse=True)


def test_search_city_alias_and_defaults():
    assert search(JOBS, city="Bangalore") == search(JOBS, city="Bengaluru")
    assert len(search(JOBS)) == len(fresher_feed(JOBS))
    assert len(search(JOBS, fresher_only=False)) > len(search(JOBS))
    assert search(JOBS, city="  ", role_contains="") == search(JOBS)
    assert search(JOBS, city="Atlantis") == []


def test_jobs_endpoint():
    from app import app
    client = app.test_client()
    res = client.get("/jobs?city=Pune&q=analyst")
    assert res.status_code == 200
    assert res.get_json() == search(JOBS, city="Pune", role_contains="analyst")
    assert len(client.get("/jobs?fresher_only=false").get_json()) > len(client.get("/jobs").get_json())
    assert "Pune" in client.get("/cities").get_json()
