# NOTES

- **What broke:** `normalize_city` looked up aliases case-sensitively ("Bangalore" missed); `min_years` took the *last* number ("0-2 yrs" -> 2); `dedupe` compared raw strings, so "pune"/"DATA ANALYST"/`?utm_source=` copies survived.
- **Changed:** alias lookup on lowercased, whitespace-collapsed city; `min_years` uses `min()`; dedupe key = lowercased company + title + *normalized* city, and posts with the same link (minus `utm_*`) also count as one. First copy wins.
- **Also fixed (not in tests):** `fresher_feed` deduped *before* filtering, so a senior post with the same company/title/city hid the fresher one: 12 fresher posts were lost. Now it filters first (164 -> 176 posts).
- **Added:** `search(jobs, city, role_contains, fresher_only)`: case-insensitive, city aliases work ("Bangalore" = "Bengaluru"), newest first. Flask app: `GET /jobs?city=Pune&q=analyst`, `GET /cities`, and `/` serves a mobile-first page (city filter + debounced search) that calls the API.
- **Tests:** original 3 untouched and passing; `tests/test_search.py` adds 8 more (edge wordings, real-data checks, search, API).
- **Threw away:** a separate static frontend reading `jobs.json` directly: it would duplicate the cleaning logic in JS, so the page uses the API. Also skipped pagination (176 posts is small).
- **Judgement calls / limits:** "Navi Mumbai" -> "Mumbai" alias kept as given, though they are different cities. Same company+title+city with different experience is still treated as one post (per the docstring). Data has odd posts like "Senior Software Engineer, 0-1 years": I trust the experience field, not the title. "Remote" is treated as a city.
