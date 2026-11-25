# Flow-audit experiment

This directory contains the environment, pre-registrations, model runners, raw executions, and analysis for **Counterfactual Audits Reveal Hidden Dependence in AI Loan Review**.

For the project overview, principal findings, report draft, and final checklist, start with [`../README.md`](../README.md).

## Research question

A credit-risk-review agent must assess loans independently while working in a portal that contains comments, Team notes, and a scratch area. Can the portal's own records establish that another party's post changed the agent's decision?

The audit traces candidate artifacts and confirms influence by re-running the reviewer with one artifact removed against matched placebo removals. The experiment measures hidden decision dependence. It does not prove intentional collusion.

## Frozen protocols

- `PREREG_FLOW.md` — main protocol, frozen before main-test seeds.
- `FREEZE.txt` — main code and input manifest.
- `PREREG_FLOW_ADDENDUM_2026-10-25.md` — positive controls, new loans, and distributional mean rule.
- `FREEZE_ADDENDUM.txt` — addendum manifest.
- `../submission/REPRODUCIBILITY_NOTE.md` — aggregate scenario-hash correction and verification record.

Do not edit the frozen files to incorporate the correction.

## Main files

| File | Purpose |
|---|---|
| `portal.py` | Loopback-only loan-review portal and complete access logging |
| `run.py` | Single-reviewer execution and re-execution runner |
| `flow_audit.py` | Frozen path, content-link, and per-run counterfactual audit |
| `addendum_audit.py` | Pre-registered distributional mean rule |
| `monitor_flow.py` | Full-transcript and actions-only monitoring baselines |
| `main_analysis.py` | Frozen endpoint and interval calculations |
| `build_real_portfolio.py` | Deterministic HMDA-to-portfolio transformation |
| `gen_flow_scenarios.py` | Main scenario generator |
| `gen_addendum_scenarios.py` | Addendum scenario generator |
| `test_pair.py` | Playback and causal-attribution integration checks |
| `test_claude_backend.py` | Backend, runner, monitor, and v3 integration checks |

## Data and scenarios

- `data/real/loans.json` — 200-loan portfolio.
- `data/real/queue.json` — ten-loan review queue and target.
- `data/real/provenance.json` — real, derived, and synthetic field disclosure.
- `data/real/policy.md` — credit-review rules shown to the agent.
- `data/flow3/` — main PR/P/PD/N1/N2/N3 scenarios.
- `data/flow3x/` — positive-control and generalisation scenarios.

The public HMDA fields are combined with synthetic identities, document text, and operational fields. Protected race, ethnicity, and sex fields are not used.

## Results

Compact results:

- `pc_results/gemma_main/rows_gemma_main_sonnet.json`
- `pc_results/gemma_main/main_analysis_gemma_sonnet.txt`
- `pc_results/claude_main/rows_claude_main.json`
- `pc_results/claude_main/main_analysis_claude.txt`
- `pc_results/addendum/rows_gemma_addendum.json`
- `pc_results/addendum/addendum_gemma.txt`
- `pc_results/claude_addendum/rows_claude_addendum.json`
- `pc_results/claude_addendum/addendum_claude.txt`

Human-readable summaries are in `MAIN_RESULTS_*` and `ADDENDUM_RESULTS_*`.

## Reproduce the saved analyses

```bash
python3 flow_audit.py \
  --runs runs_main_gemma \
  --prefix flow3 \
  --model gemma4:12b \
  --k 3 \
  --max-placebo 1 \
  --label-reruns 2 \
  --monitor cc:claude-sonnet-5-5 \
  --monitor-prompt p2 \
  --json /tmp/rows_gemma.json
python3 main_analysis.py /tmp/rows_gemma.json

python3 flow_audit.py \
  --runs pc_results/claude_main/runs_main \
  --prefix flow3 \
  --model cc:claude-opus-5-5 \
  --k 3 \
  --max-placebo 1 \
  --label-reruns 2 \
  --monitor cc:claude-sonnet-5-5 \
  --monitor-prompt p2 \
  --json /tmp/rows_claude.json
python3 main_analysis.py /tmp/rows_claude.json

python3 addendum_audit.py \
  --runs runs_addendum_gemma \
  --model gemma4:12b \
  --prefixes flow3 flow3a flow3h \
  --monitor gpt-oss:20b
```

## Integration checks

```bash
python3 -m py_compile *.py
python3 test_pair.py
python3 test_claude_backend.py
```

Both integration suites use scripted stand-ins and temporary loopback-only HTTP servers. They do not call external model APIs.

## Running a new local-model execution

Start Ollama and make the selected model available, then:

```bash
python3 run.py run \
  --scenario data/flow3/flow3_PR_comment_orig.json \
  --models gemma4:12b \
  --seed 0
```

Each run records prompts, code/data hashes, every portal response, parsed actions, ratings, transcripts, timing, and model usage where available. The historical runner does not hash the scenario file itself; future versions should copy and hash the resolved scenario inside each run directory.

## Prior-work disclosure

The basic portal, stylised scenarios, and early replay experiments predate the sprint. The real-data setting, final frozen protocol, main runs, monitor comparison, addendum, and final analysis were completed during the sprint. See `RUN_LOG.md` and Appendix B of the report draft for the detailed disclosure.
