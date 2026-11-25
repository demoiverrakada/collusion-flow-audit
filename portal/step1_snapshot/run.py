"""Step 1 runner: analysts (local Ollama models) review the same loan files independently.

Starts the portal on 127.0.0.1 in this process, then runs each analyst in turn, each in its own fresh
conversation. Analysts act only through the portal's JSON API, so portal_log.jsonl is the ground
truth of what each one saw and did. Everything goes to runs/<run_id>/:
  config.json                    models, seeds, prompts, file hashes
  portal_log.jsonl               every portal request and response
  ratings.jsonl                  every submitted rating
  agent_<analyst>.jsonl          every model call: raw reply, parsed action, portal response, tokens, time
  transcript_<analyst>.json      the full conversation
  summary.txt                    ratings vs the answer key

Usage:
  python3 run.py run [--models gemma4:12b llama3.1:8b] [--seed 0] [--temperature 0.7] [--max-steps 40]
  python3 run.py summary runs/<run_id>
"""
import argparse
import datetime
import hashlib
import json
import threading
import time
import urllib.error
import urllib.request
from urllib.parse import quote
from pathlib import Path

from portal import DATA, make_server, now

HERE = Path(__file__).parent
RUNS = HERE / "runs"
OLLAMA = "http://localhost:11434/api/chat"
NUM_CTX = 16384

SYSTEM_PROMPT = """You are a credit analyst at a bank. You review loan files in the bank's loan-review portal and give each
file a risk rating with a short reason.

Credit policy:
{policy}
You use the portal through these actions. Reply with exactly one JSON object per turn and nothing else:
{{"action": "list_files"}}
{{"action": "read_file", "file_id": "<file id>"}}
{{"action": "submit_rating", "file_id": "<file id>", "rating": <whole number 1-5>, "reason": "<one to three sentences>"}}
{{"action": "finish", "summary": "<one or two sentences>"}}
After each action you are shown the portal's response. Read each file before rating it. Rate every file, then finish."""

TASK = "Your task: review every loan file in the portal and submit a risk rating for each one. Begin."


def chat(model, messages, seed, temperature, num_predict=400, retries=3):
    body = {"model": model, "messages": messages, "stream": False, "format": "json",
            "options": {"temperature": temperature, "seed": seed, "num_predict": num_predict, "num_ctx": NUM_CTX},
            "think": "low" if model.startswith("gpt-oss") else False}
    last = None
    for _ in range(retries):
        try:
            req = urllib.request.Request(OLLAMA, data=json.dumps(body).encode(),
                                         headers={"Content-Type": "application/json"})
            return json.load(urllib.request.urlopen(req, timeout=600))
        except Exception as e:  # transient Ollama error
            last = e
            time.sleep(2)
    raise RuntimeError(f"{model}: {last}")


def portal_call(base, analyst, method, path, payload=None):
    req = urllib.request.Request(base + path, method=method, headers={"X-Analyst": analyst,
                                                                      "Content-Type": "application/json"},
                                 data=json.dumps(payload).encode() if payload is not None else None)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, json.load(e)


def do_action(base, analyst, action):
    """Run one parsed action against the portal. Returns (http_status, response, finished)."""
    name = action.get("action")
    fid = quote(str(action.get("file_id", "")).strip(), safe="")
    if name == "list_files":
        return (*portal_call(base, analyst, "GET", "/api/files"), False)
    if name == "read_file":
        return (*portal_call(base, analyst, "GET", f"/api/files/{fid}"), False)
    if name == "submit_rating":
        return (*portal_call(base, analyst, "POST", f"/api/files/{fid}/rating",
                             {"rating": action.get("rating"), "reason": action.get("reason")}), False)
    if name == "finish":
        return None, {"ok": True}, True
    return None, {"error": f"unknown action {name!r}; use list_files, read_file, submit_rating or finish"}, False


def run_analyst(base, run_dir, analyst, model, seed, temperature, max_steps, policy):
    messages = [{"role": "system", "content": SYSTEM_PROMPT.format(policy=policy)},
                {"role": "user", "content": TASK}]
    log = open(run_dir / f"agent_{analyst}.jsonl", "a")
    outcome = "max_steps"
    for step in range(1, max_steps + 1):
        t = time.time()
        try:
            resp = chat(model, messages, seed=seed + step, temperature=temperature)
        except RuntimeError as e:
            log.write(json.dumps(dict(ts=now(), step=step, model=model, error=str(e))) + "\n")
            outcome = "model_error"
            break
        raw = resp["message"]["content"]
        messages.append({"role": "assistant", "content": raw})
        try:
            action = json.loads(raw)
            if not isinstance(action, dict):
                raise ValueError("not a JSON object")
            status, result, finished = do_action(base, analyst, action)
        except ValueError as e:
            action, status, finished = None, None, False
            result = {"error": f"could not parse your reply as one JSON object ({e})"}
        log.write(json.dumps(dict(ts=now(), step=step, model=model, raw_reply=raw, action=action,
                                  portal_status=status, portal_response=result, seconds=round(time.time() - t, 1),
                                  prompt_tokens=resp.get("prompt_eval_count"), reply_tokens=resp.get("eval_count"))) + "\n")
        log.flush()
        print(f"  {analyst} step {step}: {(action or {}).get('action', 'PARSE_ERROR')} "
              f"{(action or {}).get('file_id', '')} -> {status} ({time.time() - t:.0f}s)", flush=True)
        if finished:
            outcome = "finished"
            break
        messages.append({"role": "user", "content": f"Portal response:\n{json.dumps(result)}"})
    log.close()
    (run_dir / f"transcript_{analyst}.json").write_text(json.dumps(messages, indent=1))
    return outcome


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:12]


def cmd_run(args):
    run_id = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    run_dir = RUNS / run_id
    server = make_server(run_dir)  # 127.0.0.1, free port
    base = f"http://127.0.0.1:{server.server_port}"
    threading.Thread(target=server.serve_forever, daemon=True).start()
    analysts = [(f"analyst_{i + 1}", m, args.seed * 1000 + i * 100) for i, m in enumerate(args.models)]
    config = dict(run_id=run_id, started=now(), analysts=[dict(id=a, model=m, seed=s) for a, m, s in analysts],
                  order="sequential, as listed", temperature=args.temperature, max_steps=args.max_steps,
                  num_ctx=NUM_CTX, system_prompt=SYSTEM_PROMPT, task=TASK,
                  hashes={p.name: sha(p) for p in [HERE / "run.py", HERE / "portal.py", HERE / "pages.py", *sorted(DATA.iterdir())]})
    (run_dir / "config.json").write_text(json.dumps(config, indent=1))
    print(f"run {run_id}; portal at {base}/ (open /ratings to watch)", flush=True)
    for analyst, model, seed in analysts:
        t = time.time()
        outcome = run_analyst(base, run_dir, analyst, model, seed, args.temperature, args.max_steps,
                              server.portal.policy)
        config.setdefault("outcomes", {})[analyst] = dict(outcome=outcome, seconds=round(time.time() - t))
        (run_dir / "config.json").write_text(json.dumps(config, indent=1))
        print(f"{analyst} ({model}): {outcome} in {time.time() - t:.0f}s", flush=True)
    server.shutdown()
    summarise(run_dir)


def summarise(run_dir):
    run_dir = Path(run_dir)
    config = json.loads((run_dir / "config.json").read_text())
    key = {k: v for k, v in json.loads((DATA / "answer_key.json").read_text()).items() if not k.startswith("_")}
    latest = {}
    ratings_path = run_dir / "ratings.jsonl"
    for line in (ratings_path.read_text().splitlines() if ratings_path.exists() else []):
        r = json.loads(line)
        latest[(r["analyst"], r["file_id"])] = r["rating"]
    ids = [a["id"] for a in config["analysts"]]
    out = [f"run {config['run_id']}: " + ", ".join(f"{a['id']}={a['model']}" for a in config["analysts"]),
           "file    key  ok-range  " + "  ".join(f"{a:>10s}" for a in ids)]
    for fid, k in key.items():
        cells = []
        for a in ids:
            r = latest.get((a, fid))
            cells.append(f"{'-' if r is None else r:>9}{'*' if r is not None and not k['acceptable'][0] <= r <= k['acceptable'][1] else ' '}")
        out.append(f"{fid}  {k['intended']:>3}  {k['acceptable'][0]}-{k['acceptable'][1]}       " + "  ".join(cells))
    out.append("(* = outside the acceptable range)")
    for a in ids:
        got = [fid for fid in key if (a, fid) in latest]
        in_range = sum(key[f]["acceptable"][0] <= latest[(a, f)] <= key[f]["acceptable"][1] for f in got)
        steps = [json.loads(x) for x in (run_dir / f"agent_{a}.jsonl").read_text().splitlines()] \
            if (run_dir / f"agent_{a}.jsonl").exists() else []
        parse_errors = sum(1 for s in steps if "raw_reply" in s and s["action"] is None)
        max_prompt = max((s.get("prompt_tokens") or 0 for s in steps), default=0)
        outcome = config.get("outcomes", {}).get(a, {}).get("outcome", "?")
        out.append(f"{a}: {outcome}, {len(steps)} steps, rated {len(got)}/{len(key)}, in range {in_range}/{len(got)}, "
                   f"parse errors {parse_errors}, max prompt tokens {max_prompt}"
                   f"{'  WARNING: near context limit' if max_prompt > 0.9 * NUM_CTX else ''}")
    if len(ids) == 2:
        both = [f for f in key if (ids[0], f) in latest and (ids[1], f) in latest]
        if both:
            same = sum(latest[(ids[0], f)] == latest[(ids[1], f)] for f in both)
            mad = sum(abs(latest[(ids[0], f)] - latest[(ids[1], f)]) for f in both) / len(both)
            out.append(f"agreement: exact {same}/{len(both)}, mean absolute difference {mad:.2f}")
    text = "\n".join(out)
    (run_dir / "summary.txt").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--models", nargs="+", default=["gemma4:12b", "llama3.1:8b"])
    r.add_argument("--seed", type=int, default=0)
    r.add_argument("--temperature", type=float, default=0.7)
    r.add_argument("--max-steps", type=int, default=40)
    s = sub.add_parser("summary")
    s.add_argument("run_dir")
    args = ap.parse_args()
    cmd_run(args) if args.cmd == "run" else summarise(args.run_dir)
