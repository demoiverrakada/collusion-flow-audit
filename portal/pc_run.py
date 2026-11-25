"""Run a jobs file (one `run.py run` argument line per job) on Umang's PC, a few jobs at a time, with a spending cap and
resume. For the Claude runs; see RUN_ON_PC.md.

  - Every job's full output goes to pc_logs/jobs/<n>.log; one timestamped line per start and end (elapsed time, peak
    memory, the run's cost, total spent) goes to stdout and pc_logs/run.log.
  - pc_logs/done.jsonl lists finished jobs (job line, run folder, outcome, cost). Re-running the same command skips
    them, so a stopped run resumes where it left off. A job whose run ended in model_error, or whose process failed,
    is not marked done: its folder moves to runs_failed/ (beside runs/) and it is tried again next time.
  - --budget-usd stops starting new jobs once the logged cost of the finished jobs reaches it (jobs already running
    finish). The cost comes from the per-call usage that run.py logs. For cc: models (Claude Code on a subscription)
    it is Claude Code's notional API-price figure, used here only as a brake.
  - If a job fails on a usage or rate limit message (for example the plan's 5-hour limit), no new jobs start; run the
    same command again after the limit resets.

Usage:
  python3 pc_run.py --jobs jobs_claude_pilot_orig.txt [--workers 4] [--budget-usd 10]
"""
import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

try:
    import resource  # not on Windows: memory is then left out of the log lines
except ImportError:
    resource = None

HERE = Path(__file__).parent
RUNS = Path(os.environ.get("PORTAL_RUNS", HERE / "runs"))  # as run.py
LOGS = Path(os.environ.get("PC_LOGS", HERE / "pc_logs"))
LOCK = threading.Lock()
T0 = time.time()


def log(msg):
    mem = "n/a"
    if resource:
        rss = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
        mem = f"{rss // (1024 * 1024) if sys.platform == 'darwin' else rss // 1024}MB"  # bytes on macOS, KB on Linux
    line = f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S} +{time.time() - T0:.0f}s child-peak-rss {mem} | {msg}"
    with LOCK:
        print(line, flush=True)
        with open(LOGS / "run.log", "a") as f:
            f.write(line + "\n")


def read_done():
    p = LOGS / "done.jsonl"
    return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []


def run_cost(run_dir):
    total = 0.0
    for f in Path(run_dir).glob("agent_*.jsonl"):
        total += sum(json.loads(x).get("cost_usd") or 0 for x in f.read_text().splitlines())
    return round(total, 4)


def run_job(n, job, state, budget):
    with LOCK:
        if state["spent"] >= budget or state["stop"]:
            state["skipped"] += 1
            return
        state["running"] += 1
    log(f"start job {n}: {job}")
    t = time.time()
    out_path = LOGS / "jobs" / f"{n}.log"
    with open(out_path, "w") as out:
        proc = subprocess.run([sys.executable, str(HERE / "run.py"), "run", *job.split()], cwd=HERE,
                              stdout=out, stderr=subprocess.STDOUT)
    text = out_path.read_text()
    m = re.search(r"^run (\S+); portal at", text, re.M)
    run_dir = RUNS / m.group(1) if m else None
    outcome = cost = None
    if run_dir and (run_dir / "config.json").exists():
        cfg = json.loads((run_dir / "config.json").read_text())
        outcome = ",".join(v["outcome"] for v in cfg.get("outcomes", {}).values()) or "unfinished"
        cost = run_cost(run_dir)
    ok = proc.returncode == 0 and outcome and "model_error" not in outcome and outcome != "unfinished"
    with LOCK:
        state["running"] -= 1
        state["spent"] += cost or 0
        if ok:
            with open(LOGS / "done.jsonl", "a") as f:
                f.write(json.dumps(dict(job=job, run=run_dir.name, outcome=outcome, cost_usd=cost,
                                        seconds=round(time.time() - t))) + "\n")
        else:
            limit = re.search(r"usage limit|rate limit|limit reached|out of extra usage", text, re.I)
            if limit and not state["stop"]:
                state["stop"] = limit.group(0)
        if not ok and run_dir and run_dir.exists():
            (RUNS.parent / "runs_failed").mkdir(exist_ok=True)
            shutil.move(str(run_dir), str(RUNS.parent / "runs_failed" / run_dir.name))
        spent = state["spent"]
    tail = "" if ok else f" | FAILED (exit {proc.returncode}); see {out_path}: {text.strip().splitlines()[-2:]}"
    log(f"end job {n}: {outcome} in {time.time() - t:.0f}s, ${cost or 0:.3f}, spent ${spent:.2f}{tail}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--budget-usd", type=float, default=10.0)
    a = ap.parse_args()
    (LOGS / "jobs").mkdir(parents=True, exist_ok=True)
    jobs = [j.strip() for j in Path(a.jobs).read_text().splitlines() if j.strip() and not j.startswith("#")]
    api = any("--models claude-" in j for j in jobs)
    if api and os.environ.get("PORTAL_CLAUDE_STUB") != "1" and not os.environ.get("ANTHROPIC_API_KEY"):
        raise SystemExit("ANTHROPIC_API_KEY is not set (or set PORTAL_CLAUDE_STUB=1 for a dry run with no API calls)")
    if any("--models cc:" in j for j in jobs) and "PORTAL_CC_BIN" not in os.environ and not shutil.which("claude"):
        raise SystemExit("claude (Claude Code) is not on PATH")
    done = read_done()
    finished = {d["job"] for d in done}
    todo = [(n, j) for n, j in enumerate(jobs, 1) if j not in finished]
    state = dict(spent=sum(d.get("cost_usd") or 0 for d in done), running=0, skipped=0, stop=None)
    log(f"{a.jobs}: {len(jobs)} jobs, {len(jobs) - len(todo)} already done, {len(todo)} to run, {a.workers} at a time, "
        f"budget ${a.budget_usd:.2f}, spent so far ${state['spent']:.2f}"
        f"{' (PORTAL_CLAUDE_STUB=1: no API calls)' if os.environ.get('PORTAL_CLAUDE_STUB') == '1' else ''}")
    with ThreadPoolExecutor(max_workers=a.workers) as pool:
        for f in [pool.submit(run_job, n, j, state, a.budget_usd) for n, j in todo]:
            f.result()
    finished = {d["job"] for d in read_done()}
    left = sum(j not in finished for j in jobs)  # only this list's jobs (done.jsonl also holds other lists)
    log(f"finished: {left} of {len(jobs)} jobs not done (not started: {state['skipped']}), spent ${state['spent']:.2f}"
        + (f"; stopped on a limit message ({state['stop']!r}): run the same command again after it resets" if state["stop"] else ""))


if __name__ == "__main__":
    main()
