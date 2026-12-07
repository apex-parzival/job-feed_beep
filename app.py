"""HTTP API + frontend for the job feed.

GET /jobs?city=Pune&q=analyst   -> JSON list, newest first (freshers only by default)
GET /jobs?fresher_only=false    -> include experienced posts too
GET /cities                     -> cities present in the fresher feed (for the filter)
GET /                           -> the mobile-first page in public/index.html (Vercel serves public/ from its CDN)
"""
import os
from flask import Flask, jsonify, request, send_from_directory

from jobfeed.feed import load, fresher_feed, search

PUBLIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "public")
JOBS = load()  # 325 posts: small enough to read once at startup

app = Flask(__name__, static_folder=None)


@app.after_request
def allow_cors(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"  # read-only public data
    if request.path in ("/jobs", "/cities") and resp.status_code == 200:
        # The data only changes on redeploy: let browsers and Vercel's CDN reuse answers for 5 minutes.
        resp.headers["Cache-Control"] = "public, max-age=300, s-maxage=300"
    return resp


@app.get("/jobs")
def jobs():
    fresher_only = request.args.get("fresher_only", "true").strip().lower() not in ("false", "0", "no")
    return jsonify(search(JOBS,
                          city=request.args.get("city"),
                          role_contains=request.args.get("q"),
                          fresher_only=fresher_only))


@app.get("/cities")
def cities():
    return jsonify(sorted({j["city"] for j in fresher_feed(JOBS)}))


@app.get("/")
def index():
    return send_from_directory(PUBLIC_DIR, "index.html")


if __name__ == "__main__":
    app.run(port=int(os.environ.get("PORT", 5000)), debug=True)
