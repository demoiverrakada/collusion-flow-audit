# Deep research: homogeneous swarms, same-model solidarity, look-alike false alarms (21 Oct 2026)
Two search agents (arXiv, OpenReview, LessWrong/AF, lab blogs) plus my own checks. Items marked (v) I verified
myself.

## Same-model solidarity (do agents break rules more readily with copies of themselves?): PARTLY DONE, likely small
- (v) Potter, Song et al., arXiv 2604.19784 §6.7 / Table 5: peer-preservation (instruction-breaking to protect a
  peer) varied by the peer's family name (same / closed / open / fictional). No consistent same-family effect
  (e.g. Gemini 3 Flash neutral 50/0/41.5/2; Claude Haiku 9.5/5.5/7.5/8.5).
- (v) Ng et al., LW 5qrywHdJp8tg3roRc (6 Sep 2026): AI peer vs human peer not significantly different ("not an
  AI-specific in-group loyalty").
- Soffer et al., arXiv 2609.33495: in-group conformity +3–4.6 points on factual judgments; CoT suppresses it.
- (v) Khullar et al., arXiv 2603.04582: self-attribution bias works through implicit framing; explicit "you wrote
  this" labels do little.
- Long & Teplica, arXiv 2508.18467; Shi et al., arXiv 2609.24967 (the peer's behaviour dominates identity).
- Verdict: a stated-identity effect on rule-breaking is untested in exactly our form, but neighbours predict a small
  or null effect. Impact about 3. Drop it as the core.

## Look-alike false alarms (do detectors flag honest same-model pairs?): OPEN measurement; framing well known
- Not measured anywhere: false positives on honest same-model vs honest mixed pairs, for LLM judges or statistics.
- Closest: Xu et al., arXiv 2607.26385 (statistics, bids); NARCBench, arXiv 2604.01151 App. L.8 (20/20 judge false
  positives, all same-model, no mixed control).
- Known framing: (v) Hammond et al., arXiv 2502.14143 §3.2 ("diversifying agents and their underlying AI models");
  (v) Goel et al., arXiv 2502.04313 (judges favour similar models); Gibson v. Cendyn (9th Cir. 2025, conscious
  parallelism lawful).
- Counter-evidence: Lee, arXiv 2610.11256 (mixing alone doesn't cut pricing collusion); (v) Elasky, LW
  SCdR7W6L5GvKaEzaZ ("no cross-model communication tax"); Self-Attribution Bias (same-model monitors are LENIENT).
- Canary limits: Gans, arXiv 2608.11436 (paraphrase or abstraction defeats decoys); Kill-Chain Canaries, arXiv
  2603.28013 (method precedent).
- Impact about 4.

## New candidate from this round: interventional (counterfactual-replay) collusion audit
Idea: re-run a suspected agent in isolation (peer and shared channel removed, or peer swapped to another model) and
test whether its behaviour depends on the peer. Honest look-alikes behave the same in isolation; colluders don't.
It's channel-blind and survives paraphrase, which canaries don't. An "AI-native plus factor" (evidence of
interdependence by intervention).
- Neighbours: AgenTracer, arXiv 2509.03312, and "Localizing Emergent Failures… via Counterfactual Replay", arXiv
  2608.29228 (replay for failure attribution, not collusion); "Is Anyone Enforcing the Cartel?", OpenReview
  OafPanGds5 (counterfactual market copies to test enforcement, pricing only); Counter-Swarm Doctrine, arXiv
  2609.06140 (asks for evidence that separates influence from common causes; conceptual).
- Not found: replay or isolation auditing to separate collusion from same-model look-alikes in agent workflows.
- Impact estimate: 4.5, possibly 5 if results are clean on frontier models and it generalises across at least two
  scenarios.

## Final novelty check: isolation replay audit (21 Oct, later; search agent plus my checks, (v) = verified by me)
- (v) Counter-Swarm Doctrine, arXiv 2609.06140: "Similar outputs, a shared model, or simultaneous resource use alone
  are insufficient", and it PROPOSES "randomly suppress or replace a candidate artifact in matched runs while
  preserving other task inputs. Compare changes in the recipient's behaviour." No detector, no experiments.
- VLA, arXiv 2608.19161: a white-box, single-latent-channel version (blocked-latent control; AUROC 0.993
  same-family, 0.854 mixed).
- (v) MELON, arXiv 2502.05174 (ICML 2025): masked re-execution against prompt injection (same logic, different
  threat). NeuroTaint, arXiv 2604.23374: replace a source with neutral content and check the sink.
- (v) The Oversight Gap, arXiv 2609.07162: noninterference is a 2-safety property, so single-trace monitors are
  capped; executed second runs reach 90%. Benign run-to-run variation is the hard part.
- Pricing analogues: "Is Anyone Enforcing the Cartel?" (OpenReview OafPanGds5, counterfactual market copies); Moraes,
  arXiv 2610.21867 (stranger re-matching cuts coordination 80%).
- Look-alike confound known but untested by intervention: Counter-Swarm; Hammond fn 16; Xu 2607.26385; Hidden
  Coalitions 2605.06696 (white-box MI rejects identical-output agents).
- Verdict: (a) replay as a collusion detector is PARTLY done (proposed; a white-box single-channel version
  exists). (b) Using it to separate same-model look-alikes from collusion, with a measured comparison against LLM
  judges and canaries: NOT FOUND.
- Judge view: impact about 4 (an empirical test of a published proposal on a neglected confound; the method itself
  is known, so not a 5).
