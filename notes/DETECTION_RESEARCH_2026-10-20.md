# Track 2 (detection): what's done, what's open (20 Oct 2026)

Sources: the sprint page's own references, arXiv API search (11 queries, ~110 LLM/agent papers since 2024), and an
OpenReview search of 2026–27 submissions. Mostly abstracts only. Not covered: LessWrong, SSRN. "Didn't find" means
not in these searches, not "doesn't exist".

## A. Talking vs doing: colluders who know their messages are monitored

Done:
- Radev et al. 2605.29178 (SCHEME), coordinated sabotage in coding. A trusted monitor flags it from code edits alone
  in 99% (Gemini) and 68% (Codex) of attempts at FPR ≤ 2%, rising to 100% and 81% with the agents' messages. Telling
  agents a monitor is present halves Gemini's sabotage success "without significantly breaking detection".
- Nakamura et al. 2602.15198 (Colosseum): "collusion on paper", where agents plan collusion in text but act
  non-collusively. Action-level and message-level scores are weakly anti-correlated (sprint page).
- Lee et al. 2609.18346: CoT monitoring "cannot serve as a standalone safeguard" against pricing collusion, because
  the most collusive model reports its intent honestly.
- Kale et al. 2508.19461: an agent knowing it's monitored degrades the monitor more than extra monitor info helps.
- Das et al. 2609.03035: telling agents an *activation* monitor is present doesn't hide them.
- Arike et al. 2601.21112: monitors often do better with less information; unaware agents are caught more easily.
- Agrawal et al. 2507.01413 (sprint page): sellers told they were monitored tried emojis and one-character messages,
  without success.

Open: matched message-only / action-only / both views, with unaware vs aware colluders, outside coding sabotage.
That's partly covered in coding by SCHEME, so this is moderately crowded.

## B. Collusion vs coincidence: false alarms from honest look-alikes

Done:
- Xu et al. 2607.26385: two deployments of the same model show residual bid correlation of +0.053, against +0.0001
  across models (20 models). On real Ethereum auction data, honest bidder pairs are so dependent that a 5% FPR screen
  needs a floor of +0.50 to +0.81. "Lawful multi-identity operation and conspiracy are behaviourally
  indistinguishable here." This is bid statistics only, not text monitors.
- Dietrich 2606.09854: model families can be identified from anonymised text (F1 0.99).
- Rose et al. 2604.01151 (NARCBench): activation probes. Detectors fitted to *instructed* collusion only partly
  transfer to *emergent* collusion. In one environment only 2 of 229 collusive episodes put the coordination into
  words.
- Idowu et al. 2601.00360 list the "boundary problem" (cooperation vs collusion) as an open challenge.
- Sprint 2.3: antitrust's plus-factors doctrine says parallel conduct alone is lawful. The page says ML "is largely
  re-deriving this without engaging that doctrine".
- ICLR 2027 submission PmF3CeFamy, "Do Agents Develop Tacit Understanding?": what evidence separates real
  partner-specific coordination from task structure or predictability. This is about cooperation, not collusion, but
  it's the same evidence question.

Open (didn't find): how often transcript or LLM-judge collusion monitors falsely flag honest copies of the same model
(or honest rivals with shared incentives) as colluding, compared with instructed colluders.

## C. Tacit collusion: detecting it from actions alone

Done:
- Bonjour et al. 2022, pairwise net influence: small discrete games, exactly two colluders. The sprint page says it
  has "not been applied to language-model-based agents yet".
- Xu et al. 2607.26385: tests on a single agent's prices are "blind by construction" to coupling-only collusion.
- Moraes et al. 2610.21867 (Q-learning): the standard punishment test doesn't identify a mechanism. "Collusion
  survives because deviation is never tried."
- Tailor 2510.04303 (Audit the Whisper, ColludeBench): cross-run mutual information and permutation tests.
- Ghanem 2608.02698: black-box mutual-information detector, placeholder results only.
- Buscemi et al. 2601.03846: covert signals inside actions in canonical games.
- Järviniemi 2507.03010: a policy and its monitor colluding via focal points with no communication (Claude 3.7,
  low success).

Open: information-theoretic influence measures on LLM agents. Xu's correlation floor among honest agents is the
known obstacle.

## Also relevant

- ICLR 2027 O5wP85WFVL, "Who Else Is In?": schemers identify each other through strategic vagueness on a public
  channel.
- ORBIT 2609.33102: per-action defences give "no measurable protection against colluding agents".
- Shi et al. 2609.24967: collusion in mutual verification in 94% of trajectories across 10 models; restricting
  history reduces it.
