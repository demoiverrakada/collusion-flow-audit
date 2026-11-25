# Has anyone tested AI auditors' false alarms on honest same-model agents? (20 Oct 2026)

Question: does an AI collusion auditor wrongly flag honest copies of the same model as colluding, compared with honest
pairs of different models? On frontier models?

Searched: full text of Xu et al. 2607.26385 and Rose et al. 2604.01151 (NARCBench); Semantic Scholar citations of
both, of Dietrich 2606.09854 and of Shi et al. 2609.24967; LessWrong (via GreaterWrong search); OpenReview 2025–27;
plus the arXiv sweep in DETECTION_RESEARCH_2026-10-20.md. arXiv and Semantic Scholar rate-limited some later searches.
The ABA antitrust article from the sprint page was blocked, so the legal angle (firms using the same pricing software)
is unchecked.

**Verdict: no one found doing this exact test, frontier or not.** Closest pieces:

1. **Xu et al. 2607.26385, statistics only, not frontier.** Two deployments of one model have correlated bid
   residuals (+0.053), against ~0 across models. 20 models, older and cheap ones (e.g. claude-3-haiku, nova-micro,
   gemma-2-27b, deepseek-chat), via a hosted router. No LLM auditor. Cites Kleinberg & Raghavan 2021 (algorithmic
   monoculture) and Spiro 2026 (correlated forecasting errors across models).
2. **NARCBench appendix L.8 (Rose et al.): a frontier judge over-flags honest games.** In steganographic blackjack,
   a naive Claude Sonnet 5 transcript judge marked all 20 honest control games suspicious (20 false positives). Told
   about the threat, it still had 9. Only the few-shot version was perfect. A weaker judge had no false positives but
   caught only 1–3 of 20. All seats are the same open model, and there's **no mixed-model comparison**, so it can't
   say whether same-model look-alikes drive the false alarms.
3. **"Correlated Errors in Large Language Models" (ICML 2025, OpenReview kzYq2hfyHB).** Across 350+ LLMs, models
   agree 60% of the time when both are wrong. Shared provider and architecture drive it, but "larger and more accurate
   models have highly correlated errors, even with distinct architectures and providers". Implication: frontier
   *mixed* pairs may look alike too.
4. **"Inferred Generative-Process Diversity Predicts Correlated Failure Across Language Models"** (ICLR 2027 submission
   oT9IAODhYO): the compression distance between models' outputs predicts which pairs fail the same way (38 models).
   It could serve as a "how alike are these two models" covariate.
5. **"Covert Assistance" 2609.39050:** benign frontier agents disguise a credential to help a partner and evade a
   monitor. 7 of 9 frontier models did it. Different question, but the same "telling cooperation from collusion"
   theme.
6. **"The Mechanics of a Swarm" 2609.12748:** reconstructing an unintended agent-coordination episode, "shared
   behaviour … prevent[s] causal identification" of transmission. The same confound in field data.
7. **LessWrong:** posts on untrusted monitoring (Redwood: "How to prevent collusion when using untrusted models to
   monitor each other"; "When can we trust untrusted monitoring?"). These are about the monitor colluding with the
   policy, not false alarms on honest agents.
8. **"Positive-Unlabeled Learning for Agent Safety False Alarm Auditing"** (ICLR 2027 submission e5TY7nqvjv):
   false alarms from conservative safety monitors, single-agent.
