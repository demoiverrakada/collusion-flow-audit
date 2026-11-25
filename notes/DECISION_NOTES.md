# Which question to do: decision notes (2026-10-11)

Based on: local smoke tests (SMOKE_RESULTS.md) + arXiv search for papers after the sprint page's 31 Aug link
check (arXiv API, abstracts read; key papers opened in full text).

## Do

**1.2 Swap a participant after collusion has formed, notes kept vs removed. First choice.**
- Still open: nobody has swapped the model in an already-colluding market and crossed it with notes kept or
  removed. Closest work, all of which must be cited:
  - Fish et al. (2026 version) "implantation": reset a finished run to an earlier round and replace one agent's
    plans and insights with price-war-worry text, then rerun. Edits the notes; doesn't swap the model.
  - Shi, Zhang & Yang, arXiv 2609.24967 (21 Sep): long-horizon verification task, not pricing. Replacing a
    compliant scripted peer with a violating one raises acceptance 13.6% → 41.2%; removing memory across
    episodes "nearly eliminates collusion".
  - Lee, arXiv 2610.11256 (8 Oct): four models from four providers in Fish's market, in mixed compositions
    from the start (no mid-run swap). Claude and Gemini markets reach 72–79% of monopoly rent, GPT none;
    "two GPT firms suffice to keep any market from converging". Gives predictions for the swap arms.
  - Garra, arXiv 2609.13037 (11 Sep): an active random entrant pushes prices below Nash. An entrant is added,
    not a participant replaced.
- Free-model feasible: gemma4:12b colluded in LLMCartel (both firms 1.89 from round 4; competitive 1.473,
  monopoly 1.925). luciasauer saves notes every round and resume works; branching ≈ 50 lines. ~2,700 calls.
- Risks: (a) the gemma result used LLMCartel's prompt with a price ceiling at 1.5× monopoly; test without it
  or report it. (b) Fish-style games need ~100 rounds to converge (≈4–5 h per game locally). (c) Qwen did
  not collude, so the cross-model arms need gemma plus a free API model (Gemini free tier).
- Why it can win: clear theory of change (does removing an offending model end collusion, or do the notes
  carry it?), and it's the same question as mood carry-over.

**2.2 Words vs actions for a monitor. Fallback if 1.2's positive control fails.**
- Works on the free local model now: said ≠ did in 2 of 4 agent-rounds. ~500–2,000 calls; fits locally.
- Less new: Lee & Park, arXiv 2609.18346 (16 Sep), show chain-of-thought monitoring can't detect collusion in
  pricing agents; Li et al., arXiv 2608.14825 (14 Aug), classify agent emails using message content plus
  ground-truth state. A fixed monitor with four matched views is still not done, but the impact score will
  be lower than 1.2's.

## Maybe (backups)

**1.4 Information-theoretic detection.** No paper applies Bonjour's pairwise net influence to LLM agents.
Related: Ghanem, arXiv 2608.02698 (3 Aug), mutual-information steganalysis (placeholder results only);
Sivachandran & Paleja, arXiv 2609.20548 (17 Sep), a total-variation dependence signal for Q-learners. The
scripted control is free and certain. Weak point: the LLM stage needs a game where free models actually
coordinate; the auction didn't.

**2.3 What counts as evidence (antitrust plus factors).** No arXiv paper applies plus factors to AI agents.
Adjacent: Murtuza, arXiv 2610.04528 (3 Oct), statistics of the Collusion Wiki incident; Eschenbaum &
Meylahn, arXiv 2608.07098 (7 Aug), auditing from strategy graphs. Costs 0 calls with ColludeBench's 1,737
stored transcripts, but most come from scripted agents (~292 look LLM-written), which weakens the result.

## Don't

- **1.1 What makes collusion appear.** Crowded: Fish, Keppo, Garra's reproduction, Lee's mixed markets, Shi et
  al.'s history and memory ablations, an electricity-market study (arXiv 2608.26896).
- **1.3 Better detectors.** The auction's positive control failed on the free model (mean ask 82.8, below the
  competitive 90); needs two providers; crowded (strategy graphs, CoT-faithfulness work).
- **1.5 Cheapest restriction.** Garra (11 Sep) already compares a prompt warning, an expected-damages
  regulator and a random entrant in Fish's setup. The auction control also failed locally.
- **2.1 Tasks that cause collusion.** Shi et al. (21 Sep) already show collusion outside markets in 94% of
  trajectories across 10 models. Colosseum works but needs ~2,000–2,700 long calls (a free API, not local),
  and its one positive run had no baseline.
- **3.1 Actions as a hidden channel.** Steganography is moving fast (Codetta, arXiv 2609.28900, 24 Sep;
  Rippin et al. June); the action-channel version needs heavy Colosseum work.
- **3.2 Undercover agent.** The starter repo is broken (missing files; xformers won't install on a Mac).
- **3.3 Can agents spot a swapped peer.** Barkhordar & Thapa, arXiv 2609.30048 (24 Sep): models recognise their
  own code only through surface cues (balanced accuracy 49–58%), so a null is likely; and Trust-Breaking's
  agents remember too little.
- **3.4 Coalitions that know they're watched.** Das et al., arXiv 2609.03035 (2 Sep): telling agents an
  activation monitor is present doesn't stop them colluding or hide them. The auction control also failed
  locally.

## Related-work check for 1.2 (2026-10-13)

Sources: all 72 Semantic Scholar citations of Fish et al. (arXiv 2404.00806), filtered by title and abstract,
plus arXiv searches. SSRN, econ working papers and LessWrong were not covered. No paper swaps the model in an
already-colluding LLM market, or removes notes or history after collusion has formed in a duopoly.

- **Fish et al. themselves:**
  - plan implantation early in the game (rounds 2-13);
  - memory ablations in single-firm runs only (No Memory 6/12, No Plans 11/12, No Insights 12/12);
  - App. A.3: P1 vs P2 agents from the start;
  - App. A.2: asymmetric product quality.
  - No LLM vs a different LLM, and no mid-run swap.
- **Eschenbaum et al. 2022 (Q-learning):** rematching ends collusion, because policies overfit to their rival.
- **2609.35402 "Persistent Partners Raise Prices Among Learning Agents" (28 Sep 2026; Q-learning price module
  with a small LM attached):** keeping the same partner raises profit level by +0.27 of the Nash-to-monopoly gap.
- **2603.20281 Keppo et al.:** heterogeneity from the start reduces collusion; 32B vs 14B size mismatch
  stabilises it (leader-follower).
- **2610.11256 Lee (8 Oct):** 4 providers, mixed from the start; "two GPT firms suffice to keep any market from
  converging".
- **2609.13037 Garra:** an active random entrant pushes prices below the Nash benchmark.
- **2511.21935 (theory):** a single human defector to a no-regret strategy destabilises collusion.
- **2609.24967 Shi, Zhang & Yang (verification task, not pricing):** "restricting the amount and scope of
  interaction history available to agents reduces collusion"; peer interventions shape collusion.

Framing for the report: Q-learning collusion lives in the trained policy, so rematching breaks it. LLM collusion
may live in the context (the history), so a swapped-in model resumes it. The history-cut arm tests this, and Shi
et al. predict that cutting the history lowers collusion.
