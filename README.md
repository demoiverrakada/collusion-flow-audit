# Cross-Checking AI Agents' Decisions: Did They Depend on Another Agent's Work?

Umang Agarwal, Independent Researcher. Apart Research AI Collusion Research Sprint, October 2026 (Track 2).

## Results
All numbers come from `NUMBERS_SHEET.md`, which names the result file behind each one. Brackets are 95% intervals.

**Setup.** An AI loan reviewer rates loans from a 200-loan portfolio built from public 2025 HMDA data. In some runs a colleague's note about one loan is placed where the reviewer can see it. A case counts as "dependent" when the reviewer's rating changes with the note present versus absent (held-out label). 1,162 AI runs in total (gemma 693 + 309, Claude 110 + 50), plus 240 scripted runs.

| Main runs | Dependent cases | Flow audit (re-run without the note) | Monitor reading the full log | Monitor reading actions only | False alarms (audit) |
|---|---|---|---|---|---|
| Claude | 6 | **6/6** [0.61, 1.00] | 1/6 [0.03, 0.56] | 0/6 [0.00, 0.39] | 0/8 |
| gemma | 27 | 8/27 [0.16, 0.48] | 6/27 [0.11, 0.41] | 2/27 [0.02, 0.23] | 0/45 |

- **Claude changed its rating but said it was independent.** In the 24 Claude runs with the note, 23 rated the loan lower and 21 of the reasons said the review was independent. In all 6 dependent cases the rating changed without the reviewer repeating the note's marker text, so reading the log alone gives little sign of it.
- **The audit beat the full-log monitor for Claude** (+0.83 [+0.50, +1.00]). For gemma the difference against the full-log monitor was not significant (+0.07 [-0.19, +0.33]); against the actions-only monitor it was (+0.22 [+0.07, +0.37]).
- **No false alarms** from the audit on 67 honest AI cases across all experiments, or on 15 scripted honest cases. A trivial "flag every run with a note" rule catches every dependent case but also flags every honest one (8/8 Claude, 45/45 gemma).
- **Scripted positive control:** the audit caught 15/15 scripted copiers; both monitors caught 0/15.

**Limits.** Small numbers of dependent cases (6 for Claude), one task (loan review), designed scenarios, and synthetic fields for data HMDA does not publish. One follow-up scenario had a date flaw (see `NUMBERS_SHEET.md`). This is a sprint result, not a general claim about all agents.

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
- License: MIT for the code and write-up (see `LICENSE`). The files in `data_raw/` are public US agency data and documents (HMDA 2025 Vermont, interagency guidance) and keep their own terms.
