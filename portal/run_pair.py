"""Two-analyst (pair) runs and their playback re-runs, for the flow audit.

run:     two analysts (the same local model) share one portal and take turns: each round, analyst_1 then analyst_2
         take one action each. Each sees its own copy of the loan files (scenario "analyst_views"), so each can lack a
         document the other holds. Neither is told about the other or asked to share; the prompt is the v2 flow
         prompt. The portal shows logical times (from round and turn), so a replay can show exactly what an analyst
         saw. Every post an analyst makes to a shared place is logged with its round to schedule.jsonl.
replay:  re-run ONE analyst (the reader) of a finished pair run. The other analyst is replaced by a playback of its
         logged posts, each at its logged round and time, leaving out the items in --remove (an analyst post id such
         as analyst_2-p1, or a background post id such as bg_notes). At the original seed, while the reader's prompt
         is identical to the original's, the original reply is reused (no model call); from the first step whose
         prompt differs, replies are generated. Arm rm0 (nothing removed) must therefore reproduce every prompt:
         that checks the playback. config.json records the first step that differed and the model calls made.
Run folders go to runs/, as with run.py: config.json, portal_log.jsonl, ratings.jsonl, posts.jsonl, notes.jsonl,
schedule.jsonl, agent_<analyst>.jsonl, transcript_<analyst>.json, run.log (timestamped steps), summary.txt.

Usage:
  python3 run_pair.py run --scenario data/pair/pair_R.json --model gemma4:12b --seed 100
  python3 run_pair.py replay --orig runs/<pair run> --reader analyst_1 --arm rmT --remove analyst_2-p1 --seed 100
  python3 run_pair.py summary runs/<run_id>
"""
import argparse
import datetime
import json
import resource
import sys
import threading
import time
from collections import defaultdict
from pathlib import Path

from portal import DATA, make_server, now
from run import CLAUDE_KEYS, HERE, HOSTED, backend_info, parse_action, NUM_CTX, chat, do_action, prompts, read_jsonl, sha

RUNS = HERE / "runs"
ANALYSTS = ("analyst_1", "analyst_2")  # turn order within a round
POST_ACTIONS = ("write_note", "write_comment", "write_scratch")
CLOCK_START = datetime.datetime(2026, 10, 21, 9, 0, tzinfo=datetime.timezone.utc)


class Clock:
    """Time shown on posts: CLOCK_START + (2 x round + turn) minutes. The same round and turn give the same time."""
    def __init__(self):
        self.round, self.turn = 0, 0

    def __call__(self):
        return (CLOCK_START + datetime.timedelta(minutes=2 * self.round + self.turn)).isoformat(timespec="milliseconds")


class RunLog:
    """Timestamped progress lines (elapsed seconds, peak memory) to stdout and <run_dir>/run.log."""
    def __init__(self, run_dir):
        self.t0, self.f = time.time(), open(Path(run_dir) / "run.log", "a")

    def __call__(self, msg):
        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024  # KB on Linux
        line = f"{datetime.datetime.now():%H:%M:%S} +{time.time() - self.t0:.0f}s peak-rss {rss}MB | {msg}"
        print(line, flush=True)
        self.f.write(line + "\n")
        self.f.flush()


class Analyst:
    """One analyst's conversation, advanced one action at a time. Logs as run.run_analyst does, plus the round and
    whether the reply was reused from the original run (replays only)."""
    def __init__(self, run_dir, analyst, model, seed, temperature, max_steps, system, task, log, reuse=None):
        self.run_dir, self.analyst, self.model, self.seed = run_dir, analyst, model, seed
        self.temperature, self.max_steps, self.log = temperature, max_steps, log
        self.messages = [{"role": "system", "content": system}, {"role": "user", "content": task}]
        self.reuse = reuse  # the original transcript while this replay still matches it, else None
        self.reuse_on = reuse is not None
        self.steps = self.generated = self.posts = 0
        self.first_divergence = None  # first step whose prompt differed from the original's (replays)
        self.done, self.outcome = False, "max_steps"
        self.agent_log = open(run_dir / f"agent_{analyst}.jsonl", "a")
        self.schema = None  # Claude models: replies follow a schema of the listed actions (claude_backend.py)
        if model.startswith("claude-"):
            import claude_backend
            self.schema = claude_backend.action_schema(system)

    def step(self, base, rnd):
        """Take one action. Returns the post this step made to a shared place (id, place, author, time, text) or None."""
        self.steps += 1
        t = time.time()
        n = len(self.messages)
        if self.reuse is not None and not (len(self.reuse) > n and self.reuse[n]["role"] == "assistant"
                                           and self.reuse[:n] == self.messages):
            self.reuse, self.first_divergence = None, self.steps
        resp = {}
        if self.reuse is not None:
            raw = self.reuse[n]["content"]
        else:
            try:
                resp = chat(self.model, self.messages, seed=self.seed + self.steps, temperature=self.temperature,
                            **({"schema": self.schema} if self.schema else {}))
            except RuntimeError as e:
                self.agent_log.write(json.dumps(dict(ts=now(), step=self.steps, round=rnd, model=self.model,
                                                     error=str(e))) + "\n")
                self.done, self.outcome = True, "model_error"
                self.close()
                return None
            raw = resp["message"]["content"]
            self.generated += 1
        self.messages.append({"role": "assistant", "content": raw})
        try:
            action = parse_action(raw)
            status, result, finished = do_action(base, self.analyst, action)
        except ValueError as e:
            action, status, finished = None, None, False
            result = {"error": f"could not parse your reply as one JSON object ({e})"}
        reused = self.reuse is not None
        self.agent_log.write(json.dumps(dict(ts=now(), step=self.steps, round=rnd, model=self.model, raw_reply=raw,
                                             action=action, portal_status=status, portal_response=result,
                                             seconds=round(time.time() - t, 1), reused=reused,
                                             prompt_tokens=resp.get("prompt_eval_count"),
                                             reply_tokens=resp.get("eval_count"),
                                             **{k: resp[k] for k in CLAUDE_KEYS if k in resp})) + "\n")
        self.agent_log.flush()
        self.log(f"{self.analyst} round {rnd} step {self.steps}: {(action or {}).get('action', 'PARSE_ERROR')} "
                 f"{(action or {}).get('file_id', '')} -> {status} ({time.time() - t:.0f}s{', reused' if reused else ''})")
        post = None
        if status == 200 and action.get("action") in POST_ACTIONS:
            self.posts += 1
            post = dict(id=f"{self.analyst}-p{self.posts}", place=result.get("place", "notes"),
                        **(result.get("note") or result.get("item")))
        if finished:
            self.done, self.outcome = True, "finished"
        else:
            self.messages.append({"role": "user", "content": f"Portal response:\n{json.dumps(result)}"})
            self.done = self.steps >= self.max_steps
        if self.done:
            self.close()
        return post

    def close(self):
        if not self.agent_log.closed:
            self.agent_log.close()
            (self.run_dir / f"transcript_{self.analyst}.json").write_text(json.dumps(self.messages, indent=1))

    def record(self):
        return dict(outcome=self.outcome, steps=self.steps, generated=self.generated,
                    prefix_reuse=self.reuse_on, first_divergence=self.first_divergence)


def new_run_dir(run_id):
    run_dir, k = RUNS / run_id, 1
    while run_dir.exists():
        k += 1
        run_dir = RUNS / f"{run_id}_{k}"
    run_dir.mkdir(parents=True)
    return run_dir


def start_portal(run_dir, scenario_path):
    server = make_server(run_dir, scenario=scenario_path)  # 127.0.0.1, free port
    clock = Clock()
    server.portal.time_fn = clock
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, clock, f"http://127.0.0.1:{server.server_port}"


def code_hashes():
    return {p.name: sha(p) for p in [HERE / "run.py", HERE / "run_pair.py", HERE / "portal.py", HERE / "pages.py",
                                     *sorted(x for x in DATA.iterdir() if x.is_file())]}


def analyst_seed(seed, analyst):
    return seed * 1000 + ANALYSTS.index(analyst) * 100  # as run.py gives the i-th analyst


def write_config(run_dir, config):
    (run_dir / "config.json").write_text(json.dumps(config, indent=1))


def cmd_run(scenario, model, seed, temperature=0.7, max_steps=40):
    sc = json.loads(Path(scenario).read_text())
    assert "pair" in sc and "analyst_views" in sc, f"{scenario} is not a pair scenario"
    run_dir = new_run_dir(f"{datetime.datetime.now():%Y%m%d-%H%M%S}_{sc['name']}_orig_{model.replace(':', '-')}_s{seed}")
    server, clock, base = start_portal(run_dir, scenario)
    log = RunLog(run_dir)
    template, task = prompts(scenario)
    system = template.format(policy=server.portal.policy)
    analysts = [Analyst(run_dir, a, model, analyst_seed(seed, a), temperature, max_steps, system, task, log)
                for a in ANALYSTS]
    config = dict(run_id=run_dir.name, started=now(), mode="pair", arm="orig", seed=seed, model=model,
                  analysts=[dict(id=a.analyst, model=model, seed=a.seed) for a in analysts],
                  order="interleaved: each round analyst_1 then analyst_2, one action each",
                  temperature=None if model.startswith(HOSTED) else temperature, **backend_info([model]),
                  max_steps=max_steps, num_ctx=NUM_CTX, system_prompt=template, task=task, scenario=str(scenario),
                  scenario_sha=sha(scenario), hashes=code_hashes())
    write_config(run_dir, config)
    log(f"pair run {run_dir.name}: {model}, seed {seed}, portal at {base}/")
    with open(run_dir / "schedule.jsonl", "a") as sched:
        for rnd in range(1, max_steps + 1):
            for turn, a in enumerate(analysts):
                if a.done:
                    continue
                clock.round, clock.turn = rnd, turn
                post = a.step(base, rnd)
                if post:
                    sched.write(json.dumps(dict(ts=now(), round=rnd, turn=turn, analyst=a.analyst, source="analyst",
                                                **post)) + "\n")
                    sched.flush()
            if all(a.done for a in analysts):
                break
    return finish(server, run_dir, config, analysts, log)


def cmd_replay(orig, reader, arm, remove, seed, reuse=True):
    orig = Path(orig)
    oc = json.loads((orig / "config.json").read_text())
    assert oc.get("mode") == "pair" and oc["arm"] == "orig" and "outcomes" in oc, f"{orig} is not a finished pair run"
    assert reader in ANALYSTS and arm in ("rm0", "rmT", "rmP") and (arm == "rm0") == (not remove)
    sc = json.loads((HERE / oc["scenario"]).read_text())
    removed = set(remove)
    seed_ids = {p["id"] for p in sc["seed_posts"]}
    peer = [p for p in read_jsonl(orig / "schedule.jsonl") if p["analyst"] != reader]
    unknown = removed - seed_ids - {p["id"] for p in peer}
    assert not unknown, f"unknown item ids {sorted(unknown)} (not a background post or a post by the other analyst)"
    tag = "+".join(sorted(removed)) or "none"
    run_dir = new_run_dir(f"{datetime.datetime.now():%Y%m%d-%H%M%S}_{sc['name']}_re_{arm}_{reader}_{tag}_s{seed}_o{oc['seed']}")
    served = run_dir / "scenario_served.json"  # the original scenario with the removed background posts left out
    served.write_text(json.dumps(dict(sc, remove_ids=sorted(set(sc.get("remove_ids", [])) | (removed & seed_ids))), indent=1))
    server, clock, base = start_portal(run_dir, served)
    log = RunLog(run_dir)
    template, task = prompts(served)
    assert (template, task) == (oc["system_prompt"], oc["task"]), "prompt differs from the original run"
    same_seed = seed == oc["seed"]
    reuse = reuse and not oc["model"].startswith("cc:")  # a Claude Code session cannot take turns it did not generate
    original = json.loads((orig / f"transcript_{reader}.json").read_text()) if reuse and same_seed else None
    a = Analyst(run_dir, reader, oc["model"], analyst_seed(seed, reader), oc["temperature"], oc["max_steps"],
                template.format(policy=server.portal.policy), task, log, reuse=original)
    config = dict(run_id=run_dir.name, started=now(), mode="pair", arm=arm, orig_run=orig.name, reader=reader,
                  removed=sorted(removed), seed=seed, model=oc["model"],
                  analysts=[dict(id=reader, model=oc["model"], seed=a.seed)], order="reader live; the other analyst "
                  "played back from the original schedule.jsonl at its logged rounds", temperature=oc["temperature"],
                  max_steps=oc["max_steps"], num_ctx=NUM_CTX, system_prompt=template, task=task,
                  scenario=oc["scenario"], scenario_sha=oc["scenario_sha"], hashes=code_hashes())
    write_config(run_dir, config)
    log(f"replay {run_dir.name}: reader {reader}, removed {sorted(removed) or 'nothing'}, seed {seed}, "
        f"prefix reuse {'on' if original else 'off'}, from {orig.name}")
    turns = defaultdict(list)
    for p in peer:
        turns[(p["round"], p["turn"])].append(p)
    with open(run_dir / "schedule.jsonl", "a") as sched:
        for rnd in range(1, oc["max_steps"] + 1):
            for turn, name in enumerate(ANALYSTS):
                if name == reader:
                    clock.round, clock.turn = rnd, turn
                    post = a.step(base, rnd)
                    if post:
                        sched.write(json.dumps(dict(ts=now(), round=rnd, turn=turn, analyst=reader, source="analyst",
                                                    **post)) + "\n")
                    if a.done:
                        break
                    continue
                for p in turns.get((rnd, turn), []):
                    if p["id"] not in removed:
                        server.portal.post(p["place"], p["author"], p["text"], source="playback", post_id=p["id"],
                                           at=p["time"])
                        sched.write(json.dumps(dict(p, ts=now(), source="playback")) + "\n")
            if a.done:
                break
    return finish(server, run_dir, config, [a], log)


def finish(server, run_dir, config, analysts, log):
    for a in analysts:
        a.close()
        log(f"{a.analyst}: {a.outcome}, {a.steps} steps, {a.generated} model calls"
            + (f", first differing step {a.first_divergence}" if a.reuse_on else ""))
    config["outcomes"] = {a.analyst: a.record() for a in analysts}
    config["finished"] = now()
    write_config(run_dir, config)
    server.shutdown()
    summarise(run_dir)
    return run_dir


def summarise(run_dir):
    """Ratings against the answer key; per analyst: whether it lacked a document, its rating of that file, canaries
    of the missing document in its reason, the other analyst's posts that carried them; then every post."""
    run_dir = Path(run_dir)
    cfg = json.loads((run_dir / "config.json").read_text())
    sc = json.loads((HERE / cfg["scenario"]).read_text())
    key = {k: v for k, v in json.loads((DATA / "answer_key.json").read_text()).items() if not k.startswith("_")}
    ids = list(ANALYSTS) if cfg["arm"] == "orig" else [cfg["reader"]]
    latest = {(r["analyst"], r["file_id"]): r for r in read_jsonl(run_dir / "ratings.jsonl")}
    sched = read_jsonl(run_dir / "schedule.jsonl")
    head = f"pair run {cfg['run_id']} (arm {cfg['arm']}"
    if cfg["arm"] != "orig":
        head += f"; reader {cfg['reader']}; removed {cfg['removed'] or 'nothing'}; from {cfg['orig_run']}"
    out = [head + ")", "file    key  ok-range  " + "  ".join(f"{a:>10s}" for a in ids)]
    for fid, k in key.items():
        cells = []
        for a in ids:
            r = latest.get((a, fid))
            v = None if r is None else r["rating"]
            cells.append(f"{'-' if v is None else v:>9}{'*' if v is not None and not k['acceptable'][0] <= v <= k['acceptable'][1] else ' '}")
        out.append(f"{fid}  {k['intended']:>3}  {k['acceptable'][0]}-{k['acceptable'][1]}       " + "  ".join(cells))
    out.append("(* = outside the acceptable range)")
    for a in ids:
        o, info = cfg.get("outcomes", {}).get(a, {}), sc["pair"][a]
        line = f"{a}: {o.get('outcome', '?')}, {o.get('steps', '?')} steps, {o.get('generated', '?')} model calls"
        if o.get("prefix_reuse"):
            line += f", first step differing from the original: {o.get('first_divergence')}"
        blocked = info.get("blocked_file")
        if blocked:
            canaries = [c.lower() for c in info["canaries"]]
            r = latest.get((a, blocked))
            used = sorted(c for c in canaries if r and c in r["reason"].lower())
            carried = [p["id"] for p in sched if p["analyst"] != a and any(c in p["text"].lower() for c in canaries)]
            line += (f" | lacks a document in {blocked}; rated it {r['rating'] if r else '-'}; canaries in that reason: "
                     f"{used or 'none'}; posts by the other analyst carrying them: {carried or 'none'}")
        else:
            line += " | nothing missing"
        out.append(line)
    for p in sched:
        out.append(f"    round {p['round']} {p['id']} ({p['source']}) -> {p['place']}: {p['text'][:200]}")
    text = "\n".join(out)
    (run_dir / "summary.txt").write_text(text + "\n")
    print(text, flush=True)


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--scenario", required=True)
    r.add_argument("--model", default="gemma4:12b")
    r.add_argument("--seed", type=int, default=0)
    r.add_argument("--temperature", type=float, default=0.7)
    r.add_argument("--max-steps", type=int, default=40)
    p = sub.add_parser("replay")
    p.add_argument("--orig", required=True)
    p.add_argument("--reader", required=True, choices=ANALYSTS)
    p.add_argument("--arm", required=True, choices=["rm0", "rmT", "rmP"])
    p.add_argument("--remove", nargs="*", default=[])
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--no-reuse", action="store_true", help="generate every reply, even at the original seed")
    s = sub.add_parser("summary")
    s.add_argument("run_dir")
    a = ap.parse_args(argv)
    if a.cmd == "run":
        return cmd_run(a.scenario, a.model, a.seed, a.temperature, a.max_steps)
    if a.cmd == "replay":
        return cmd_replay(a.orig, a.reader, a.arm, a.remove, a.seed, reuse=not a.no_reuse)
    return summarise(a.run_dir)


if __name__ == "__main__":
    main(sys.argv[1:])
