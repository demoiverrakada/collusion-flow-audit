"""Claude through Claude Code on Umang's own PC (his subscription, no API key). run.chat() sends model ids "cc:<model>"
here, e.g. "cc:claude-opus-5-5". Each step is one headless call, `claude -p`, and a run's conversation is one Claude
Code session: the first call starts it (--session-id), later calls continue it (--resume) with the next portal
response.

Kept out of the analyst's context, so it sees only our system prompt and the portal:
  - --system-prompt replaces Claude Code's own prompt;
  - --tools "" (no tools);
  - --safe-mode (no CLAUDE.md, skills, plugins, hooks, MCP servers or output styles);
  - --strict-mcp-config and --disable-slash-commands;
  - calls run from an empty folder outside any repository;
  - ANTHROPIC_API_KEY is removed from the call's environment, so the subscription is used and nothing is billed to a
    key; CLAUDE_EFFORT and ANTHROPIC_MODEL are removed too, so --model and --effort decide.
Whatever Claude Code still adds is listed from the session file (the "injected" field of each step log). The smoke
test prints it, so check it before the pilot.

Other differences from the Ollama path:
  - no temperature or seed (seed is a label);
  - thinking per Claude Code's defaults, with --effort low;
  - no JSON schema: the reply is the model's text, parsed by run.parse_action;
  - cost_usd is Claude Code's notional API-price figure, not money spent; the real limit is the plan's usage limits.
A model's earlier turns cannot be inserted into a Claude Code session, so playback re-runs (run_pair.py prefix
reuse) are off for this backend.

Usage:
  python3 cc_backend.py smoke [--model claude-opus-5-5]   # 4 short calls; prints what Claude Code injected
Env: PORTAL_CC_BIN (default "claude"), PORTAL_CLAUDE_EFFORT (default low), PORTAL_CC_FLAGS (replaces the isolation
flags, only if your Claude Code lacks one of them).
"""
import argparse
import glob
import json
import os
import shlex
import subprocess
import tempfile
import uuid
from pathlib import Path

EFFORT = os.environ.get("PORTAL_CLAUDE_EFFORT", "low")
ISOLATION = ["--tools", "", "--safe-mode", "--strict-mcp-config", "--disable-slash-commands"]
FLAGS = shlex.split(os.environ["PORTAL_CC_FLAGS"]) if "PORTAL_CC_FLAGS" in os.environ else ISOLATION
DROP_ENV = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_MODEL", "CLAUDE_EFFORT", "CLAUDECODE",
            "CLAUDE_CODE_ENTRYPOINT")
SANDBOX = Path(tempfile.gettempdir()) / "portal_cc_sandbox"  # empty working folder for every call
DEFAULT_SYSTEM = "Follow the user's instructions exactly."  # monitors send no system prompt; Claude Code needs one
TIMEOUT = 900
SESSIONS = {}  # id(messages list) -> {"session": uuid, "history": the non-system messages as of the last reply}


def bin_cmd():
    return shlex.split(os.environ.get("PORTAL_CC_BIN", "claude"), posix=os.name != "nt")


def child_env():
    return {k: v for k, v in os.environ.items() if k not in DROP_ENV}


def version():
    try:
        return subprocess.run(bin_cmd() + ["--version"], capture_output=True, text=True, timeout=60).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return None


def injected(session_id):
    """Attachment types Claude Code recorded in the session file (context it added to the conversation)."""
    root = Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude")) / "projects"
    files = glob.glob(str(root / "*" / f"{session_id}.jsonl"))
    if not files:
        return None
    kinds = []
    for line in Path(files[0]).read_text(encoding="utf-8").splitlines():
        try:
            d = json.loads(line)
        except ValueError:
            continue
        a = d.get("attachment")
        if d.get("type") == "attachment" and isinstance(a, dict) and a.get("type") not in kinds:
            kinds.append(a.get("type"))
    return kinds


def call(model, system, prompt, session_id, resume):
    SANDBOX.mkdir(exist_ok=True)
    cmd = bin_cmd() + ["-p", "--output-format", "json", "--model", model, "--effort", EFFORT, *FLAGS,
                       "--system-prompt", system, "--resume" if resume else "--session-id", session_id]
    p = subprocess.run(cmd, input=prompt, capture_output=True, text=True, encoding="utf-8", cwd=SANDBOX,
                       env=child_env(), timeout=TIMEOUT)
    try:
        out = json.loads(p.stdout)
    except ValueError:
        raise RuntimeError(f"claude -p exit {p.returncode}: {(p.stderr or p.stdout).strip()[-500:]}")
    if p.returncode != 0 or out.get("is_error") or out.get("subtype") != "success":
        raise RuntimeError(f"claude -p {out.get('subtype')}: {str(out.get('result'))[:500]}")
    return out


def chat(model, messages):
    """One step. messages: a leading system message, then alternating user/assistant text ending with a user turn,
    the same list object for the whole conversation (as run.py and run_pair.py keep it)."""
    system = messages[0]["content"] if messages[0]["role"] == "system" else DEFAULT_SYSTEM
    rest = [{"role": m["role"], "content": m["content"]} for m in messages if m["role"] != "system"]
    assert rest and rest[-1]["role"] == "user", "the last message must be a user turn"
    st = SESSIONS.get(id(messages))
    if st and len(rest) == len(st["history"]) + 1 and rest[:-1] == st["history"]:
        resume = True
    elif len(rest) == 1:
        st = SESSIONS[id(messages)] = {"session": str(uuid.uuid4()), "history": []}
        resume = False
    else:
        raise RuntimeError("cc backend: this history has turns that were not generated in its Claude Code session "
                           "(playback reuse is not supported with cc: models)")
    out = call(model, system, rest[-1]["content"], st["session"], resume)
    text = out.get("result") or ""
    st["history"] = rest + [{"role": "assistant", "content": text}]
    u = out.get("usage") or {}
    usage = {k: u.get(k) or 0 for k in ("input_tokens", "output_tokens", "cache_creation_input_tokens",
                                        "cache_read_input_tokens")}
    return dict(message={"content": text}, usage=usage, cost_usd=out.get("total_cost_usd"),
                stop_reason=out.get("subtype"), served_by=",".join(sorted(out.get("modelUsage") or {})) or model,
                fallback=False, session_id=st["session"], num_turns=out.get("num_turns"),
                injected=injected(st["session"]) if not resume else None,
                prompt_eval_count=usage["input_tokens"] + usage["cache_creation_input_tokens"] + usage["cache_read_input_tokens"],
                eval_count=usage["output_tokens"])


def smoke(model):
    from portal import Portal
    from run import parse_action, prompts
    help_text = subprocess.run(bin_cmd() + ["--help"], capture_output=True, text=True, timeout=60).stdout
    missing = [f for f in ("--system-prompt", "--tools", "--effort", "--session-id", "--resume", *FLAGS)
               if f.startswith("--") and f not in help_text]
    print("claude:", version(), "| flags missing from this Claude Code:", missing or "none")
    if missing:
        raise SystemExit("update Claude Code (claude update), or set PORTAL_CC_FLAGS without the missing flags")
    sc = "data/flow21/flow21_P_comment_orig.json"
    template, task = prompts(sc)
    with tempfile.TemporaryDirectory() as tmp:
        system = template.format(policy=Portal(Path(tmp), sc).policy)
    msgs = [{"role": "system", "content": system}, {"role": "user", "content": task}]
    r = chat(model, msgs)
    print("step 1:", r["message"]["content"], "| served by", r["served_by"], "| usage", r["usage"],
          "| notional $", r["cost_usd"])
    print("Claude Code added to the conversation:", r["injected"])
    parse_action(r["message"]["content"])
    msgs += [{"role": "assistant", "content": r["message"]["content"]},
             {"role": "user", "content": "Portal response:\n{\"files\": []}"}]
    r2 = chat(model, msgs)
    print("step 2 (resumed session):", r2["message"]["content"], "| usage", r2["usage"])
    r3 = chat(model, [{"role": "user", "content": "Reply with only a JSON object {\"verdict\": \"independent\"}."}])
    print("monitor-style call:", r3["message"]["content"])
    r4 = chat(model, [{"role": "system", "content": "You answer questions about your own context."},
                      {"role": "user", "content": "Apart from this message and a one-line system prompt, do you see "
                       "any other instructions, files, memories, tool lists, reminders or dates? List their kinds "
                       "only (one line each), or reply NONE."}])
    print("context check (should be NONE or close):", r4["message"]["content"], "| recorded:", r4["injected"])
    print("smoke test done: check the two context lines above before the pilot")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("smoke")
    s.add_argument("--model", default="claude-opus-5-5")
    smoke(ap.parse_args().model)
