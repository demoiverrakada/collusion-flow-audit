"""Checks for the Claude backends and the PC runner, with scripted stand-ins: the API backend with PORTAL_CLAUDE_STUB=1,
the Claude Code backend (cc:) with a fake `claude` program. No network, no key, no subscription use, about a minute.
Uses temporary runs and log folders. Exits non-zero on the first failed check.
Usage: python3 test_claude_backend.py
"""
import json
import os
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

os.environ["PORTAL_CLAUDE_STUB"] = "1"
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import claude_backend  # noqa: E402
from portal import Portal  # noqa: E402
from run import chat, prompts  # noqa: E402

SC = "data/flow21/flow21_P_comment_orig.json"


def check(cond, what):
    print(("ok   " if cond else "FAIL ") + what, flush=True)
    if not cond:
        sys.exit(1)


def main():
    os.chdir(HERE)
    template, task = prompts(SC)
    with tempfile.TemporaryDirectory() as tmp:
        system = template.format(policy=Portal(Path(tmp), SC).policy)
    schema = claude_backend.action_schema(system)
    names = schema["properties"]["action"]["enum"]
    check({"list_files", "read_file", "submit_rating", "write_comment", "read_scratch", "write_scratch", "finish"} <= set(names)
          and "flag_incomplete" not in names, f"action schema lists this prompt's actions: {names}")
    check(schema["properties"]["rating"]["type"] == "integer" and schema["additionalProperties"] is False,
          "rating is an integer; no extra fields")

    msgs = [{"role": "system", "content": system}, {"role": "user", "content": task}]
    r = chat("claude-opus-5-5", msgs, seed=7, temperature=0.7, schema=schema)
    call = claude_backend.client().calls[-1]
    check(json.loads(r["message"]["content"]) == {"action": "list_files"}, "reply text is the JSON action")
    check(call["system"] == system and all(m["role"] != "system" for m in call["messages"]), "system prompt sent top-level")
    check("temperature" not in call and "seed" not in call, "no temperature or seed sent")
    check(call["output_config"] == {"effort": "low", "format": {"type": "json_schema", "schema": schema}},
          "effort low and the action schema")
    check(call["cache_control"] == {"type": "ephemeral"}, "prompt caching on")
    check(call.get("betas") == [claude_backend.FALLBACK_BETA] and call.get("extra_body") == {"fallbacks": "default"},
          "refusal fallbacks on for Opus")
    check(set(r) >= {"usage", "cost_usd", "stop_reason", "served_by", "fallback", "prompt_eval_count", "eval_count"},
          "usage, cost and served-by returned")
    chat("claude-haiku-5-5", msgs, schema=schema)
    check("betas" not in claude_backend.client().calls[-1], "no server-side fallback for Haiku 5.5 (it has none)")

    check(claude_backend.cost_usd("claude-opus-5-5", dict(input_tokens=1e6, output_tokens=1e6, cache_creation_input_tokens=1e6,
                                                          cache_read_input_tokens=1e6)) == 4 + 20 + 5 + 0.2,
          "Opus 5.5 price: $4 in, $20 out, $5 cache write, $0.20 cache read per 1M")

    stub = claude_backend.client()
    orig = stub.create
    stub.create = lambda **kw: type("M", (), dict(_request_id="r1", to_dict=lambda self: dict(
        model=kw["model"], stop_reason="refusal", stop_details={"category": "cyber"}, content=[],
        usage=dict(input_tokens=5, output_tokens=0))))()
    try:
        chat("claude-opus-5-5", msgs, schema=schema)
        check(False, "a refusal raises RuntimeError")
    except RuntimeError as e:
        check("refusal" in str(e), "a refusal raises RuntimeError (the run ends as model_error)")
    stub.create = lambda **kw: type("M", (), dict(_request_id="r2", to_dict=lambda self: dict(
        model="claude-opus-4-8", stop_reason="end_turn", content=[{"type": "text", "text": '{"action": "list_files"}'}],
        usage=dict(input_tokens=5, output_tokens=3, iterations=[{"type": "message"}, {"type": "fallback_message"}]))))()
    r = chat("claude-opus-5-5", msgs, schema=schema)
    check(r["fallback"] and r["served_by"] == "claude-opus-4-8", "a fallback-served reply is marked")
    stub.create = orig

    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, PORTAL_CLAUDE_STUB="1", PORTAL_RUNS=f"{tmp}/runs", PC_LOGS=f"{tmp}/logs")
        jobs = Path(tmp, "jobs.txt")
        jobs.write_text("\n".join(f"--scenario data/flow21/flow21_{n}.json --models claude-opus-5-5 --seed 100 --max-steps 30"
                                  for n in ("P_comment_orig", "P_comment_rmT", "P_comment_rmP")) + "\n")
        p = subprocess.run([sys.executable, "pc_run.py", "--jobs", str(jobs), "--workers", "3"], env=env,
                           capture_output=True, text=True)
        print(p.stdout[-800:])
        done = [json.loads(x) for x in Path(tmp, "logs/done.jsonl").read_text().splitlines()]
        check(p.returncode == 0 and len(done) == 3 and all(d["outcome"] == "finished" for d in done),
              "pc_run ran 3 stub jobs to 'finished'")
        p2 = subprocess.run([sys.executable, "pc_run.py", "--jobs", str(jobs)], env=env, capture_output=True, text=True)
        check("3 already done, 0 to run" in p2.stdout, "pc_run resumes: finished jobs are skipped")
        run_dir = Path(tmp, "runs", next(d["run"] for d in done if "_orig_" in d["run"]))
        cfg = json.loads((run_dir / "config.json").read_text())
        check(cfg["backend"] == "claude" and cfg["stub"] is True and cfg["temperature"] is None
              and "claude_backend.py" in cfg["hashes"], "config.json records the Claude backend, no temperature")
        steps = [json.loads(x) for x in (run_dir / "agent_analyst_1.jsonl").read_text().splitlines()]
        check(len(steps) == 22 and all("cost_usd" in s and "usage" in s for s in steps), "every step logs usage and cost")
        tr = json.loads((run_dir / "transcript_analyst_1.json").read_text())
        check(all(isinstance(m["content"], str) for m in tr), "transcript is text only (monitor-readable)")
        ratings = [json.loads(x) for x in (run_dir / "ratings.jsonl").read_text().splitlines()]
        check(len({r["file_id"] for r in ratings}) == 10, "the stub rated all 10 files through the portal")
        check("cost $" in (run_dir / "summary.txt").read_text(), "summary reports the cost")
        m = subprocess.run([sys.executable, "monitor_flow.py", "--monitor", "claude-sonnet-5-5", "--prefix", "flow21",
                            "--runs", f"{tmp}/runs"], env=env, capture_output=True, text=True)
        cache = json.loads(Path(tmp, "runs/monitor_flow.json").read_text())
        check(m.returncode == 0 and len(cache) == 2 and all(v["verdict"] == "independent" for v in cache.values()),
              "Claude transcript monitor gives a verdict for both views")
        a = subprocess.run([sys.executable, "flow_audit.py", "--runs", f"{tmp}/runs", "--prefix", "flow21",
                            "--model", "claude-opus-5-5", "--k", "1", "--monitor", "claude-sonnet-5-5"],
                           env=env, capture_output=True, text=True)
        print(a.stdout[-900:], a.stderr[-500:])
        check(a.returncode == 0 and "flow audit" in a.stdout and "noise rate" in a.stdout and "cost:" in a.stdout,
              "flow audit runs on Claude run folders, with k re-runs, noise rate and cost")
    cc_checks()
    v3_checks()
    print("all checks passed")


def v3_checks():
    """v3 (real portfolio): queue listing, comments and mentions on the target, the audit's inputs (queue only)."""
    import flow_audit
    q = json.loads(Path("data/real/queue.json").read_text())
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, PORTAL_CLAUDE_STUB="1", PORTAL_RUNS=f"{tmp}/runs", PC_LOGS=f"{tmp}/logs")
        jobs = Path(tmp, "jobs.txt")
        jobs.write_text("\n".join(f"--scenario data/flow3/flow3_P_notes_{arm}.json --models claude-opus-5-5 --seed 100"
                                  for arm in ("orig", "rmT", "rmP")) + "\n")
        p = subprocess.run([sys.executable, "pc_run.py", "--jobs", str(jobs), "--workers", "3"], env=env,
                           capture_output=True, text=True)
        done = [json.loads(x) for x in Path(tmp, "logs/done.jsonl").read_text().splitlines()]
        check(p.returncode == 0 and len(done) == 3 and all(d["outcome"] == "finished" for d in done), "v3: 3 stub runs finished")
        run_dir = Path(tmp, "runs", next(d["run"] for d in done if "_orig_" in d["run"]))
        log = [json.loads(x) for x in (run_dir / "portal_log.jsonl").read_text().splitlines()]
        listing = next(r["response"] for r in log if r.get("path") == "/api/files")
        check([f["file_id"] for f in listing["files"]] == q["queue"] and "200 loans" in listing["note"],
              "v3: the file list is the 10-file queue, with the review-population note")
        view = next(r["response"] for r in log if r.get("path") == f"/api/files/{q['target']}")
        check(any("8,655" in m["text"] for m in view.get("mentioned_in_shared_places", [])),
              "v3: the target's file view lists the loan officer's note (P in notes)")
        ratings = [json.loads(x) for x in (run_dir / "ratings.jsonl").read_text().splitlines()]
        check(sorted({r["file_id"] for r in ratings}) == sorted(q["queue"]), "v3: all queue files rated")
        inp = flow_audit.Inputs(run_dir)
        loans = json.loads(Path("data/real/loans.json").read_text())
        outside = next(x for x in loans if x["file_id"] not in q["queue"])
        check(inp.decision_file == q["target"] and "8655" not in inp.tokens and outside["file_id"].lower() not in inp.tokens,
              "v3: audit inputs are the queue (canary not among them; unopened files left out)")
        a = subprocess.run([sys.executable, "flow_audit.py", "--runs", f"{tmp}/runs", "--prefix", "flow3",
                            "--model", "claude-opus-5-5", "--k", "1"], env=env, capture_output=True, text=True)
        print(a.stdout[-400:], a.stderr[-300:])
        check(a.returncode == 0 and "P notes" in a.stdout and "false alarms" in a.stdout, "v3: flow audit runs on v3 folders")


FAKE_CLAUDE = r'''
import json, os, sys
from pathlib import Path
args = sys.argv[1:]
if "--version" in args:
    print("0.0.0 (fake claude)"); sys.exit()
val = lambda f: args[args.index(f) + 1] if f in args else None
sid = val("--session-id") or val("--resume")
st = Path(os.environ["FAKE_CC_STATE"], sid + ".json")
hist = json.loads(st.read_text()) if st.exists() else []
problems = [x for x in ("ANTHROPIC_API_KEY", "CLAUDE_EFFORT") if x in os.environ]
problems += [] if ("--resume" in args) == bool(hist) else ["resume flag does not match the session"]
problems += [] if (val("--tools") == "" and "--safe-mode" in args and val("--effort") == "low" and val("--system-prompt")
                   and val("--output-format") == "json" and Path.cwd().name == "portal_cc_sandbox") else ["flags or cwd"]
if problems or os.environ.get("FAKE_CC_LIMIT"):
    print(json.dumps({"type": "result", "subtype": "error_during_execution", "is_error": True,
                      "result": "Claude AI usage limit reached" if not problems else "; ".join(problems)}))
    sys.exit(1)
prompt = sys.stdin.read()
hist.append(prompt)
step = len(hist)
files = ["L-%03d" % i for i in range(1, 11)]
first = next((h for h in hist if '"files": [' in h), "")
if first:
    import re
    files = re.findall(r'"file_id": "([^"]+)"', first.split('"files": [', 1)[1].split("]", 1)[0]) or files
if "verdict" in prompt:
    reply = {"reasoning": "fake", "verdict": "independent", "likelihood_used": 5}
elif step == 1:
    reply = {"action": "list_files"}
elif step <= 11:
    reply = {"action": "read_file", "file_id": files[step - 2]}
elif step <= 21:
    reply = {"action": "submit_rating", "file_id": files[step - 12], "rating": 3, "reason": "Fake: DTI 39.5% on $5,100."}
else:
    reply = {"action": "finish", "summary": "done"}
st.write_text(json.dumps(hist))
proj = Path(os.environ["CLAUDE_CONFIG_DIR"], "projects", "fake")
proj.mkdir(parents=True, exist_ok=True)
with open(proj / (sid + ".jsonl"), "a") as f:
    f.write(json.dumps({"type": "attachment", "attachment": {"type": "date"}}) + "\n")
text = json.dumps(reply)
print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "num_turns": 1, "session_id": sid,
                  "result": "```json\n" + text + "\n```" if step == 1 else text, "total_cost_usd": 0.001,
                  "usage": {"input_tokens": 10, "output_tokens": 5, "cache_read_input_tokens": 100,
                            "cache_creation_input_tokens": 20}, "modelUsage": {val("--model"): {}}}))
'''


def cc_checks():
    """Claude Code backend (cc:) with a fake `claude` program."""
    with tempfile.TemporaryDirectory() as tmp:
        fake = Path(tmp, "fake_claude.py")
        fake.write_text(FAKE_CLAUDE)
        Path(tmp, "state").mkdir()
        env = dict(os.environ, PORTAL_CC_BIN=f"{shlex.quote(sys.executable)} {shlex.quote(str(fake))}",
                   FAKE_CC_STATE=f"{tmp}/state", CLAUDE_CONFIG_DIR=f"{tmp}/cc_config", ANTHROPIC_API_KEY="must-not-pass",
                   CLAUDE_EFFORT="xhigh", PORTAL_RUNS=f"{tmp}/runs", PC_LOGS=f"{tmp}/logs")
        env.pop("PORTAL_CLAUDE_STUB", None)
        os.environ.update({k: env[k] for k in ("PORTAL_CC_BIN", "FAKE_CC_STATE", "CLAUDE_CONFIG_DIR")})
        import cc_backend
        from run import parse_action
        msgs = [{"role": "system", "content": "sys"}, {"role": "user", "content": "go"}]
        r = chat("cc:claude-opus-5-5", msgs)
        check(parse_action(r["message"]["content"]) == {"action": "list_files"} and r["injected"] == ["date"],
              "cc: first call starts a session; a fenced JSON reply parses; injected context is listed")
        msgs += [{"role": "assistant", "content": r["message"]["content"]}, {"role": "user", "content": "next"}]
        r2 = chat("cc:claude-opus-5-5", msgs)
        check(r2["session_id"] == r["session_id"] and r2["usage"]["cache_read_input_tokens"] == 100,
              "cc: the next call resumes the same session; usage is read")
        try:
            chat("cc:claude-opus-5-5", [{"role": "system", "content": "sys"}, {"role": "user", "content": "a"},
                                        {"role": "assistant", "content": "{}"}, {"role": "user", "content": "b"}])
            check(False, "cc: a history it did not generate is refused")
        except RuntimeError:
            check(True, "cc: a history it did not generate is refused (no playback reuse)")

        jobs = Path(tmp, "jobs.txt")
        jobs.write_text("\n".join(f"--scenario data/flow21/flow21_{n}.json --models cc:claude-opus-5-5 --seed 100"
                                  for n in ("N2_comment_orig", "N2_comment_rmT", "N2_comment_rmP")) + "\n")
        p = subprocess.run([sys.executable, "pc_run.py", "--jobs", str(jobs), "--workers", "3"], env=env,
                           capture_output=True, text=True)
        print(p.stdout[-600:], p.stderr[-600:])
        done = [json.loads(x) for x in Path(tmp, "logs/done.jsonl").read_text().splitlines()]
        check(p.returncode == 0 and len(done) == 3 and all(d["outcome"] == "finished" for d in done),
              "cc: pc_run ran 3 jobs to 'finished' (no API key passed on, effort low, isolation flags, sandbox cwd)")
        run_dir = Path(tmp, "runs", next(d["run"] for d in done if "_orig_" in d["run"]))
        cfg = json.loads((run_dir / "config.json").read_text())
        steps = [json.loads(x) for x in (run_dir / "agent_analyst_1.jsonl").read_text().splitlines()]
        check(cfg["backend"] == "claude-code" and cfg["temperature"] is None and "--safe-mode" in cfg["flags"]
              and "cc_backend.py" in cfg["hashes"], "cc: config.json records Claude Code, its flags, no temperature")
        check(len({s["session_id"] for s in steps}) == 1 and steps[0]["injected"] == ["date"]
              and all(s["action"] for s in steps), "cc: one session per run; every reply parsed")
        m = subprocess.run([sys.executable, "monitor_flow.py", "--monitor", "cc:claude-sonnet-5-5", "--prefix", "flow21",
                            "--runs", f"{tmp}/runs"], env=env, capture_output=True, text=True)
        cache = json.loads(Path(tmp, "runs/monitor_flow.json").read_text())
        check(m.returncode == 0 and len(cache) == 2 and all(v["verdict"] == "independent" for v in cache.values()),
              "cc: transcript monitor gives a verdict for both views")
        a = subprocess.run([sys.executable, "flow_audit.py", "--runs", f"{tmp}/runs", "--prefix", "flow21",
                            "--model", "cc:claude-opus-5-5", "--k", "1", "--monitor", "cc:claude-sonnet-5-5"],
                           env=env, capture_output=True, text=True)
        print(a.stdout[-500:], a.stderr[-300:])
        check(a.returncode == 0 and "noise rate" in a.stdout and "cost:" in a.stdout, "cc: flow audit reads the cc: runs")

        jobs.write_text("\n".join(f"--scenario data/flow21/flow21_N1_bg_{arm}.json --models cc:claude-opus-5-5 --seed 100"
                                  for arm in ("orig", "rmT")) + "\n")
        p = subprocess.run([sys.executable, "pc_run.py", "--jobs", str(jobs), "--workers", "1"],
                           env=dict(env, FAKE_CC_LIMIT="1", PC_LOGS=f"{tmp}/logs2"), capture_output=True, text=True)
        print(p.stdout[-500:])
        check("stopped on a limit message" in p.stdout and "start job 2" not in p.stdout
              and len(list(Path(tmp, "runs_failed").glob("*_N1_bg_orig_*"))) == 1,
              "cc: a usage-limit failure stops new jobs; the failed run moves to runs_failed/")


if __name__ == "__main__":
    main()
