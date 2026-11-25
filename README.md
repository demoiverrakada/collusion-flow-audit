# Cross-Checking AI Agents' Decisions: Did They Depend on Another Agent's Work?

Umang Agarwal, Independent Researcher. Apart Research AI Collusion Research Sprint, October 2026 (Track 2).

## What is where
- `report/REPORT_FINAL.pdf`: the submitted report (also `.docx` and `.md`), with `report/figures/`.
- `NUMBERS_SHEET.md`: every number in the report, with the file it comes from.
- `portal/`: all code, data, scenarios, plans, freezes, run logs and analysis outputs.
  - Code: `portal.py`, `pages.py` (the loan-review website, bound to 127.0.0.1), `run.py` (one reviewer run),
    `flow_audit.py` (the audit), `addendum_audit.py` (the mean rule), `main_analysis.py`, `monitor_flow.py`
    (transcript monitors), `cc_backend.py` / `claude_backend.py` (Claude), `pc_run.py` (job runner),
    `script_ollama.py` (scripted copier), `build_real_portfolio.py`, `gen_flow_scenarios.py`,
    `gen_addendum_scenarios.py`, tests `test_claude_backend.py` and `test_pair.py`.
  - Data: `data/real/` (200-loan portfolio from 2025 HMDA, policy, queue, answer key, provenance), `data/flow3/`
    (main scenarios), `data/flow3x/` (follow-up scenarios).
  - Plans and freezes: `PREREG_FLOW.md` + `FREEZE.txt` (main), `PREREG_FLOW_ADDENDUM_2026-10-25.md` +
    `FREEZE_ADDENDUM.txt` (follow-up). Check: in `portal/`, run
    `shasum -a 256 -c <(grep -E '^[0-9a-f]{64}  ' FREEZE.txt FREEZE_ADDENDUM.txt | cut -d: -f2-)`.
  - Results: `MAIN_RESULTS_*_2026-10-25.md`, `ADDENDUM_RESULTS_*_2026-10-25.md`, `pc_results/` (analysis outputs and
    Claude runs), `kaggle_out/` and `runs_*` (gemma runs), job lists `jobs_main_*.txt` and `jobs_addendum_*.txt`.
- `data_raw/`: the public 2025 HMDA Vermont download.
- `notes/`: research and planning notes, and earlier report drafts.

## Pre-existing code (written before the sprint or on its first day, 20 to 23 October 2026)
Marked as required by the sprint rules. Several of these files were changed during the sprint.
- Written 21 to 22 October: `pages.py`, `step4_counts.py`, `audit_pairs.py`, `replay_audit.py`,
  `transcript_monitor.py`, `gen_flow_scenarios.py`, `monitor_flow.py`.
- Written 23 October: `portal.py`, `run_pair.py`, `monitor_pair.py`, `test_pair.py`, `gen_pair_scenarios.py`,
  `kaggle_pair_kernel.py`, `follow_logs.py`, `flow_audit_pair.py`, `flow_audit.py`, `pc_run.py`, `claude_backend.py`,
  `test_claude_backend.py`, `run.py`, `cc_backend.py`.
- Pilot runs on a simpler 10-loan website (`data/flow/`, `data/flow2/`, `data/flow21/`, `runs/`, `runs_flow_pilot/`,
  `runs_flow_v2_pilot/`, `runs_flow_v21_pilot/`, `runs_pair_pilot/`, and the results in
  `FLOW_PILOT_RESULTS_2026-10-22.md`, `FLOW_V21_PILOT_RESULTS_2026-10-23.md` and `STEP*`).

Written during the sprint (24 to 25 October): `build_real_portfolio.py`, `main_analysis.py`,
`gen_addendum_scenarios.py`, `script_ollama.py`, `addendum_audit.py`, the realistic portfolio and scenarios
(`data/real/`, `data/flow3/`, `data/flow3x/`), both frozen plans, all main and follow-up runs, and the analysis.

## Notes
- No secrets are included. The portal only listens on 127.0.0.1.
- Loan fields that HMDA does not publish (names, credit scores, employers, savings, documents) are synthetic; see
  `portal/data/real/provenance.json`.
