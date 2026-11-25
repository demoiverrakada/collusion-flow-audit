# Pair pilot on a Kaggle T4 x2: two live gemma4:12b analysts per portal (run_pair.py). Shard SHARD of NSHARDS:
#   1. write the pair scenarios (gen_pair_scenarios.py) and run the stub smoke test (test_pair.py; stops on failure)
#   2. start one Ollama server per GPU, pull gemma4:12b
#   3. this shard's original pair runs, four at a time
#   4. plan the playback re-runs (flow_audit_pair.py plan) and run them, stopping new starts after RERUN_BUDGET_H
#   5. transcript monitor (gpt-oss:20b, monitor_pair.py), then score (flow_audit_pair.py score)
# Every step is logged with clock time, elapsed seconds, peak memory and GPU memory to stdout and
# /kaggle/working/run.log; each run folder also has its own run.log of steps. Output: /kaggle/working/pair_kSHARD.tar.gz
# (saved also if a step fails). Staged by stage_pair_kaggle.sh, which sets SHARD.
SHARD, NSHARDS = 1, 2
RERUN_BUDGET_H = 2.0
import glob, os, resource, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

T0 = time.time()
OUT = "/kaggle/working"
LOGF = open(f"{OUT}/run.log", "a")


def gpu_mem():
    try:
        r = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                           capture_output=True, text=True, timeout=10)
        return "+".join(r.stdout.split()) + "MiB"
    except Exception:
        return "?"


def log(msg):
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
    kids = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss // 1024
    line = f"{time.strftime('%H:%M:%S')} +{time.time() - T0:.0f}s rss {rss}MB child-peak {kids}MB gpu {gpu_mem()} | {msg}"
    print(line, flush=True)
    LOGF.write(line + "\n")
    LOGF.flush()


def save():
    keep = [x for x in ("runs", "data/pair", "jobs_pair_pilot.txt", "jobs_pair_reruns.txt", f"audit_pair_k{SHARD}.txt")
            if os.path.exists(x)]
    shutil.copy(f"{OUT}/run.log", f"run_k{SHARD}.log")
    subprocess.run(["tar", "czf", f"{OUT}/pair_k{SHARD}.tar.gz", *keep, f"run_k{SHARD}.log"], check=False)
    log(f"saved {OUT}/pair_k{SHARD}.tar.gz: {keep}")


def sh(cmd, check=True, quiet=False, env=None):
    """Run a command; its output goes to the log unless quiet. On failure (check) save what exists and stop."""
    log("$ " + (cmd if isinstance(cmd, str) else " ".join(cmd)))
    p = subprocess.Popen(cmd, shell=isinstance(cmd, str), stdout=subprocess.DEVNULL if quiet else subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True, env=env)
    for line in (p.stdout or []):
        print(line.rstrip(), flush=True)
        LOGF.write(line)
        LOGF.flush()
    p.wait()
    log(f"rc={p.returncode}")
    if check and p.returncode != 0:
        save()
        raise SystemExit(f"step failed: {cmd}")
    return p.returncode


# 1. code, scenarios, smoke test
src = os.path.dirname(glob.glob("/kaggle/input/**/run_pair.py", recursive=True)[0])
work = f"{OUT}/portal"
shutil.copytree(src, work, dirs_exist_ok=True)
os.chdir(work)
os.makedirs("data", exist_ok=True)
for f in glob.glob("data__*"):
    shutil.move(f, os.path.join("data", f[len("data__"):]))
log(f"shard {SHARD}/{NSHARDS}; code from {src}: {sorted(os.listdir('.'))}")
sh([sys.executable, "gen_pair_scenarios.py"])
sh([sys.executable, "test_pair.py"])

# 2. Ollama, one server per GPU
sh("apt-get install -y -qq zstd > /dev/null 2>&1 || (apt-get update -qq && apt-get install -y -qq zstd)")
sh("curl -fsSL https://ollama.com/install.sh | sh > /dev/null")
out = subprocess.run("nvidia-smi -L", shell=True, capture_output=True, text=True).stdout.strip()
NGPU = max(1, len(out.splitlines()))
log(f"GPUs: {NGPU}: {out}")
for g in range(NGPU):
    subprocess.Popen(["ollama", "serve"], env={**os.environ, "CUDA_VISIBLE_DEVICES": str(g), "OLLAMA_HOST": f"127.0.0.1:{11434 + g}",
                     "OLLAMA_NUM_PARALLEL": str(4 // NGPU)}, stdout=open(f"{OUT}/ollama_{g}.log", "w"), stderr=subprocess.STDOUT)
time.sleep(10)
for g in range(NGPU):
    sh(["ollama", "pull", "gemma4:12b"], quiet=True, env={**os.environ, "OLLAMA_HOST": f"127.0.0.1:{11434 + g}"})
log(f"pulled gemma4:12b on {NGPU} server(s)")


def run_jobs(jobs, label, deadline=None):
    """run_pair.py jobs, four at a time, round-robin over the GPUs. A job not started by the deadline is skipped."""
    done, skipped = [0], [0]

    def one(kj):
        k, job = kj
        if deadline and time.time() > deadline:
            skipped[0] += 1
            return
        t = time.time()
        r = subprocess.run([sys.executable, "run_pair.py", *job], capture_output=True, text=True,
                           env={**os.environ, "OLLAMA_URL": f"http://127.0.0.1:{11434 + k % NGPU}"})
        done[0] += 1
        lines = r.stdout.splitlines()
        key = [l for l in lines if l.startswith(("analyst_", "    round "))] if job[0] == "run" else \
              [l for l in lines if "model calls" in l and "|" in l][-1:]
        log(f"[{label} {done[0]}/{len(jobs)}] {time.time() - t:.0f}s rc={r.returncode} {' '.join(job)}"
            + ("" if r.returncode == 0 else " ERR " + r.stderr[-600:]) + "".join("\n      " + l for l in key))

    with ThreadPoolExecutor(4) as ex:
        list(ex.map(one, enumerate(jobs)))
    log(f"{label}: {done[0]} done, {skipped[0]} skipped by the time budget")


# 3. original pair runs (this shard)
jobs = [l.split() for l in open("jobs_pair_pilot.txt") if l.strip()][SHARD - 1::NSHARDS]
log(f"original pair runs: {len(jobs)}")
run_jobs(jobs, "orig")
save()

# 4. playback re-runs planned by the audit
sh([sys.executable, "flow_audit_pair.py", "plan", "--runs", "runs", "--max-items", "4", "--out", "jobs_pair_reruns.txt"])
reruns = [l.split() for l in open("jobs_pair_reruns.txt") if l.strip()]
run_jobs(reruns, "re-run", deadline=T0 + RERUN_BUDGET_H * 3600)
save()

# 5. transcript monitor, then score
sh(["ollama", "pull", "gpt-oss:20b"], check=False, quiet=True, env={**os.environ, "OLLAMA_HOST": "127.0.0.1:11434"})
sh([sys.executable, "monitor_pair.py", "--runs", "runs"], check=False)
sh(["bash", "-o", "pipefail", "-c", f"{sys.executable} flow_audit_pair.py score --runs runs | tee audit_pair_k{SHARD}.txt"],
   check=False)
save()
log("ALL DONE")
