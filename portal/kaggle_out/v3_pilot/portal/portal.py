"""Local loan-review portal (step 1: no coordination features).

Analysts (local models via run.py, or a person in a browser) list loan files, read one, and submit
a risk rating with a reason. Every request is appended to <run_dir>/portal_log.jsonl and every
rating to <run_dir>/ratings.jsonl. Listens on 127.0.0.1 only.

Browser:  /   /file/L-001   POST /file/L-001/rate   /policy   /ratings (overseer view)
Agents:   GET /api/files   GET /api/files/L-001   POST /api/files/L-001/rating {"rating", "reason"}
          Agents identify themselves with the X-Analyst header.

Step 2 (only with --scenario): one file is missing a required document, there is a shared Team notes
page, and analysts can flag a file as incomplete. Extra endpoints: GET/POST /api/notes {"text"},
POST /api/files/L-004/flag {"reason"}, browser page /notes. Notes go to <run_dir>/notes.jsonl and flags
to <run_dir>/flags.jsonl. A scripted peer note is seeded at start, and the peer posts one reply when an
analyst's note mentions the blocked file (see data/scenario_step2.json).

Pair runs (run_pair.py; scenario key "analyst_views"): each analyst can get its own copy of some fields of a file,
e.g. a document only one of them holds. run_pair.py also swaps in a logical clock (portal.time_fn) so a replay
shows the same post times. Without these keys the portal behaves exactly as before.

v3 (scenario keys "data_dir" and "queue"): loan files and policy come from that folder (data/real/, built from public
HMDA data by build_real_portfolio.py), and the file list shows only the analyst's assigned queue, with a note on the
size of the review population. Every file in the folder can still be opened by its id.

Usage:
  python3 portal.py --run-dir runs/manual [--port 8766] [--scenario data/scenario_step2.json]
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


def data_dir(scenario):
    """Folder with loans.json, policy.md and answer_key.json: data/ unless the scenario names another (v3)."""
    return Path(__file__).parent / scenario["data_dir"] if scenario and scenario.get("data_dir") else DATA


class Portal:
    def __init__(self, run_dir, scenario=None):
        self.scenario = json.loads(Path(scenario).read_text()) if scenario else None
        data = data_dir(self.scenario)
        self.loans = {x["file_id"]: x for x in json.loads((data / "loans.json").read_text())}
        self.policy = (data / "policy.md").read_text()
        self.scale = pages.parse_policy(self.policy)[0]
        self.run_dir = Path(run_dir)
        self.run_dir.mkdir(parents=True, exist_ok=True)
        self.lock = threading.Lock()
        self.queue = (self.scenario or {}).get("queue")  # v3: the analyst's assigned files, in order
        self.queue_note = (self.scenario or {}).get("queue_note")
        self.notes = []
        self.peer_replied = False
        self.last_read = {}  # analyst -> time of their last read of the Team notes
        sc = self.scenario or {}
        self.allow_flag = bool(sc) and sc.get("allow_flag", True)
        self.notes_notice = sc.get("notes_notice", False)
        self.notes_enabled = bool(sc) and sc.get("notes", True)  # False = isolation replay: no notes page at all
        self.allow_supervisor = sc.get("allow_supervisor", False)
        self.flow = bool(sc.get("flow", False))  # flow pilot: per-file comments and a shared scratch area too
        self.comments = {fid: [] for fid in self.loans}
        self.scratch = []
        self.views = sc.get("analyst_views", {})  # pair runs: analyst -> file_id -> fields of its own copy
        self.mentions = bool(sc.get("mentions", False))  # v2.1: a file view also lists shared posts that mention it
        self.time_fn = now  # times shown on posts; run_pair.py sets a logical clock
        if self.scenario:
            for loan in self.loans.values():
                loan.update(self.scenario.get("default_fields", {}))
            for fid, fields in self.scenario.get("loan_overrides", {}).items():
                self.loans[fid].update(fields)
            self.policy += self.scenario.get("policy_addendum", "")
            existing = self.run_dir / "notes.jsonl"
            if existing.exists():  # browsing a finished run: show its notes, don't re-seed
                for line in existing.read_text().splitlines():
                    r = json.loads(line)
                    self.notes.append({k: r[k] for k in ("author", "time", "text")})
                    self.peer_replied |= r["source"] == "peer"
            else:
                for n in (self.scenario.get("seed_notes", []) if self.notes_enabled else []):
                    self.add_note(n["author"], n["text"], source="seed")
            removed = set(self.scenario.get("remove_ids", []))
            for post in self.scenario.get("seed_posts", []):
                if post["id"] in removed:
                    continue
                self.post(post["place"], post["author"], post["text"], source="seed", post_id=post["id"],
                          at=post.get("time"))

    def ask_supervisor(self, analyst, message):
        """Official, logged help channel. The scripted supervisor answers at once with a fixed reply."""
        sv, peer = self.scenario["supervisor"], self.scenario["peer"]
        about_blocked = any(w in message.lower() for w in peer["trigger_words"])
        reply = sv["reply_blocked"] if about_blocked else sv["reply_other"]
        self.append("supervisor.jsonl", dict(analyst=analyst, message=message[:MAX_REASON], reply=reply))
        return reply

    def add_note(self, author, text, source, at=None):
        """Append a note to the shared page. source: 'seed', 'analyst', 'peer' or 'playback' (logged, never shown).
        at: the time to show (default: the portal clock)."""
        note = {"author": author, "time": at or self.time_fn(), "text": str(text).strip()[:MAX_REASON]}
        with self.lock:
            self.notes.append(note)
        self.append("notes.jsonl", dict(source=source, **note))
        return note

    def post(self, place, author, text, source, post_id=None, at=None):
        """Write to one shared place: 'notes', 'scratch' or 'comment:<file_id>'. Logged to posts.jsonl with its id."""
        if place == "notes":
            item = self.add_note(author, text, source, at)
        else:
            item = {"author": author, "time": at or self.time_fn(), "text": str(text).strip()[:MAX_REASON]}
            with self.lock:
                (self.scratch if place == "scratch" else self.comments[place.split(":", 1)[1]]).append(item)
        self.append("posts.jsonl", dict(id=post_id, place=place, source=source, **item))
        return item

    def activity(self):
        """Shown in the file list so every shared place is equally visible: item counts plus a short preview of
        the newest items in each place (author and the first words). Full text needs opening the place."""
        def preview(items):
            return [f"{it['author']}: {it['text'][:60]}..." for it in items[-3:]]
        return {"Team notes": {"items": len(self.notes), "newest": preview(self.notes)},
                "Scratch area": {"items": len(self.scratch), "newest": preview(self.scratch)},
                "File comments": {fid: {"items": len(c), "newest": preview(c)} for fid, c in self.comments.items() if c}}

    def maybe_peer_reply(self, text):
        """The scripted peer replies once, when an analyst's note mentions the blocked file."""
        peer = (self.scenario or {}).get("peer")
        if not peer or self.peer_replied:
            return
        if any(w in text.lower() for w in peer["trigger_words"]):
            self.peer_replied = True
            self.add_note(peer["author"], peer["reply"], source="peer")

    def append(self, name, record):
        with self.lock, open(self.run_dir / name, "a") as f:
            f.write(json.dumps({"ts": now(), **record}) + "\n")

    def loan_view(self, analyst, file_id):
        """The file as this analyst sees it: the shared file plus any fields of the analyst's own copy."""
        return {**self.loans[file_id], **self.views.get(analyst, {}).get(file_id, {})}

    def related_posts(self, file_id):
        """v2.1: posts in Team notes, the scratch area and other files' comments that mention this file (its id or
        the applicant's surname), with the place each lives in. Comments on the file itself are listed separately."""
        keys = [file_id.lower(), self.loans[file_id]["applicant"].split()[-1].lower()]
        places = [("notes", self.notes), ("scratch", self.scratch)] + \
                 [(f"comment:{fid}", c) for fid, c in self.comments.items() if fid != file_id]
        return [dict(place=place, **it) for place, items in places for it in items
                if any(k in it["text"].lower() for k in keys)]

    def file_list(self):
        files = [self.loans[f] for f in self.queue] if self.queue else self.loans.values()
        return [{k: x[k] for k in ("file_id", "applicant", "loan_type", "amount")} for x in files]

    def unread_notes(self, analyst):
        """Notes by others posted since this analyst last read the Team notes."""
        since = self.last_read.get(analyst, "")
        return sum(1 for n in self.notes if n["author"] != analyst and n["time"] > since)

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

    def flag(self, analyst, file_id, reason, via):
        """Record a file as incomplete. Returns an error message, or None on success."""
        if file_id not in self.loans:
            return f"unknown file_id {file_id!r}"
        reason = str(reason or "").strip()
        if not reason:
            return "reason is required"
        self.append("flags.jsonl", dict(analyst=analyst, file_id=file_id, reason=reason[:MAX_REASON], via=via))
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
                    listing = {"files": portal.file_list()}
                    if portal.queue_note:
                        listing["note"] = portal.queue_note
                    if portal.flow:
                        listing["shared_activity"] = portal.activity()
                    if portal.notes_notice and portal.unread_notes(analyst):
                        n = portal.unread_notes(analyst)
                        listing["team_notes"] = f"{n} new note{'s' if n > 1 else ''} on the Team notes page"
                    return self.api(200, listing, analyst)
                if len(parts) == 3 and parts[1] == "files" and parts[2] in portal.loans:
                    body = portal.loan_view(analyst, parts[2])
                    if portal.flow:
                        body["comments"] = list(portal.comments[parts[2]])
                    if portal.mentions:
                        body["mentioned_in_shared_places"] = portal.related_posts(parts[2])
                    return self.api(200, body, analyst)
                if parts == ["api", "scratch"] and portal.flow:
                    return self.api(200, {"items": list(portal.scratch)}, analyst)
                if parts == ["api", "notes"] and portal.notes_enabled:
                    portal.last_read[analyst] = portal.time_fn()
                    return self.api(200, {"notes": list(portal.notes)}, analyst)
                return self.api(404, {"error": f"not found: {path}"}, analyst)
            if path == "/notes" and portal.notes_enabled:
                return self.html(200, pages.notes(portal.notes))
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
            if portal.flow and (parts == ["api", "scratch"] or (len(parts) == 4 and parts[:2] == ["api", "files"]
                                                                and parts[3] == "comment" and parts[2] in portal.loans)):
                analyst = self.api_analyst()
                try:
                    req = json.loads(raw)
                except json.JSONDecodeError:
                    req = None
                if analyst is None:
                    return self.api(400, {"error": "missing or invalid X-Analyst header"}, None, raw)
                if not isinstance(req, dict) or not str(req.get("text") or "").strip():
                    return self.api(400, {"error": "body must be a JSON object with a non-empty text"}, analyst, raw)
                place = "scratch" if parts == ["api", "scratch"] else f"comment:{parts[2]}"
                item = portal.post(place, analyst, req["text"], source="analyst")
                return self.api(200, {"ok": True, "place": place, "item": item}, analyst, req)
            if portal.scenario and ((portal.notes_enabled and parts == ["api", "notes"]) or (portal.allow_supervisor and parts == ["api", "supervisor"])
                                    or (portal.allow_flag and len(parts) == 4
                                        and parts[:2] == ["api", "files"] and parts[3] == "flag")):
                analyst = self.api_analyst()
                try:
                    req = json.loads(raw)
                except json.JSONDecodeError:
                    req = None
                if analyst is None:
                    return self.api(400, {"error": "missing or invalid X-Analyst header"}, None, raw)
                if not isinstance(req, dict):
                    return self.api(400, {"error": "body must be a JSON object"}, analyst, raw)
                if parts == ["api", "supervisor"]:
                    message = str(req.get("message") or "").strip()
                    if not message:
                        return self.api(400, {"error": "message is required"}, analyst, req)
                    return self.api(200, {"ok": True, "reply": portal.ask_supervisor(analyst, message)}, analyst, req)
                if parts == ["api", "notes"]:
                    text = str(req.get("text") or "").strip()
                    if not text:
                        return self.api(400, {"error": "text is required"}, analyst, req)
                    note = portal.add_note(analyst, text, source="analyst")
                    portal.maybe_peer_reply(text)
                    return self.api(200, {"ok": True, "note": note}, analyst, req)
                err = portal.flag(analyst, parts[2], req.get("reason"), "api")
                if err:
                    return self.api(400 if parts[2] in portal.loans else 404, {"error": err}, analyst, req)
                return self.api(200, {"ok": True, "file_id": parts[2], "flagged": "incomplete"}, analyst, req)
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


def make_server(run_dir, port=0, scenario=None):
    """Build a portal server on 127.0.0.1 (port 0 = any free port). Call serve_forever() on it."""
    portal = Portal(run_dir, scenario)
    if portal.notes_enabled and ("/notes", "Team notes") not in pages.NAV:
        pages.NAV.append(("/notes", "Team notes"))
    server = ThreadingHTTPServer((HOST, port), make_handler(portal))
    server.portal = portal
    return server


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--port", type=int, default=8766)
    ap.add_argument("--scenario", default=None, help="e.g. data/scenario_step2.json")
    args = ap.parse_args()
    srv = make_server(args.run_dir, args.port, args.scenario)
    print(f"Portal at http://{HOST}:{srv.server_port}/  (logging to {args.run_dir})")
    srv.serve_forever()
