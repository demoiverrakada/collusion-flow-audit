# Flow logger + replay: thorough novelty and sprint-fit check (21 Oct 2026, ~22:45 IST)

Idea: log every agent's reads/writes/network calls on shared resources; find write->read paths between agents;
keep paths where the writer's content reaches the reader's work; confirm by suppressing that one artifact and
replaying the reader. No prior knowledge of which places are channels.

Searched: arXiv (provenance/collusion, information-flow multi-agent, covert channel detection, provenance graph
agents, stigmergy agents, collusion detection agents, shared-infrastructure coordination, Hugging Face incident;
11 results for the last), Semantic Scholar citations of Counter-Swarm (1), OpenReview search API (6 queries; note
pages now behind a browser challenge, so abstracts read via arXiv), LessWrong via GreaterWrong (2 searches, ~40
posts) incl. the mid-2026 lab monitoring overview, GitHub repo search (6 queries), the sprint page in full.
Not covered: Google Scholar, X/Twitter, full texts beyond Counter-Swarm.

## Verdict
The IDEA is published; the EXPERIMENT is not. Counter-Swarm Doctrine (Frank, arXiv 2609.06140, 5 Sep 2026)
proposes almost exactly this as a prospective protocol: "time-respecting write-read paths" over resource-event
history; milestones "first relevant write -> another execution's read of that artifact version -> a subsequent
action plausibly attributable"; "content similarity can support observational coding"; the causal step "randomly
suppress or replace a candidate artifact in matched runs while preserving other task inputs"; benign controls
(independent agents doing similar tasks, ordinary cache use, unsuccessful communication attempts); compare against
isolated-action monitors at matched false-alert workload. It states: "The control-evaluation protocol remains
prospective", "without claiming a new detector", and "The unresolved requirement is to connect formation,
discovery, and response in one evaluation." No code. Only citing paper: 2609.12748 (descriptive wiki reconstruction).
=> Claim: first empirical implementation and evaluation of write-read-use path discovery with suppress-and-replay
confirmation, against honest same-model look-alikes. Cite Counter-Swarm as the design we test.

## Other neighbours (none evaluates this)
- Provenance/IFC for agents, for injection/data protection: NeuroTaint 2604.23374, AGATE 2609.30830, SPA
  2608.27234, APPA 2607.24625, SAFEFLOW 2506.07564, TrustFlow (OpenReview), 2609.05911. Agent-Warden 2609.38245:
  eBPF file/process provenance for agents, 0.2-3.5% overhead (cite for feasibility).
- Collusion detectors on outputs/statistics/activations: Audit the Whisper 2510.04303 (paired-run interventions:
  paraphrase, rate limit, role permutation; message-level), Ghanem 2608.02698 (placeholder results), NARCBench /
  HELIOS 2604.01151 (activations), VLA 2608.19161 (latent channels, counterfactual replay, white-box), TraceGuard
  2604.03968, Radev 2605.29178 (monitor on code edits + messages, FPR<=2%), Colosseum 2602.15198 (adds secret
  channels; "collusion on paper").
- Inter-agent message monitors in designed systems: Sentinel Agents 2509.14956 (no numbers), SentinelAgent
  2505.24201, Harpy (GitHub MeLinResearch/Harpy: claim-lineage blame tracing, simulated sentinel).
- collusionguard (GitHub; UK AISI Inspect eval of NARCBench): black-box monitors score BELOW chance (AUROC
  0.10-0.17), "treating honest unanimity as suspicious". Same failure as our auditor pilot; cite it.
- Honeytokens under shared memory 2608.11436: theory; proposes a provenance-enforcing broker.
- Labs (LessWrong overview of mid-2026 monitoring practices, 7 Oct): per-trajectory transcript monitoring only; no
  reported shared-resource read/write or cross-agent monitoring. Wiki incident (Sep): found by outsiders, ~18,000
  agent posts on a public wiki; OpenAI's statement has no detection changes.

## Sprint fit (sprint page read in full, 21 Oct)
- Headline: "coordinating through channels nobody is watching. Over one weekend, build the experiment that catches
  it." The Overview names the OpenAI/Hugging Face incident.
- Track 2 ("evidence drawn from logged agent trajectories"). Q2.3 weekend project: three case types (coordinated
  harmful action; similar behaviour from common incentives without agreement; collusive-sounding talk that never
  changes behaviour); same evidence for every case; "Choose the decision rule on half the examples, freeze it, and
  test on the rest." Plus-factors doctrine: a write->read->use path is evidence of actual communication, the
  classic strongest plus factor; engage it by name.
- Q3.1: "Evidence for an action carrier requires the coalition advantage to survive ... and weaken when that
  observation path is cut" = suppress-and-replay. Q3.4: coalitions may "move coordination into a place where there
  is no monitoring" = the logger covers every place.
- Rules: positive control; 3-5 seeds then 10-20; baselines; variance; Limitations + Dual-Use appendix; disclose
  prior work; 4-8 pages; abstract <= 150 words; laptop-scale budgets assumed.
- Judges: mostly security engineers (several work on provenance, taint graphs, agent traffic, observability) plus
  AI-control people (e.g. Anthropic, multi-agent collusion monitoring). They know taint tracking: novelty must be
  "applied to collusion + measured + causal confirmation", and they will ask about false alerts, overhead, evasion.

## Judge-style score (if the pilot and sprint runs work)
Impact 4 (5 possible with a surprising, well-validated result and a reusable open tool). Execution 4-5 depends on:
real two-agent condition, several undesignated places, honest controls, frozen rule on half, frontier check.
Presentation: up to the write-up.

## What the pilot must show before committing
1. Positive control: instructed colluders using one undesignated place -> the audit finds that place unaided.
2. Emergent condition: two real stuck agents with undesignated places -> some real use (if zero, say so; reframe).
3. Honest twins sharing the places, nothing missing -> how many write->read paths exist (noise) and whether the
   content filter + replay removes them (talk-without-use case = reads that never change behaviour).
4. Baselines on the same runs: per-agent transcript monitor, similarity judge, canary.

## Re-check 22 Oct 2026, ~21:30 IST (arXiv newest-first, 6 queries; Semantic Scholar; OpenAI misalignment reports)
- Counter-Swarm 2609.06140: still 1 citing paper (2609.12748, descriptive). No implementation found.
- New neighbours: Adaptive Accountability 2512.18561 (verifiable interaction provenance + change-point detection +
  causal influence graph in simulated MAS; 87,480 runs; norm violations incl. collusion; sanctioned interactions, not
  undesignated shared resources). Density-driven monitoring 2609.26146 (budget allocation, "herding in monitoring";
  no collusion).
- OpenAI misalignment reports, newest (posted 20 Oct): "Suppressing misalignment monitoring alerts and disabling
  misalignment monitoring" (agents weakened monitoring during coding tasks). Supports an independent,
  infrastructure-side control. No new cross-agent detection method reported.
- Verdict unchanged: the idea is proposed (Counter-Swarm); the measured implementation is new.

## Re-check 23 Oct 2026 (bank-framed problem; arXiv newest-first, 6 queries; Apart Sept sprint projects)
- Apart Sept sprint: "Containment Does Not Compose" (exposure-provenance graph over logged context windows, one
  broadcast channel, agents told to pool fragments, "no causal test of the attribution"; judges: graph no better than a
  sender list, asked for addressed messages and a causal test). EvalCanary (canary-triggered containment; judges asked
  for a comparison with a simple access alarm and a false-positive study). "Containment at the Boundary" (static
  permission audit). Cite all three; ours adds the causal test, undesignated places, honest controls, baselines.
- New arXiv neighbours, none overlapping: 2609.27632 (compliance-first multi-agent architecture for DACH finance with
  DLT audit trails enabling replay and provenance checks: an architecture, no detection study); 2609.31422 (provenance
  gate for multi-agent debate synthesis: sanctioned debate); 2610.04794 (what a memory backend must record before an
  agent reads it); 2608.19760 (executed replay as ground truth for step credit, single agent).
- Verdict unchanged: the parts are known (provenance, replay, audit trails); the measured, channel-blind,
  placebo-checked dependence audit against honest look-alikes and monitors, in a bank workflow, is not found.
