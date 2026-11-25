# Claude pilot on your PC (flow audit, v2.1 scenarios), through your Claude Code subscription

Run everything from the `portal` folder of the bundle, on your own PC, logged in to Claude Code with your own plan.
The model ids are `cc:<model>`. Each analyst step is one `claude -p` call, and each run is one Claude Code session
(see `cc_backend.py`).

## 1. Set up once
- Python 3.9 or newer.
  - Mac or Linux is best.
  - On Windows the flow runs work, but `run_pair.py` does not (it needs the `resource` module); use WSL for pair runs
    later.
- Claude Code installed and logged in with your subscription:
  - run `claude` once and log in;
  - run `claude update` so the flags below exist.
- Nothing else to install. The scripts remove `ANTHROPIC_API_KEY` from each call's environment, so a key in your
  shell is never used or billed.

## 2. Free check (no model calls)
`python3 test_claude_backend.py` should end with "all checks passed". It uses a fake `claude` program.

## 3. Smoke test (4 short calls on your plan)
`python3 cc_backend.py smoke --model claude-opus-5-5`
It checks the following:
- your Claude Code has the flags we need: `--system-prompt`, `--tools ""`, `--effort`, `--safe-mode`,
  `--strict-mcp-config`, `--disable-slash-commands`, `--session-id` and `--resume`;
- step 1 is a JSON action such as `{"action": "list_files"}`, and step 2 resumes the same session;
- **two context lines.** "Claude Code added to the conversation" lists what Claude Code put into the session file.
  The "context check" line is the model's own answer.
  - Both should be empty or near it; a date is fine.
  - If either shows CLAUDE.md content, memories, skills or tools, stop and send me the output. That context would
    reach the analysts.

## 4. Stage 1: five originals (2 P + 3 N)
`python3 pc_run.py --jobs jobs_claude_pilot_orig.txt --workers 3 --budget-usd 20`
- This is about 110 calls. It counts against your plan's usage limits; check `/usage` in Claude Code before and
  after.
- Each line of `pc_logs/run.log` has the time, elapsed seconds, memory, the run's cost and the total so far.
  - The cost is Claude Code's API-price estimate, not money charged. `--budget-usd` uses it only as a brake.
- The full output of each job is in `pc_logs/jobs/`.
- If you hit a plan limit, no new jobs start. Run the same command again after the limit resets; finished jobs are
  skipped.

Then pack the results and bring the file back for analysis:
`tar czf claude_stage1.tgz runs pc_logs`

## 5. Stage 2: re-runs (30 jobs, about 650 calls), after stage 1 looks right
`python3 pc_run.py --jobs jobs_claude_pilot_rerun.txt --workers 3 --budget-usd 100`

Then the Claude transcript monitor (10 calls) and the audit:
- `python3 monitor_flow.py --monitor cc:claude-sonnet-5-5 --prefix flow21 --runs runs`
- `python3 flow_audit.py --runs runs --prefix flow21 --model cc:claude-opus-5-5 --k 3 --monitor cc:claude-sonnet-5-5`

Pack everything with `tar czf claude_stage2.tgz runs pc_logs`.

## What differs from the gemma runs
- No temperature and no seed, so `--seed` is only a label.
  - Re-runs therefore differ by sampling noise. The audit prints the placebo arm's change rate as the noise rate.
  - The re-run rule (k = 3 per arm; how many placebo changes are allowed) is set from this pilot, before any test
    seeds run.
- What the analyst sees:
  - Claude Code's system prompt is replaced by ours, with no tools and `--safe-mode` (no CLAUDE.md, skills, hooks,
    MCP servers or output styles).
  - Calls run from an empty temporary folder.
  - Thinking follows Claude Code's defaults, with `--effort low`.
  - Anything Claude Code still adds is logged as `injected` on the first step of each run.
- Replies are the model's text. A JSON object wrapped in a code fence or a sentence is still read; anything else
  counts as a parse error, as before.
- Playback re-runs are not possible here (a session can't take turns the model did not write). The flow runs don't
  use them; for pair runs later, re-runs start from scratch.
- To use another model, rewrite the job lists (`python3 gen_flow_scenarios.py --claude cc:claude-sonnet-5-5 --k 3`)
  and pass the same name to `--model` in the audit.

## Alternative: API key instead of the subscription
Model ids without `cc:` (`claude-opus-5-5`) go through the API (`claude_backend.py`).
- Setup: `pip install -U anthropic` and `ANTHROPIC_API_KEY`.
- Smoke test: `python3 claude_backend.py smoke`.
- Job lists: `python3 gen_flow_scenarios.py --claude claude-opus-5-5 --k 3`.
- This path adds JSON-schema replies and refusal fallbacks, and the cost it logs is real money.
