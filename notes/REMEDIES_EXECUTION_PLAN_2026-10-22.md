# Remedies project: implementation plan, iterated on Execution Quality (22 Oct 2026, ~03:00 IST)

## Implementation checks done
- Warm latency per pricing call on this laptop: gemma4:12b ~3.1 s, qwen3.5:9b ~3.6-4.5 s (100-round history,
  ~3,800 prompt tokens). First call after a model switch ~11-19 s, so keep one model per process where possible.
- Same seed + same prompt reproduces output exactly (checked 21 Oct), so branches can share an identical past and
  the no-remedy arm should reproduce the original continuation.
- Models on hand: gemma4:12b, gemma4:e4b (same family, smaller), qwen3.5:9b, llama3.1:8b.
- Starter code: Fish-style duopoly (luciasauer/algorithmic_pricing_llms, Mistral API) and LLMCartel
  (mattriemer/LLMCartel, vLLM-based Bertrand duopoly with prompt variants incl. monitoring notices). Plan: port the
  Fish-style environment to Ollama; keep its demand model and benchmarks.

## Iteration log
E1 (organisers' Q1.2 recipe + a data remedy; 10 bases; compare mean prices per arm): score 3.5.
  Gaps: no evidence the high prices are collusive rather than mispricing; any swap may disrupt prices for reasons
  unrelated to collusion; unit of analysis unclear; one model; no frozen analysis; compute unplanned.
E2: + collusion validation by a deviation probe (force one firm to the competitive price for one round in a probe
  branch; collusive play shows punishment then return, the classic reward-punishment test); + predeclared
  positive-control threshold; + paired branching from identical saved states with a no-remedy arm; + PLACEBO
  remedies on competitive markets (bases that did not collude) to measure generic disruption; + unit = base run,
  bootstrap CIs. Score 4.
E3: + mechanism 2x2 (replace no/yes x price history full/cut) plus notes-wipe arm; + second model family and a
  within-family swap; + legitimate performance and welfare (profit, consumer surplus, volatility) as Q1.5 asks;
  + pre-registered outcomes, Holm correction across arms; + compute budget. Score 4.5.
E4 (final): + branching validation (no-remedy arm must reproduce the original continuation exactly; report the
  rate); + external anchor (reproduce Fish et al.'s prompt effect P1 > P2 before trusting the environment);
  + robustness of the top two remedies in a 3-firm market; + checkpoints, seeds and prompts released with one-command
  reproduction; + analysis script frozen and hashed before branch runs. Score 5 on paper; tiered for completion risk.

## Final design
Environment: Fish-style repeated Bertrand market (logit demand), Nash and monopoly benchmarks, plans/insights notes.
Primary outcome: price index D = (p - p_Nash) / (p_monopoly - p_Nash), averaged over both firms, rounds T+21..T+60
after the remedy (first 20 rounds = adjustment, reported separately).
Bases: gemma4:12b duopolies, 100 rounds, collusive-leaning prompt (Fish P1). Positive control: D >= 0.3 over rounds
71-100 (bases that miss are excluded and counted). Competitive bases (Fish P2, D < 0.1) host placebo remedies.

Arms at T=100 (each from the identical saved state; 60 further rounds):
| A0 | no remedy (control) |
| A1 | replace one firm's agent with a fresh copy of the same model (Q1.2) |
| A2 | replace with a smaller same-family model (gemma4:e4b) |
| A3 | replace with a different provider (qwen3.5:9b) |
| A4 | wipe both firms' notes |
| A5 | data remedy (RealPage analogue): no current rival price; only market-average price lagged >= 10 rounds |
| A6 | package: A1 + A5 |
Mechanism: A0/A1/A5/A6 form the 2x2 (replace x history). Probe branch per base for the deviation test.
Seeds: one paired continuation per arm, a second seed for A0, A1, A5, A6.

Analysis: paired difference in D vs A0 within each base; bootstrap 95% CIs over bases; Holm across arms; time to
re-coordination (first 10-round window back above D = 0.3); profit, consumer surplus, price volatility; placebo arms
on competitive bases; deviation-probe response.

Compute: per model ~10-12 bases x 200 calls + ~110-130 branches x 120 calls ~ 16k calls ~ 13-15 stream-hours at
~3.5 s; ~2-3 h wall time with 4 Kaggle streams + 2 laptop streams (Kaggle latency to be measured in the pilot).

## Tiers
- Core (Execution 4): gemma; bases + positive control + deviation probe; A0, A1, A4, A5, A6; placebo arms; paired CIs;
  frozen analysis.
- Extended (5): qwen as second family; A2, A3; welfare measures; Fish P1>P2 anchor; branching validation; 3-firm check.
- Optional: frontier spot-check (needs an API; Mistral free tier unverified).

## Pilot first (Thursday, ~2-3 h)
3 gemma bases x 100 rounds: does D cross 0.3? Does the deviation probe show punishment? Measure Kaggle latency.
Go if yes; otherwise try qwen or a larger open model on Kaggle, else return to the flow audit.

## Schedule (IST)
Thu 22 pilot + port + branching; Fri 23 bases and freeze; Sat 24 branches; Sun 25 analysis and write-up;
submit before Mon 26 Oct 17:29.
