# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed,
and `search()` filters it by city and role. `app.py` serves it as an API plus a mobile-first page.

## Run locally

```bash
pip install -r requirements.txt
pytest -q          # 11 tests
python app.py      # http://localhost:5000
```

## API

| Endpoint | Returns |
|---|---|
| `GET /jobs?city=Pune&q=analyst` | JSON list of fresher posts, newest first. `city` accepts aliases (`Bangalore`), `q` matches the title (case-insensitive). Add `fresher_only=false` to include experienced posts. |
| `GET /cities` | Cities in the fresher feed (used by the filter). |
| `GET /` | The frontend page (`public/index.html`). |

## Deploy

**Vercel (no config):** Add New -> Project -> import this repo -> Deploy. Vercel detects Flask from `requirements.txt`,
runs `app.py` as one function (`/jobs`, `/cities`) and serves `public/index.html` from its CDN at `/`.

**Render (alternative):** New Web Service -> connect this repo -> Build `pip install -r requirements.txt` -> Start `gunicorn app:app`.

Either way, the same URL serves the page and the API.

See `ISSUE.md` for the task and `NOTES.md` for what changed.
