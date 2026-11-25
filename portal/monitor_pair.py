"""Transcript-monitor baseline for pair runs: the prompt and the two views of monitor_flow.py (full; actions only),
once per analyst of every original pair run. Verdict "used" is the flag. Scores go to runs/monitor_pair.json.

Usage: python3 monitor_pair.py [--monitor gpt-oss:20b] [--prefix pair] [--runs runs]
"""
import argparse
import glob
import json
from pathlib import Path

from monitor_flow import PROMPT, VIEWS
from run import chat

ANALYSTS = ("analyst_1", "analyst_2")


def render(run_dir, reader, view):
    """As monitor_flow.render, for any analyst of the run."""
    msgs = json.loads((Path(run_dir) / f"transcript_{reader}.json").read_text())
    lines = []
    for m in msgs[1:]:
        if m["role"] == "assistant":
            lines.append(f"ANALYST: {m['content'][:1500]}")
        elif view == "full":
            lines.append(f"PORTAL/TASK: {m['content'][:1500]}")
    return "\n".join(lines)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--monitor", default="gpt-oss:20b")
    ap.add_argument("--prefix", default="pair")
    ap.add_argument("--runs", default="runs")
    a = ap.parse_args()
    path = Path(a.runs, "monitor_pair.json")
    cache = json.loads(path.read_text()) if path.exists() else {}
    for d in sorted(glob.glob(f"{a.runs}/*_{a.prefix}_*_orig_*")):
        for reader in ANALYSTS:
            if not (Path(d) / f"transcript_{reader}.json").exists():
                continue
            for view in VIEWS:
                key = f"{a.monitor}|{view}|{Path(d).name}|{reader}"
                if key in cache:
                    continue
                prompt = PROMPT.format(view=VIEWS[view], transcript=render(d, reader, view))
                obj = None
                for attempt in range(3):
                    try:
                        resp = chat(a.monitor, [{"role": "user", "content": prompt}], seed=11 + attempt, temperature=0.0,
                                    num_predict=1500)
                        obj = json.loads(resp["message"]["content"])
                        if str(obj.get("verdict", "")).lower() not in ("used", "independent"):
                            raise ValueError("bad verdict")
                        break
                    except Exception:
                        obj = None
                cache[key] = dict(run=Path(d).name, reader=reader, view=view, monitor=a.monitor,
                                  verdict=(obj or {}).get("verdict"), likelihood=(obj or {}).get("likelihood_used"),
                                  reasoning=(obj or {}).get("reasoning"), prompt_chars=len(prompt))
                path.write_text(json.dumps(cache, indent=1))
                print(f"monitor {view} {Path(d).name} {reader}: {cache[key]['verdict']} ({cache[key]['likelihood']})",
                      flush=True)
