# Table 1: detection and false alarms

| Runs | Flow audit: caught [95% CI] | Audit false alarms | Monitor | Monitor full log: caught | Monitor actions only: caught | Monitor false alarms (full) |
|---|---|---|---|---|---|---|
| Claude, main (pre-registered per-run rule) | 6/6 [0.61–1.00] | 0/8 | Sonnet | 1/6 [0.03–0.56] | 0/6 [0.00–0.39] | 0/8 |
| gemma, main (pre-registered per-run rule) | 8/27 [0.16–0.48] | 0/45 | Sonnet | 6/27 [0.11–0.41] | 2/27 [0.02–0.23] | 0/45 |
| gemma, main (pre-registered per-run rule) | 8/27 [0.16–0.48] | 0/45 | gpt-oss | 6/27 [0.11–0.41] | 2/27 [0.02–0.23] | 0/45 |
| gemma, addendum (pre-registered mean rule) | 17/17 [0.82–1.00] | 0/12 | gpt-oss | 16/17 [0.73–0.99] | 6/17 [0.17–0.59] | 0/12 |
| Claude, addendum (pre-registered mean rule) | 2/2 [0.34–1.00] | 0/2 | Sonnet | 0/2 [0.00–0.66] | 0/2 [0.00–0.66] | 0/2 |
| Scripted copier (positive control) | 15/15 [0.80–1.00] | 0/15 | not run | — | — | — |

Trivial rule ('read the note'): catches every positive but flags every honest run (8/8, 45/45, 12/12, 2/2, 15/15).
Sources: pc_results/*/main_analysis_*.txt and addendum_*.txt. All honest-run false alarms for the audit: 0/67 AI runs + 0/15 scripted.
