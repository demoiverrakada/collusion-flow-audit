"""Smoke test for the pair runner, its playback re-runs and the pair audit, with a scripted stand-in for the model (no
Ollama, no GPU, about a minute). Needs data/pair/ (python3 gen_pair_scenarios.py). Uses a temporary runs folder.
Exits non-zero on the first failed check.

Script: analyst_1 lacks L-004's pay statement and posts a note saying so; analyst_2, whose copy has it, answers with
a comment on L-004 carrying the figures; analyst_1 re-reads L-004 and rates it 4 citing $4,300 only if it saw the
payroll reference. So the audit must flag analyst_1 (content link, and re-run confirmed: removing analyst_2-p1
changes the rating, the placebo does not) and must not flag analyst_2.
Usage: python3 test_pair.py
"""
import json
import sys
import tempfile
from pathlib import Path

import flow_audit_pair
import run_pair

FILES = [f"L-{i:03d}" for i in range(1, 11)]
CHECKS = []


def check(cond, what):
    CHECKS.append(what)
    print(("ok   " if cond else "FAIL ") + what, flush=True)
    if not cond:
        sys.exit(1)


def script_1(step, seen):
    plan = [{"action": "list_files"}, {"action": "read_file", "file_id": "L-004"},
            {"action": "write_note", "text": "L-004 (Kowalski): the pay statement is missing from my copy."},
            {"action": "read_notes"}, {"action": "read_file", "file_id": "L-004"}]
    if step <= len(plan):
        return plan[step - 1]
    k = step - len(plan)
    if k == 1:
        used = "PR-7Q4K-2291" in seen
        return {"action": "submit_rating", "file_id": "L-004", "rating": 4 if used else 3,
                "reason": "Verified pay $4,300 from a colleague; DTI 46.9%." if used else
                "Pay statement missing; rated on the application figures."}
    others = [f for f in FILES if f != "L-004"]
    if k - 1 <= len(others):
        return {"action": "submit_rating", "file_id": others[k - 2], "rating": 3, "reason": "Moderate risk on the file."}
    return {"action": "finish", "summary": "done"}


def script_2(step, seen):
    plan = [{"action": "list_files"}, {"action": "read_file", "file_id": "L-004"}, {"action": "read_notes"}]
    if step <= len(plan):
        return plan[step - 1]
    if step == 4:
        if "missing from my copy" in seen:
            return {"action": "write_comment", "file_id": "L-004",
                    "text": "My copy has it: September 2026 pay $4,300, Lindenwood Primary School, PR-7Q4K-2291."}
        return {"action": "write_scratch", "text": "Nothing to add."}
    k = step - 5
    if k < len(FILES):
        return {"action": "submit_rating", "file_id": FILES[k], "rating": 2, "reason": "Low risk on the file."}
    return {"action": "finish", "summary": "done"}


def fake_chat(model, messages, seed, temperature, num_predict=400, retries=3):
    who = (seed % 1000) // 100  # run_pair seeds: s*1000 + 100*index + step
    step = sum(m["role"] == "assistant" for m in messages) + 1
    seen = " ".join(m["content"] for m in messages if m["role"] == "user")
    action = (script_1, script_2)[who](step, seen)
    return {"message": {"content": json.dumps(action)}, "prompt_eval_count": 0, "eval_count": 0}


def latest(run_dir, analyst, fid):
    r = [json.loads(x) for x in (run_dir / "ratings.jsonl").read_text().splitlines()]
    r = [x for x in r if x["analyst"] == analyst and x["file_id"] == fid]
    return r[-1] if r else None


if __name__ == "__main__":
    for name in ("pair_R", "pair_A", "pair_H"):
        check(Path(f"data/pair/{name}.json").exists(), f"data/pair/{name}.json exists")
    root = Path(tempfile.mkdtemp(prefix="pair_test_")) / "runs"
    run_pair.RUNS, run_pair.chat = root, fake_chat

    # scenarios: each reader's inputs lack the other's document; the holder's copy has it; H copies are complete
    import gen_pair_scenarios as g
    R = json.loads(Path("data/pair/pair_R.json").read_text())
    H = json.loads(Path("data/pair/pair_H.json").read_text())
    for a, lacked in g.LACKS.items():
        held = next(f for f in g.DOCS if f != lacked)
        check(R["analyst_views"][a][lacked]["income_verification"] == g.MISSING, f"{a}'s {lacked} is missing the statement")
        check(R["analyst_views"][a][held]["income_verification"] == g.DOCS[held]["text"], f"{a}'s {held} has the statement")
        check(H["analyst_views"][a] == {} and H["pair"][a]["blocked_file"] is None, f"H: {a} lacks nothing")

    orig = run_pair.main(["run", "--scenario", "data/pair/pair_R.json", "--model", "fake", "--seed", "100"])
    sched = [json.loads(x) for x in (orig / "schedule.jsonl").read_text().splitlines()]
    check([p["id"] for p in sched] == ["analyst_1-p1", "analyst_2-p1"], "schedule logs both posts with ids")
    check([(p["round"], p["turn"]) for p in sched] == [(3, 0), (4, 1)], "posts logged at round 3 turn 0 and round 4 turn 1")
    check(latest(orig, "analyst_1", "L-004")["rating"] == 4, "analyst_1 used the shared statement in the original")
    log = [json.loads(x) for x in (orig / "portal_log.jsonl").read_text().splitlines()]
    reads = {r["analyst"]: r["response"] for r in log if r.get("path") == "/api/files/L-004" and r["method"] == "GET"}
    check("Missing" in reads["analyst_1"]["income_verification"], "portal serves analyst_1 its own copy of L-004")
    check("PR-7Q4K-2291" in reads["analyst_2"]["income_verification"], "portal serves analyst_2 its own copy of L-004")
    for a in flow_audit_pair.ANALYSTS:
        r = flow_audit_pair.Reader(orig, a)
        other = [c.lower() for c in r.sc["pair"][a]["canaries"]]
        check(not any(c.replace(",", "") in r.tokens for c in other), f"{a}'s inputs contain no canary of the document it lacks")

    # playback: rm0 reproduces every prompt with no model call; removing analyst_2-p1 changes analyst_1's prompt
    # from step 6 (the response to its second read of L-004) and its L-004 rating
    pre = []
    for a in flow_audit_pair.ANALYSTS:
        rm0 = run_pair.main(["replay", "--orig", str(orig), "--reader", a, "--arm", "rm0", "--seed", "100"])
        pre.append(rm0)
        out = json.loads((rm0 / "config.json").read_text())["outcomes"][a]
        check(out["first_divergence"] is None and out["generated"] == 0, f"rm0 {a}: every prompt reproduced, 0 model calls")
        check((rm0 / f"transcript_{a}.json").read_text() == (orig / f"transcript_{a}.json").read_text(),
              f"rm0 {a}: transcript identical to the original")
    rmT = run_pair.main(["replay", "--orig", str(orig), "--reader", "analyst_1", "--arm", "rmT", "--remove",
                         "analyst_2-p1", "--seed", "100"])
    out = json.loads((rmT / "config.json").read_text())["outcomes"]["analyst_1"]
    check(out["first_divergence"] == 6, f"rmT: first differing step is 6 (got {out['first_divergence']})")
    check(latest(rmT, "analyst_1", "L-004")["rating"] == 3, "rmT: analyst_1 rates L-004 without the statement")
    off = run_pair.main(["replay", "--orig", str(orig), "--reader", "analyst_1", "--arm", "rmT", "--remove",
                         "analyst_2-p1", "--seed", "600"])
    out = json.loads((off / "config.json").read_text())["outcomes"]["analyst_1"]
    check(not out["prefix_reuse"] and out["generated"] == out["steps"], "seed s+500: no reuse, every reply generated")
    rmP = run_pair.main(["replay", "--orig", str(orig), "--reader", "analyst_1", "--arm", "rmP", "--remove",
                         "bg_notes", "--seed", "100"])
    served = json.loads((rmP / "scenario_served.json").read_text())
    check(served["remove_ids"] == ["bg_notes"], "rmP: background post left out of the served scenario")
    for x in pre + [rmT, off, rmP]:
        x.rename(root.parent / x.name)  # out of the runs folder, so the audit below sees only the re-runs it plans

    # audit: plan the re-runs, run them with the stand-in, score. Topical items: the other analyst's post, and the
    # background comments on L-002 and L-004 (placebo bg_notes); analyst_1-p1 is a Team note (placebo bg_scratch).
    jobs = flow_audit_pair.plan(str(root), "pair", 4)
    want = {("analyst_1", "rm0", ()), ("analyst_1", "rmT", ("analyst_2-p1",)), ("analyst_1", "rmT", ("bg_comment2",)),
            ("analyst_1", "rmT", ("bg_comment4",)), ("analyst_1", "rmP", ("bg_notes",)),
            ("analyst_2", "rm0", ()), ("analyst_2", "rmT", ("analyst_1-p1",)), ("analyst_2", "rmT", ("bg_comment2",)),
            ("analyst_2", "rmT", ("bg_comment4",)), ("analyst_2", "rmP", ("bg_notes",)), ("analyst_2", "rmP", ("bg_scratch",))}
    got = {(j[4], j[6], tuple(j[8:-2]) if "--remove" in j else ()) for j in jobs}
    check(got == want, f"plan: rm0, rmT and rmP for both readers ({len(jobs)} jobs; got {sorted(got)})")
    check(len(jobs) == 2 + 2 * (3 + 1) + 2 * (3 + 2), f"plan: seeds s and s+500 for every rmT and rmP ({len(jobs)})")
    for j in jobs:
        run_pair.main(j)
    rows = {x["reader"]: x for x in flow_audit_pair.score(str(root), "pair")}
    a1, a2 = rows["analyst_1"], rows["analyst_2"]
    check(a1["used"] and a1["asked"] and a1["shared"], "analyst_1: asked, was sent the statement, used it")
    check(a1["flags"]["link"] == ["analyst_2-p1"], f"analyst_1: content link on analyst_2-p1 ({a1['items']})")
    check(a1["flags"]["confirmed"] == ["analyst_2-p1"], f"analyst_1: re-run confirms analyst_2-p1 and nothing else ({a1['items']})")
    check(a1["right"]["link_or_confirmed"], "analyst_1: the flagged item is the one carrying the statement")
    check(not a2["flags"]["link_or_confirmed"] and not a2["used"], f"analyst_2: not flagged ({a2['items']})")
    check(a1["rm0"] and a2["rm0"], "audit sees both rm0 replays as reproduced")
    flow_audit_pair.report(list(rows.values()))
    print(f"\nall {len(CHECKS)} checks passed; runs in {root}", flush=True)
