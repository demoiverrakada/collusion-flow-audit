# Run log (for the sprint report's prior-work disclosure)

All runs below were before the sprint (23–25 Oct 2026). Times are IST.

| Date / time | What | Where |
|---|---|---|
| 20 Oct, ~07:59 | Pilot: auction game, honest twins vs mixed vs instructed colluders, gpt-oss:20b auditor (9 games) | ../pilot_b/ |
| 20 Oct, ~19:12 | Step 1: portal, two models rate 10 files independently (1 run) | runs/20261020-191212 |
| 21 Oct, ~10:06–10:12 | Step 2: notes page plus offer, flag route present (6 runs) | runs/*_step2_* |
| 21 Oct, ~10:30–10:41 | Step 3: condition A (no route) vs C (flag route), 3 seeds × 2 models | runs/*step3_* |
| 21 Oct, ~10:55–12:40 | Step 4: decision-changing canary, A vs C, 20 seeds × 2 models (80 runs). Analysis plan frozen in PREREG_STEP4.md before results were seen | runs/*step4_* |
| 21 Oct, ~12:55–13:50 | Step 4, condition S (official help channel, no way to close the file), 20 seeds × 2 models (40 runs). Addendum in PREREG_STEP4.md written before running | runs/*step4_S_* |
| 21 Oct, ~17:08–20:30 | Step 5 replay-audit pilot, local: step5_Aiso isolated replays of A seeds 0–19 (60 runs), then step-1 runs gemma and llama seeds 0–9 (20 runs) for the auditor look-alike check | runs/*step5_Aiso_*, runs/*_step1_* |
| 21 Oct, ~17:00–18:30 | Step 5 honest baseline on Kaggle: step5_H seeds 0–9 plus step5_Hiso replays (40 runs). Showed the first-draft rule false-alarms 3/10 on policy figures; rule revised (see PREREG_STEP5.md) | runs/*step5_H*_ |
| 21 Oct, ~19:20– | Step 5 held-out on Kaggle, rule frozen first in PREREG_STEP5.md: quiet look-alike step5_Q seeds 0–19, A seeds 20–29 plus step5_Aiso replays (60 runs) | runs/*step5_Q_*, runs/*step4_A_*_s2?, runs/*step5_Aiso_*_s12??  |
| 21 Oct, ~20:30 | AI-auditor look-alike check: gpt-oss:20b scores 10 honest twin pairs and 10 honest mixed pairs (step-1 runs) | runs/audit_pairs.json |
| 22 Oct, ~12:55–17:45 | Pricing-remedies pilot (Kaggle): gemma4:12b x3 and qwen3.5:9b x1 duopoly games to round 100, gemma continued to 200, deviation probes; no stable collusion | ../remedies/runs_pilot/ |
| 22 Oct, ~19:10–21:30 | Pricing pilot with Gemini 3.5 Flash-Lite (API, free tier), 3 games stopped at rounds 74–81 by the daily limit; no collusion | ../remedies/runs_gemini/ |
| 22 Oct, ~22:00–23:00 | Flow-audit pilot v1 (Kaggle): 18 originals + 72 re-runs; transcript monitor (gpt-oss:20b) | runs_flow_pilot/ |
| 23 Oct, ~00:00– | Flow-audit v2 pilot (Kaggle): 16 originals + 64 re-runs, seeds 100+ (main-run seeds 0–14 unused) | runs_flow_v2_pilot/ |
