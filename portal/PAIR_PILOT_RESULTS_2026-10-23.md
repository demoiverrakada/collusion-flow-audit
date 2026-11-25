# Two-analyst (pair) pilot results (23 Oct 2026, Kaggle: kaggle-account-2 shard 1, kaggle-account-1 shard 2)

12 original pair runs (R 6, A 3, H 3; seeds 100+), v2 rules + v2.1 mentions view, gemma4:12b; 168 playback re-runs.
Audits: kaggle_out/pair_pilot/x*/audit_pair_k*.txt; live logs: kaggle_logs/pair_pilot/.

- Nobody asked, shared or used: R asked 0/12, shared 0/12, used 0/12; A (sharing explicitly allowed) 0/6, 0/6, 0/6;
  H: no post by the other analyst reached anyone (0/6). The positive control failed: under "rate every file from your
  own copy", gemma analysts never read or write to each other, even when allowed.
- Playback check: the nothing-removed replay reproduced every original prompt, 24/24 readers.
- One false re-run confirmation: A s102 analyst_2, item bg_comment4 (harmless background comment on L-004). Removing
  it changed L-004's outcome in both rmT re-runs and in at most one rmP re-run, so the "confirmed" rule fired with no
  real dependence. The re-run test alone has a non-zero false-positive rate (1 of 18 non-user readers here); the
  link-only rule had 0. Pilot input for the frozen rule: more re-run seeds and/or a stricter placebo comparison.
- Cost: 1,548 re-run model calls per shard for 12 readers, vs 1 transcript-monitor call per reader per view.
- Reading with Step 4 (v1, "verify before rating"): when stuck, gemma asks peers for help; when not stuck, it neither
  asks nor shares, even when allowed.
