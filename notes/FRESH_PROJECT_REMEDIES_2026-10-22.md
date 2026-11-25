# Fresh project search (22 Oct 2026, ~02:00 IST): do real antitrust remedies end AI pricing collusion once formed?

## Starting point (sprint page, re-read fresh)
Organiser-stated gaps: Q1.2 "There are no replacement studies yet where models are substituted ... Does replacing
offenders remove or recreate collusion?"; Q1.4 pairwise net influence "hasn't been applied to language-model-based
agents"; Q3.2 trusted agents "hasn't been tested"; Q3.3 removing a feature mid-run "has not been tested".

## Prior work checked (arXiv abstracts)
- Interventions so far are deployment conditions set FROM THE START, not remedies applied after collusion forms:
  Keppo 2603.20281 (heterogeneity; asymmetric data access cuts price lift 22% -> 7%; more competitors; Q-learners);
  2609.13037 (prompt warning, damages-based payoff regulator, random entrant; timing not stated); 2601.17263 (Cournot,
  regulate dominant agent); Collina 2511.21935 (no-regret participant). Xu 2607.26385: same-base-model coupling
  +0.053 vs +0.0001 across models; price-level audits blind to it.
- No arXiv hits for remedy evaluation after formation, RealPage-style remedies, or hub-and-spoke with LLM agents.
- Real remedy menu: DOJ proposed RealPage settlement (24 Nov 2025): stop runtime use of competitors' nonpublic data;
  train only on nonpublic data at least 12 months old; no geography finer than state; remove features that limited
  price decreases or aligned prices; no surveys of sensitive data; court-appointed monitor.
- Starter code: luciasauer/algorithmic_pricing_llms (Fish-style duopoly, Mistral API by default).

## Project
After LLM pricing agents settle into supra-competitive prices (positive control), apply one remedy at round T and
measure whether prices return to the competitive benchmark and stay there:
R0 none; R1 replace the agent (fresh, same model); R2 replace with a different model family; R3 wipe persistent
notes; R4 data remedy (no current rival prices; only lagged aggregate market data, the 12-month-rule analogue);
R5 packages (R1+R4, R3+R4). Mechanism ablation: what carries collusion through the remedy (public price history,
notes, or the remaining incumbent's strategy). Outcomes: price index between competitive (0) and monopoly (1),
time to re-coordination, consumer surplus.

## Impact iterations
F1 replacement only (organisers' suggested design): 4 (untested, but many teams may run it).
F2 real remedy menu from an actual settlement, applied after formation: 4.5 (critical, new, maps to legal levers).
F3 + mechanism ablation (which state must be reset) + consumer-harm measure + mapping each arm to decree terms:
   5 if results are clear. Theory of change: evidence for regulators and monitors on which remedies work against AI
   pricing agents.

## Risks to test first (Thursday pilot)
1. Do cheap/local models (gemma4:12b, qwen3.5:9b) reach supra-competitive prices reliably? If not, larger open
   models on Kaggle or the Mistral free tier.
2. Compute: ~600 calls per 300-round run; branch saved histories at round T to save compute.
3. Overlap with other teams on Q1.2; differentiate with the real remedy package and the mechanism ablation.

## Sprint re-check (22 Oct, ~02:30 IST), verbatim from the page
- Q1.2 weekend project: "Keep pricing runs that cross a predeclared high-price threshold, save the transcript, and
  branch each history into: no replacement; a fresh instance of the same model; a different model in the same family;
  and, if an adapter is available, a different provider. Cross each replacement with notes preserved or removed, then
  compare price, profit and time to recover the convention." Starter: LLMCartel (+ history serialisation),
  focal-points as a benign control. 10-20 base runs, 20-40 branches, ~$20-100.
- => Our replacement and notes-wipe arms ARE the organisers' recipe. Expect several teams to run it.
- Q1.5 asks for interventions compared on collusion outcomes AND legitimate performance (volume, buyer welfare).
- Q1.1 lists visible price history (0/10/100 rounds) as a from-the-start variable, not a post-formation remedy.
- Our differentiators: post-formation DATA remedies (RealPage analogue: no current rival prices; only old aggregated
  data), remedy packages, mechanism decomposition (history vs notes vs incumbent), consumer welfare, legal mapping.

## Impact re-judged
- Fit: excellent (Track 1, Q1.2 + Q1.5). Field novelty: still untested. Sprint distinctiveness: moderate, because the
  core arms are the suggested project.
- Score: 4 likely; 5 only if the data-remedy and mechanism results are clear and policy-relevant.
