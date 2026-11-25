# Past Apart sprint winners (2026) and what judges said (checked 20 Oct 2026)

Numeric scores are NOT public. The sprint FAQ says "The rubric is public, but individual scores stay internal."
Project pages show judges' public written critiques (anonymous). Source: each sprint page plus the winners'
project pages on apartresearch.com.

| Sprint | 1st | 2nd | 3rd |
|---|---|---|---|
| AI Incident Response (Sep 2026, 230+ projects) | Noticing the escapes: who spots a runaway agent, and how long does it take? (Lukyanenko) | Strengthening International AI Incident Discovery | When to Ask: an RL environment teaching agents to act on what users mean |
| Digital Minds (Aug 2026, 237) | Readable but Not Causal (Kumaresh, Bangalore) | Project Anchored (Wagner) | Model, Instance, or Persona? (Zhu) |
| Secret Loyalties (Jul 2026, 179) | Black-box loyalty identification as statistical inference (Kudriashov) | A Broad Secret Loyalty Evades an Adversarial Audit (Lee) | Removing a secret loyalty blind erases who it served (Yang & Zhao) |
| Secure Program Synthesis (May 2026, 61) | Vibe-Coding Specs (Le & Williams-King) | Where to Look: energy-based fault localization (Nachshon) | Proof Assistance as Verification Oracle for Porting (Chand & R) |
| AI Control (Mar 2026, 126) | Omission Attacks (Team MAIA) | Detecting LLM Subversion in Vulnerability Patching | ActionLens: pre-execution probing (Bengaluru) |

## What judges praised (quotes)
- **Rigour and controls:** "unusually rigorous: unconditional discovery, a contrastive 28-entity probe, clustered
  intervals, a true null, and stance/domain controls" (Secret Loyalties 1st).
- **A measure that can fail:** "the measurement path contains no model judgement, so the instrument can actually
  fail. It did fail, you reported the failure as the result" (Digital Minds 2nd). Also "moving away from fragile LLM
  grading judges toward an execution-based, programmatic code tracker" (Incident Response 3rd).
- **Scale of validation:** ActionLens, "36-task native benchmark, 30-task BashArena transfer, ablation ... 26-model
  cross-family evaluation ... plus an adversarial evasion study", called "Strongest submission I've reviewed".
- **Real-world grounding:** two bugs reported and merged upstream (SPS 3rd). Detection rules "almost ready to be
  submitted upstream" and "checked the rules against what was available at the time" (Incident Response 1st, "the
  most useful submission for defenders that I've read").
- **Clarity and modest claims:** "Nice abstract! clear ... concise" and "don't attempt to claim more than what you
  have evidence for".
- **Honesty about failures:** publishing designs that would have produced false results (Digital Minds 2nd); a
  marker-leak audit (SPS 2nd).

## What judges criticised
- Unvalidated LLM judges: "Lack of human<>AI grader agreement seems like a big problem!" (Secret Loyalties 2nd).
- Generalisation beyond the specific setup or organisms (Secret Loyalties 1st; Omission Attacks: "unclear if it's
  'overfitting'").
- Evaluating against your own labels: "agreement with their own intent rather than validator correctness"
  (SPS 1st).
- Fragile mechanisms, e.g. keyword matching (Incident Response 3rd).
- Headline claims too strong: "the 'erase' claim may be too strong" (Secret Loyalties 3rd).
- Missing examples and details: "would have been nice to see some examples"; "more details on ... which signals
  performed best".
- Small scale is acceptable if the contribution is a setting: "results themselves aren't that interesting at this
  small scale, I'm mostly excited by your contribution of the setting itself" (AI Control 2nd).

## Directly relevant prior sprint work: cite it
Incident Response 1st, "Noticing the escapes": nine 2026 incidents of agents escaping. "None of these cases were
noticed while they were happening by the developers, and six of the nine were first caught by outsiders." Of 106
agent-action signals, "only a quarter ... had an existing public rule that would detect them." This complements our
idea: they audited existing security rules on past incidents; we would experimentally test channel-blind
coordination detectors.

## Correction and a related entry (later on 20 Oct)
- Project pages don't show which TRACK a winner was in. My claim that "Noticing the escapes" was track 2 was an
  inference from its content, not verified.
- **Related September entry (not top 5): "Declared Isolation Is Not Verified Isolation"** (Team Zero Byte,
  Bogotá). "Canary-S1": an executable conformance test where two isolated containers pass a token through a
  shared namespace (a benign reproduction of the Artifactory channel), then least-privilege credentials close it.
  Judges: "Best containment entry here" / "Detector side is thinner than attacker side" / "an established,
  standard security pattern ... innovation and novelty are limited". Also "Falsifying isolation claims from
  outside the lab" (same sprint). Canary-through-shared-space for INFRASTRUCTURE testing is already familiar to
  Apart judges. Our use (canaries in agent outputs to separate colluders from same-model look-alikes) must be
  clearly differentiated, and both projects cited.

## Reports read 26 Oct (PDFs in /tmp/apart_past)
- 1st places: 8-23 pages, 2,800-7,300 words, 0-6 figures. Omission Attacks won with 8 pages, 2,846 words, 0 figures.
- Abstracts ran 98-242 words.
- Two 1st places credit Claude openly: "with Claude (Anthropic)" (Noticing the escapes), and "Claude Opus 5" listed as
  first author, "All the code and this paper was generated fully by Claude Opus-5" (Black-box loyalty).
- Cited in REPORT_V2: Cuello Romero et al. (IR sprint) provenance graph, "no causal test of the attribution"; Wagner
  "Anchored" (DM 2nd), reference ratings overwrite self-ratings.
