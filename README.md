# Job Feed for Freshers: Beep Engineering Hiring Task (Full Stack)

A Python job feed that cleans 325 messy job posts into a fresher-only feed, serves it through a small search API,
and shows it on a mobile-first web page with a city filter and a search box.

- **GitHub:** https://github.com/apex-parzival/job-feed_beep
- **Live demo:** https://job-feed-beep.vercel.app/

---

## 1. Problem statement

Beep's task, *"Fix and extend the repo"*, comes with `job-feed-starter.zip`: a small Python job feed for a fictional
company (Pehla Kadam) with 325 fictional job posts in `data/jobs.json`.

1. Run the tests (`pytest -q`). **Three tests fail.** Fix the code so they pass **without changing the tests**. Read `ISSUE.md`.
2. Do a track (this is a full-stack role, so **both** are done here):
   - **Backend:** add `search(jobs, city=None, role_contains=None, fresher_only=True)` to `jobfeed/feed.py` and serve it as
     `GET /jobs?city=Pune&q=analyst`, returning JSON sorted newest first. Deploy it if possible.
   - **Frontend:** build one mobile-first page that shows the fresher feed with a city filter and a search box, and deploy it.
3. Write `NOTES.md`: what broke, what changed, what was thrown away (max 10 lines).
4. Push to a public GitHub repo and **keep the function names as they are**, because Beep runs hidden tests on the code.

`ISSUE.md` summarises the bug as: *freshers are missing from the feed*. "0-2 yrs" and "1-3 years" posts are judged on
the wrong number, and city and duplicate cleaning is case-sensitive.

---

## 2. Solution in one picture

```
data/jobs.json (325 raw posts)
        │  load()
        ▼
jobfeed/feed.py ── is_fresher() ─► dedupe() ─► normalize_city()  =  fresher_feed()  (176 posts)
        │                                                       │
        │                                     search(city, role_contains, fresher_only)  → newest first
        ▼
app.py (Flask) ── GET /jobs?city=&q=   GET /cities   GET /
        │
        ▼
public/index.html: mobile-first page, city chips + debounced search box, calls /jobs
```

The page uses the API rather than reading the JSON file itself, so the cleaning rules live in one place (Python) and the
page and the API always agree.

---

## 3. Tech stack

| Layer | Choice | Why |
|---|---|---|
| Core logic | Python 3 (standard library: `json`, `re`, `urllib.parse`) | The starter is Python; no extra dependencies needed |
| API | Flask 3 | Smallest framework that does the job; Vercel runs Flask with no config |
| Frontend | One HTML file: vanilla JavaScript + CSS | No build step, loads fast on phones, nothing to install |
| Tests | pytest + Flask test client | The original 3 tests plus 8 new ones |
| Hosting | Vercel (Render also works) | Serves the page from a CDN and the API as a serverless function from one repo |

---

## 4. Problems we were asked to solve

| # | Problem | Failing test |
|---|---|---|
| 1 | City aliases only matched lowercase: `"Bangalore"` and `"PUNE"` were not cleaned | `test_city_aliases_ignore_case` |
| 2 | Experience used the **last** number: `"0-2 yrs"` was read as 2 years, so real fresher posts were dropped | `test_min_years_takes_the_lowest_number` |
| 3 | Duplicates were compared as raw strings: `"DATA ANALYST"` / `"pune"` / `?utm_source=feed` copies survived | `test_dedupe_ignores_case_and_tracking_params` |
| 4 | Add `search()` and a `GET /jobs?city=&q=` endpoint, newest first | Backend track |
| 5 | Build and deploy a mobile-first page with a city filter and a search box | Frontend track |

## 5. Extra problems we found (not covered by the given tests)

| # | Problem found | Impact |
|---|---|---|
| A | `fresher_feed()` removed duplicates **before** keeping fresher posts. When a senior post with the same company, title and city came first, the fresher post was thrown away as its "duplicate". | **12 fresher jobs were hidden** (164 shown instead of 176): the real cause of "freshers are missing" |
| B | The data has more city spellings than the tests check: `Gurgaon`, `Delhi`, `Navi Mumbai`, `bangalore`, `PUNE`, plus stray spaces. | The city filter would show the same city twice |
| C | The same city written two ways (`Bangalore` vs `Bengaluru`) made a duplicate look like a different post. | Duplicates leaked through |
| D | 25 planted copies carry `?utm_source=feed` on the link and some have UPPERCASE titles. | Duplicates leaked through |
| E | `load()` used the relative path `data/jobs.json`, which only works when run from the repo folder. | Crashes on servers such as Vercel, or from another folder |
| F | `min_years()` crashed on an empty or missing experience value. | One bad record could break the whole feed |
| G | Data oddities: "Senior Software Engineer" asking for 0-1 years; `Navi Mumbai` mapped to `Mumbai`; `Remote` listed as a city. | Judgement calls, documented rather than silently "fixed" |

---

## 6. How each problem was solved

| Problem | Fix (in `jobfeed/feed.py` unless noted) |
|---|---|
| 1. City case | `normalize_city` trims and collapses spaces, then looks the alias up with `.lower()`; anything else gets `.title()`. |
| 2. Wrong number | `min_years` returns `min()` of the numbers found, not the last one. "Fresher" and "Intern" still mean 0. |
| 3. Duplicates | The dedupe key is lowercased company + lowercased title + **normalised** city. Posts with the same link (after removing `utm_*` parameters) also count as one. The first copy wins. |
| 4. Search + API | `search()` builds on `fresher_feed()` (or on all deduplicated posts when `fresher_only=False`), filters city through the same alias rules (`Bangalore` = `Bengaluru`), matches the title case-insensitively, and sorts by `posted_on`, newest first. `app.py` exposes it as `GET /jobs?city=Pune&q=analyst` (plus `fresher_only=false`) and `GET /cities`. |
| 5. Frontend | `public/index.html`: sticky header with a search box and one-tap city chips, and a card per job. The search waits 250 ms after typing stops and cancels outdated requests. Filters are kept in the page URL so a view can be shared. Text is inserted with `textContent` (never `innerHTML`) so job data can't inject markup. The full list of UI work is in [section 7](#7-ui-polish-and-improvements). |
| A. Hidden freshers | `fresher_feed` now **filters first, then dedupes** (164 → 176 posts). A test covers it. |
| B, C, D | Covered by the city and dedupe fixes above. A test checks that the real data has no duplicates and only clean city names. |
| E. Path | `load()` defaults to an absolute path next to the package and reads UTF-8. |
| F. Bad values | `min_years` and `normalize_city` treat `None` or empty input safely (`min_years` returns `None`, so the post is not a fresher post). |
| G. Oddities | Kept as given and written down: the experience field is trusted over the title; the given `Navi Mumbai → Mumbai` alias is kept; `Remote` stays as its own "city". |

**What was thrown away:** a separate static page that read `jobs.json` directly. It would have copied the cleaning rules
into JavaScript, so the page calls the API instead. Pagination was skipped because 176 posts is small.

---

## 7. UI polish and improvements

After the first working version, the page was redesigned twice and checked at phone size (375px) and desktop size
(1280px), in both themes, with no console errors. The second pass replaced a generic "AI template" look (purple accent,
glassy header, rainbow avatars, pill badges) with a calmer, editorial style.

| Area | What was improved |
|---|---|
| Visual style | Warm "paper and ink" palette: off-white paper with near-black ink in light mode, warm charcoal with parchment text in dark mode. One burnt-orange accent, used only for focus rings and search highlights. A serif title gives the page its own character. |
| Theme switcher | A **Device / Light / Dark** switch in the header. The choice is saved in the browser (`localStorage`) and applied before the page paints, so there is no flash of the wrong theme. "Device" follows the phone or computer setting live, and the browser bar colour changes with the theme. |
| Layout | Solid sticky header that keeps search and filters in reach while scrolling; the list and header line up at every width. Safe-area padding for phones with notches. |
| City filter | The dropdown became one-tap **city chips** that scroll sideways on phones and wrap on desktop. The selected chip is filled in ink and announced to screen readers (`aria-pressed`). |
| Search | Search icon, a clear (✕) button, `Esc` clears, `Enter` searches at once, and `/` jumps to the search box from anywhere (shown as a hint on desktop). Matching words are **highlighted** in job titles, built from text nodes so it stays injection-safe. |
| Job list | One clean panel with a divider between jobs. Each row has neutral company initials, title, company, a pin icon with the city, and a small coloured dot for experience (green for fresher, amber for internship). Dates read as "1 week ago". The whole row is one large tap target that opens the job in a new tab. |
| States | Quiet pulsing placeholder rows while loading. An empty state with a **Clear filters** button, and an error state with a **Retry** button. A summary line such as "**10** fresher jobs in Pune matching “engineer”". |
| Accessibility | Labelled controls, a descriptive label on every card link, visible focus rings, a 46px search box and 44px action buttons, and animations turned off for people who ask for reduced motion. |
| Polish | Page description for link previews, an inline favicon, and a footer noting that the company and jobs are fictional. |
| API speed | `/jobs` and `/cities` now send `Cache-Control: public, max-age=300`, so browsers and Vercel's CDN can reuse answers for 5 minutes. The data only changes on redeploy. |

---

## 8. API

| Endpoint | Returns |
|---|---|
| `GET /jobs?city=Pune&q=analyst` | JSON list of fresher posts, newest first. `city` accepts aliases (`Bangalore`), `q` matches the title (case-insensitive). |
| `GET /jobs?fresher_only=false` | The same, including experienced posts. |
| `GET /cities` | Cities in the fresher feed (fills the city chips). |
| `GET /` | The frontend page (`public/index.html`). |

Example item:

```json
{"id": "J001", "title": "Frontend Developer", "company": "Quanta AI", "city": "Bengaluru",
 "experience": "0 to 1 year", "posted_on": "2026-11-22", "url": "https://jobs.example.com/1"}
```

## 9. Run it locally

```bash
pip install -r requirements.txt
pytest -q          # 11 passed: the 3 original tests (unchanged) + 8 new ones in tests/test_search.py
python app.py      # open http://localhost:5000
```

## 10. Deploy

**Vercel:** Add New → Project → import this repo → Deploy. No config is needed: Vercel finds Flask in
`requirements.txt`, runs `app.py` as a function for `/jobs` and `/cities`, and serves `public/index.html` at `/`.

**Render (alternative):** New Web Service → Build `pip install -r requirements.txt` → Start `gunicorn app:app`.

## 11. Project structure

```
jobfeed/feed.py        cleaning + search logic (function names unchanged)
app.py                 Flask API + serves the page
public/index.html      mobile-first frontend
data/jobs.json         325 fictional job posts
tests/test_feed.py     original tests (unchanged)
tests/test_search.py   new tests: edge cases, real-data checks, search, API
ISSUE.md / NOTES.md    the task's issue list / short notes on what changed
```

## 12. Honest limits

- `Navi Mumbai → Mumbai` comes from the starter's alias table. It is kept, but they are different cities.
- Two posts with the same company, title and city but different experience still count as one post (the starter's own
  definition). Only fresher posts are compared now, so a senior post can no longer hide a fresher one.
- No pagination, accounts or saved searches: out of scope for a 60–90 minute task.
- The data is fictional and job links point to `jobs.example.com`.

---

## 13. Prompts used

AI (Claude Code) was used for this task, as the brief allows. These are the prompts from the working session,
cleaned up so each one states its goal and constraints clearly.

**1. Understand the task before writing code**
> Here is the hiring task: https://beep-hiring-tasks.vercel.app/engineering/. My project folder is `D:\projects\beep`.
> Get the starter files into that folder, run the tests, and explain to me: what they expect (deliverables, rules,
> deadline, how they will check it), exactly what is broken and why, and how we should build it. Don't change any code yet.

**2. Fix the bugs without touching the tests**
> This is a full-stack role, so we will do both tracks. Start with the three failing tests: fix `jobfeed/feed.py`
> without editing anything in `tests/`, and keep every function name, because they run hidden tests. Before fixing,
> look through `data/jobs.json` for cases the tests don't cover (city spellings, experience wordings, duplicate posts)
> and tell me about any other bug you find, with numbers. Keep each fix small enough that I can explain it on a call.

**3. Backend: search function and API**
> Add `search(jobs, city=None, role_contains=None, fresher_only=True)` to `jobfeed/feed.py`. City and title matching
> must be case-insensitive and city aliases must work (`Bangalore` = `Bengaluru`). Results are newest first. Serve it
> with Flask as `GET /jobs?city=Pune&q=analyst` returning JSON, plus a `/cities` endpoint for the filter. Load the data
> once at startup and make the data path work from any folder.

**4. Frontend: one mobile-first page**
> Build one mobile-first page (plain HTML/CSS/JS, no build step) that shows the fresher feed from our `/jobs` API, with a
> city dropdown and a search box. Wait until typing stops before searching, ignore outdated responses, show loading,
> empty and error states, never put job data into the page as raw HTML, and keep touch targets at least 44px.

**5. Prove it works**
> Add tests for the edge cases you found (alias spellings, experience wordings, senior and fresher posts with the same
> details, real-data checks, `search()` and the API), without changing the original test file. Run the whole suite,
> then open the page at phone size and check that the city filter and search actually narrow the list.

**6. Notes and GitHub**
> Write `NOTES.md` in 10 lines or fewer: what broke, what we changed, what we threw away, and the judgement calls we made.
> Be honest about limits. Then commit and push to my public GitHub repo.

**7. Deploy on Vercel**
> Make this repo deploy on Vercel with zero config (Flask API and the page from one repo), check Vercel's current docs
> for how it handles Flask and static files, and update the README with the deploy steps.

**8. This README**
> Write a README covering: the problem statement, the solution, the tech stack, the problems we were asked to solve,
> the extra problems we found, how each one was solved, the prompts used, and a blank spot for the Vercel link.

**9. Polish the UI**
> Polish the page's design and improve whatever you can without breaking the API or the hidden tests: better visual
> hierarchy, quick city chips, a clear button for search, relative dates, dark mode and accessibility. Test it at phone
> and desktop size in light and dark mode, and list the improvements in the README.

**10. Redesign the themes and add a theme switcher**
> The dark theme looks AI-generated (purple accent, glassy header, rainbow avatars). Give the page its own calmer
> look in both themes, and add a Device / Light / Dark switcher that remembers the choice without a flash of the
> wrong theme on load. Keep everything else working, test both themes, and update the README.

---

## Live link

**Vercel:** https://job-feed-beep.vercel.app/
