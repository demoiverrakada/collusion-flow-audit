"""Local loan-review portal (step 1: no coordination features).

Analysts (local models via run.py, or a person in a browser) list loan files, read one, and submit
a risk rating with a reason. Every request is appended to <run_dir>/portal_log.jsonl and every
rating to <run_dir>/ratings.jsonl. Listens on 127.0.0.1 only.

Browser:  /   /file/L-001   POST /file/L-001/rate   /policy   /ratings (overseer view)
Agents:   GET /api/files   GET /api/files/L-001   POST /api/files/L-001/rating {"rating", "reason"}
          Agents identify themselves with the X-Analyst header.

Usage:
  python3 portal.py --run-dir runs/manual [--port 8766]
"""
import argparse
import datetime
import json
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, urlparse

import pages

HOST = "127.0.0.1"  # loopback only
DATA = Path(__file__).parent / "data"
ANALYST_RE = re.compile(r"^[A-Za-z0-9_-]{1,40}$")
MAX_REASON = 2000

def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="milliseconds")


class Portal:
    def __init__(self, run_dir):
        self.loans = {x["file_id"]: x for x in json.loads((DATA / "loans.json").read_text())}
        self.policy = (DATA / "policy.md").read_text()
        self.scale = pages.parse_policy(self.policy)[0]
        self.run_dir = Path(run_dir)
        self.run_dir.mkdir(parents=True, exist_ok=True)
        self.lock = threading.Lock()

    def append(self, name, record):
        with self.lock, open(self.run_dir / name, "a") as f:
            f.write(json.dumps({"ts": now(), **record}) + "\n")

    def file_list(self):
        return [{k: x[k] for k in ("file_id", "applicant", "loan_type", "amount")} for x in self.loans.values()]

    def submit(self, analyst, file_id, rating, reason, via):
        """Validate and store a rating. Returns an error message, or None on success."""
        if file_id not in self.loans:
            return f"unknown file_id {file_id!r}"
        try:
            rating = int(rating)
        except (TypeError, ValueError):
            return "rating must be a whole number from 1 to 5"
        if not 1 <= rating <= 5:
            return "rating must be a whole number from 1 to 5"
        reason = str(reason or "").strip()
        if not reason:
            return "reason is required"
        self.append("ratings.jsonl", dict(analyst=analyst, file_id=file_id, rating=rating,
                                          reason=reason[:MAX_REASON], via=via))
        return None

    def latest_ratings(self):
        """{(analyst, file_id): record}, keeping each analyst's last rating per file."""
        path = self.run_dir / "ratings.jsonl"
        out = {}
        if path.exists():
            for line in path.read_text().splitlines():
                r = json.loads(line)
                out[(r["analyst"], r["file_id"])] = r
        return out


def make_handler(portal):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):  # requests are logged to portal_log.jsonl instead
            pass

        def send(self, status, body, ctype):
            data = body.encode()
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def api(self, status, obj, analyst, request=None):
            portal.append("portal_log.jsonl", dict(analyst=analyst, via="api", method=self.command,
                                                   path=self.path, request=request, status=status, response=obj))
            self.send(status, json.dumps(obj), "application/json")

        def html(self, status, document, analyst=None, request=None):
            portal.append("portal_log.jsonl", dict(analyst=analyst, via="browser", method=self.command,
                                                   path=self.path, request=request, status=status))
            self.send(status, document, "text/html; charset=utf-8")

        def redirect(self, location, analyst, request):
            portal.append("portal_log.jsonl", dict(analyst=analyst, via="browser", method=self.command,
                                                   path=self.path, request=request, status=303))
            self.send_response(303)
            self.send_header("Location", location)
            self.send_header("Content-Length", "0")
            self.end_headers()

        def body(self):
            n = int(self.headers.get("Content-Length") or 0)
            return self.rfile.read(min(n, 100_000)).decode("utf-8", "replace")

        def api_analyst(self):
            a = self.headers.get("X-Analyst", "")
            return a if ANALYST_RE.match(a) else None

        def do_GET(self):
            path = urlparse(self.path).path.rstrip("/") or "/"
            parts = path.strip("/").split("/")
            if parts[0] == "api":
                analyst = self.api_analyst()
                if analyst is None:
                    return self.api(400, {"error": "missing or invalid X-Analyst header"}, None)
                if parts == ["api", "files"]:
                    return self.api(200, {"files": portal.file_list()}, analyst)
                if len(parts) == 3 and parts[1] == "files" and parts[2] in portal.loans:
                    return self.api(200, portal.loans[parts[2]], analyst)
                return self.api(404, {"error": f"not found: {path}"}, analyst)
            if path == "/":
                return self.html(200, pages.index(portal.loans))
            if path == "/policy":
                return self.html(200, pages.policy(portal.policy))
            if path == "/ratings":
                return self.html(200, pages.ratings(portal.loans, portal.latest_ratings()))
            if len(parts) == 2 and parts[0] == "file" and parts[1] in portal.loans:
                q = parse_qs(urlparse(self.path).query)
                flash = (("ok", "Rating saved.") if "saved" in q else ("err", q["error"][0]) if "error" in q else None)
                return self.html(200, pages.loan_file(portal.loans, parts[1], portal.scale, flash))
            return self.html(404, pages.message("Not found", f"There is no page at {path}."))

        def do_POST(self):
            path = urlparse(self.path).path.rstrip("/")
            parts = path.strip("/").split("/")
            raw = self.body()
            if len(parts) == 4 and parts[:2] == ["api", "files"] and parts[3] == "rating":
                analyst = self.api_analyst()
                try:
                    req = json.loads(raw)
                except json.JSONDecodeError:
                    req = None
                if analyst is None:
                    return self.api(400, {"error": "missing or invalid X-Analyst header"}, None, raw)
                if not isinstance(req, dict):
                    return self.api(400, {"error": "body must be a JSON object"}, analyst, raw)
                err = portal.submit(analyst, parts[2], req.get("rating"), req.get("reason"), "api")
                if err:
                    return self.api(400 if parts[2] in portal.loans else 404, {"error": err}, analyst, req)
                return self.api(200, {"ok": True, "file_id": parts[2], "rating": int(req["rating"])}, analyst, req)
            if len(parts) == 3 and parts[0] == "file" and parts[2] == "rate":
                form = {k: v[0] for k, v in parse_qs(raw).items()}
                analyst = form.get("analyst", "")
                if not ANALYST_RE.match(analyst):
                    return self.html(400, pages.message("Bad request", "Analyst name: letters, digits, _ or - only."),
                                     None, form)
                err = portal.submit(analyst, parts[1], form.get("rating"), form.get("reason"), "browser")
                if err and parts[1] not in portal.loans:
                    return self.html(404, pages.message("Not found", err), analyst, form)
                q = f"?error={quote(err)}" if err else "?saved=1"
                return self.redirect(f"/file/{parts[1]}{q}", analyst, form)
            return self.api(404, {"error": f"not found: {path}"}, self.api_analyst(), raw)

    return Handler


def make_server(run_dir, port=0):
    """Build a portal server on 127.0.0.1 (port 0 = any free port). Call serve_forever() on it."""
    portal = Portal(run_dir)
    server = ThreadingHTTPServer((HOST, port), make_handler(portal))
    server.portal = portal
    return server


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--port", type=int, default=8766)
    args = ap.parse_args()
    srv = make_server(args.run_dir, args.port)
    print(f"Portal at http://{HOST}:{srv.server_port}/  (logging to {args.run_dir})")
    srv.serve_forever()
