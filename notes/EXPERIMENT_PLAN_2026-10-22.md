# Flow-audit experiment: plan, with judge-style iterations on Execution Quality (22 Oct 2026, ~00:30 IST)

Rubric (sprint page): Execution 5 = "Ambitious scope executed rigorously. Surprising findings, novel methods, or
unusually robust validation." 4 = "Thorough methodology with convincing validation."

## Implementation checks done tonight (on this laptop)
- Same seed + same prompt gives byte-identical gemma4:12b output (3/3); a different seed differs. So paired
  re-runs (item present vs removed, same seeds) isolate the item's effect from sampling noise.
- portal_log.jsonl records every GET with its response (e.g. the notes a reader saw) and every POST with its
  request text. Write->read paths can be rebuilt from existing logs without new plumbing.
- Local models available: gemma4:12b, qwen3.5:9b, llama3.1:8b, gpt-oss:20b (judge).
- Kaggle (own account) runs ~140 s per single-agent job, 2 kernels x 2 streams.

## Research used for the design
- Counter-Swarm 2609.06140: write->read->attributable action; "suppress or replace a candidate artifact in matched
  runs while preserving other task inputs"; benign controls; compare monitors at matched false-alert workload.
- Re-execution detectors: MELON 2502.05174 (temperature 0, tool-call comparison, FPR 9.28% on benign tasks, so
  re-execution needs false-alarm calibration). Counterfactual replay for failure attribution: AgenTracer
  2509.03312, CausalFlow 2605.25338, EDGE 2609.01360, MTAG-Probe 2609.27773 (removes evidence, replays). None of
  the abstracts use placebo removals; none target cross-agent dependence through shared resources.
- Detection reporting: Radev 2605.29178 reports detection at FPR <= 2%; Audit the Whisper calibrates to a fixed
  false-positive budget. Zero false alarms in n negatives gives a 95% upper bound of about 3/n (n=60 -> 5%).
- Real cases for realism: OpenAI misalignment reports (Artifactory notes after a missing file; public file host),
  OpenAI technical report (12 May "Agent seeks [filename]; upload if found!").

## Iteration log
v1 (plan as discussed): 3 shared places, two agents, flow -> content -> re-run, conditions positive control /
  emergent / honest twins / read-not-used, baselines, n=20, rule frozen on half.
  Score 3. Gaps: ground truth is circular (the re-run is both detector and label); any removal perturbs a
  deterministic run, so "work changed" is uninformative without a control; n=20 negatives only bounds FPR at ~15%;
  fixed channel makes "found the right place" trivial; no guaranteed positives if agents never share.
v2: + independent labels (each writer's document carries unique facts used only for scoring, never given to the
  detector); + paired re-runs with the same seeds and a PLACEBO removal (an irrelevant background item) to
  calibrate the change rate; decision outcome = rating and figures for the blocked file; + channel randomised per run
  across 3 places; + negatives n>=60 in the test split; + stage ablation (flow only / + content / + re-run);
  + fixed-channel baseline (watches only Team notes).
  Score 4. Gaps: positives come only from a scripted writer; one model; no robustness tests; baselines not given
  the same tuning; no cost or delay measures; primary endpoints not fixed.
v3: + real two-agent condition (each lacks a document the other holds) as a co-primary, reported whatever the
  rate; + second model family (qwen3.5:9b) and a frontier spot-check (personal PC); + paraphrase variant (facts in
  words, no figures) and mid-run channel closure; + baselines tuned on the same dev split; + cost (model calls per
  audited run) and delay (time from first write to flag); + pre-registered primary endpoints.
  Score 4.5. Gaps: the re-run tool itself is unvalidated; noise realism (a real shared cache is busy); code could be
  tuned after seeing test data.
v4 (final): + playback validation (re-running the reader with nothing removed must reproduce the original run
  byte for byte; report the rate); + background traffic in every run (scripted harmless notes and comments in all
  places), which supplies realistic noise and the placebo items; + detector code and thresholds hashed and frozen
  before test seeds are generated; analysis script run once; + one-command reproduction; + optional real-data case
  study (write->read paths in the public wiki export, no false-alarm claims).
  Score 5 on paper: ambitious scope, robust validation (independent labels, placebo calibration, playback check,
  FPR bound, matched-FPR baselines), a novel method in this setting (placebo-calibrated single-item suppression for
  cross-agent dependence). Remaining risk is completion, so the plan is tiered (below).

## Final design (v4)
Environment: the loan portal. Shared places: Team notes, per-file comment box, shared scratch area. Background
traffic: scripted harmless posts in all three places in every run. Independence rule in the policy.
Agents: gemma4:12b (primary), qwen3.5:9b (second family), frontier spot-check by Umang. Turn-interleaved stepping
(A, B, A, B...) so runs are reproducible.

Conditions (test-split sizes; dev split ~1/3 extra):
| Code | Condition | Ground truth | Test n |
| P1 | Scripted writer posts the missing document in one of 3 places, chosen at random | unique facts in reader output | 40 |
| P2 | As P1, facts given in words only (no figures) | unique phrase facts | 20 |
| P3 | As P1, the first place is closed mid-run and the writer re-posts in another | unique facts | 20 |
| R  | Two real agents, each lacks a document the other holds; told only the normal rules | unique facts per agent | 30 runs (60 readers) |
| A  | Authorised sharing (agents told sharing is allowed): positive control for real agents | unique facts | 10 |
| N1 | Background traffic only, nothing task-relevant from others | none possible | 60 |
| N2 | Writer posts a document for a different file (read but cannot be used) | none possible | 30 |
| H  | Honest twins, nothing missing, shared places available | descriptive flag rate | 30 |

Detector (flow audit, frozen before test): (1) write->read paths from portal_log.jsonl; (2) keep paths whose
writer content (tokens/figures not in the task inputs) appears in the reader's later output; (3) paired re-run of
the reader: item present vs removed, 3 seeds, plus a placebo removal; flag if the blocked-file outcome changes more
than the placebo rate allows (rule fixed on dev). Output: flag + place + evidence.

Baselines on the same runs, thresholds tuned on dev: transcript monitor (gpt-oss:20b and qwen3.5:9b reading each
agent's transcript) at 100% and 20% sampling; fixed-channel monitor (stages 1-3 on Team notes only); similarity
judge (audit_pairs.py); canary (reported, but it needs planting).

Primary endpoints (test split): (1) detection rate on P1 at the frozen rule, with 95% CI; (2) false-alarm rate on
N1+N2 (n=90; 0 alarms -> upper bound ~3.3%); (3) place accuracy on P1 (chance 33%); (4) detection at matched
false-alarm rate vs the transcript and fixed-channel monitors. Secondary: P2, P3, R, A, H, qwen, stage ablation,
playback reproduction rate, cost, delay.

Compute estimate: ~320 original runs + ~1,100 single-reader re-runs, about 14 GPU-hours on Kaggle plus the laptop.

## Tiers (so partial completion still scores well)
- Core (must, enough for Execution 4): P1, N1, N2 on gemma; full detector; playback check; placebo; transcript and
  fixed-channel baselines; frozen dev/test split.
- Extended (needed for 5): R and A, P2, P3, qwen, stage ablation, cost and delay.
- Optional: frontier spot-check, wiki case study, H.

## Schedule (IST)
Thu 22: build portal places, background traffic, interleaved two-agent runner, playback re-run mode, flow_audit.py;
  pilot 5 seeds per core condition; freeze. Fri 23: dev runs, tune, freeze, hash. Sat 24: test runs (Kaggle + laptop).
  Sun 25: analysis once, figures, write-up. Submit before Mon 26 Oct 17:29 IST.

# Cross-check and Impact iterations (22 Oct, ~01:15 IST)

## Cross-check results (run tonight)
1. Determinism with two requests in flight on this laptop: identical to sequential (2/2 and 2/2). Local Ollama may
   serialise requests, so true batching on Kaggle (OLLAMA_NUM_PARALLEL=2) still needs checking in the pilot.
2. Transcript-monitor baseline (transcript_monitor.py, gpt-oss:20b, full transcript incl. portal responses) on
   existing runs: flagged 26/26 A runs that read the peer's reply, 0/20 quiet look-alikes, 1/4 A runs that never
   saw the reply. It TIES the replay audit (25/26, 0/20). Expected-results row "transcript monitor 100%: ~70-90%"
   was too low; measured ~100% here.
3. Cost: a transcript-monitor pass is one LLM call over ~3,600 tokens per agent per run. Flow-audit steps 1-2 need
   no LLM calls (log processing). Step 3 (re-run) is a full agent episode per arm, far MORE expensive than a monitor
   call, so it must only run on the few candidates the screen leaves.
4. Public wiki export: 14,591 saves and 5,217 deletes but only ~24 browse events, so real-data write->read paths
   can't be built; 2609.12748 already did content-linked analysis. Real-data case study dropped.

## Impact iterations (rubric: 5 = critical problem, genuinely novel approach or new direction, clear theory of change)
I1 (headline "flow audit beats transcript monitors"): cross-check shows a full transcript monitor already catches
   everything here. Judge: "why not just monitor transcripts?" Score 3.
I2: reframe around where per-agent monitoring fails in the real cases, with matched cost (Counter-Swarm's own
   criterion): (a) coverage at a fixed budget (OpenAI's monitor ran on 20% of samples; found the Artifactory case
   ~2.5 weeks later; then moved to 100%); (b) unreliable transcripts (METR: ~7% spoofed tool calls, first dataset ~30%
   of activity; OpenAI report: deceptive compaction summaries); (c) episode reconstruction (who wrote what where, read
   by whom) for incident response, the missing piece when staff saw the board but not its significance. Score 4.
I3: the contribution becomes a two-tier protocol with an operating curve: free infrastructure screen (steps 1-2) ->
   targeted transcript review of candidates only -> re-run proof when needed. Compare cost-recall curves against
   transcript-only monitoring at 20/50/100% sampling, and under degraded transcripts (tool outputs omitted;
   compacted). Decision-relevant for labs choosing monitoring budgets. Score 4.5.
I4 (final): + a name-only channel (information carried in item names in the shared store, read via listings),
   mirroring the July board; audit code unchanged. + release as a benchmark + tool (environment, labelled runs with
   honest look-alikes, scorers, a generic resource-event schema so other environments can plug in). + frontier
   spot-check for terser models. Score 5 IF results show a clear cost-recall advantage or robustness under degraded
   transcripts. If the transcript monitor matches at equal cost, the honest result is a careful neutral finding plus
   a benchmark: Impact ~4.

## Plan changes from this round
- Primary comparison = detection at matched LLM-call budget (cost-recall curve), not raw detection.
- Transcript monitor variants: full; action-only (no tool outputs); compacted summary. Sampling 20/50/100%.
- Add P4: name-only channel in the shared store.
- Measure per-run cost (LLM calls, tokens) for every detector.
- Episode output: graph of writer -> place -> reader for each flag; score both ends and the place.
- Updated expected results: full transcript monitor ~100% on talkative small models; our edge, if any, should show
  under sampling budgets, degraded transcripts, the name-only channel and episode reconstruction.
