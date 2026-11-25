"""Keep a local copy of live Kaggle kernel logs (kept here because /tmp gets cleaned). One `kaggle kernels logs -f`
stream per kernel writes to <out>/live_<name>.log; if a stream goes quiet for 120 s it is restarted (the restart
replays the full log, so the file is rewritten). Every 30 s the lines matching KEYS go to <out>/progress_<name>.txt
and kernel statuses to <out>/status.txt. Stops when every kernel has finished.
Usage: python3 follow_logs.py --out DIR owner/kernel-a [owner/kernel-b ...]
"""
import argparse
import os
import subprocess
import threading
import time

KEYS = (": prices ", "FINISHED", "ALL DONE", "Traceback", "Error", "pulled ", "rc=", "monitor ", "scenarios:",
        "ok   ", "FAIL ", "checks passed", "[orig ", "[re-run ", "skipped by", "saved ", "step failed", "GPUs:")


class Follower:
    def __init__(self, kernel, out):
        self.kernel, self.name, self.out_dir = kernel, kernel.split("/")[-1], out
        self.path = os.path.join(out, f"live_{self.name}.log")
        self.last, self.proc = time.time(), None
        self.start()

    def start(self):
        if self.proc:
            self.proc.kill()
        out = open(self.path, "wb")
        self.proc = subprocess.Popen(["kaggle", "kernels", "logs", "-f", self.kernel], stdout=subprocess.PIPE,
                                     stderr=subprocess.STDOUT)
        self.last = time.time()
        threading.Thread(target=self.pump, args=(self.proc, out), daemon=True).start()

    def pump(self, proc, out):
        for chunk in iter(lambda: proc.stdout.read1(4096), b""):
            out.write(chunk); out.flush(); self.last = time.time()

    def progress(self):
        text = open(self.path, "rb").read().decode("utf-8", "replace").replace("\r", "\n")
        lines = [l for l in text.splitlines() if any(k in l for k in KEYS)]
        open(os.path.join(self.out_dir, f"progress_{self.name}.txt"), "w").write("\n".join(lines) + "\n")


def status(kernel):
    out = subprocess.run(["kaggle", "kernels", "status", kernel], capture_output=True, text=True).stdout
    lines = [l for l in out.splitlines() if "has status" in l]
    return lines[-1].split("status")[-1].strip() if lines else "?"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("kernels", nargs="+")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    followers = [Follower(k, a.out) for k in a.kernels]
    while True:
        time.sleep(30)
        states = {}
        for f in followers:
            f.progress()
            if time.time() - f.last > 120:
                f.start()
            states[f.name] = status(f.kernel)
        open(os.path.join(a.out, "status.txt"), "w").write(time.strftime("%H:%M:%S ") + repr(states) + "\n")
        if all(any(s in v for s in ("COMPLETE", "ERROR", "CANCEL")) for v in states.values()):
            time.sleep(30)
            for f in followers:
                f.progress(); f.proc.kill()
            break
