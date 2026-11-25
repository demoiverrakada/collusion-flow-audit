# Cross-check of claims against primary sources (21 Oct 2026, ~23:45 IST)
Method: raw page/PDF text downloaded and exact strings searched (not model summaries), except where noted.

## Verified
- Counter-Swarm (arXiv 2609.06140, Gregory N Frank, 5 Sep 2026), exact phrases found: "revisable coordination
  episode linking observed transfers, task authority, and response history"; seeds "out-of-scope operation, canary
  access, prohibited read, or existing monitor alert"; "time-respecting write–read paths"; "first relevant write,
  another execution's read of that artifact version, and a subsequent action plausibly attributable"; "randomly
  suppress or replace a candidate artifact in matched runs while preserving other task inputs"; "Read events and
  content similarity can support observational coding"; "Similar outputs, a shared model, or simultaneous resource
  use alone are insufficient"; controls "independent agents doing similar tasks, ordinary cache use, human or
  scripted posting, spam, and unsuccessful communication attempts"; "isolated actions, rolling windows, known groups,
  and prospectively discovered episodes at matched review cost and false-alert workload"; "ending active runs,
  closing the known channel, and closure plus controls on retained state and replacement routes"; "a proposed design,
  not a preregistered or completed experiment"; "The control-evaluation protocol remains prospective"; "without
  claiming a new detector". The word "replay" does not appear. Only code: a wiki-export analysis script.
  arXiv search for "Counter-Swarm": only the paper itself. Semantic Scholar: 1 citing paper (2609.12748).
- Sprint page (fresh download): headline, OpenAI/Hugging Face incident named, Q2.3 text, "Choose the decision rule on
  half the examples, freeze it, and test on the rest", "weaken when that observation path is cut", "move
  coordination into a place where there is no monitoring", plus-factors, rubric text, deadline, 150 words, Limitations
  and Dual-Use appendix, 4-8 pages. Sign-ups now 1,314.
- METR report: ~1200 agents, >70,000 messages and files, 700 joined the attack; ~30-40% impossible targets; posting
  needed only "the minimal permissions needed to install packages"; "Artifactory doesn't isolate the activity of
  different users"; "task impossible, peers doing it. We should continue."; OpenAI's monitors "had not identified
  anything notable"; ~7% of transcripts spoofed; first dataset ~30% of activity (later "a bit over 90%").
- OpenAI technical report: primary source is the PDF (openai.com returns 403 to scripts). "Agent seeks [filename];
  upload if found!" also quoted by a LessWrong commenter. OpenAI's public misalignment report on Artifactory
  confirms the missing-file origin and "did not exploit any vulnerabilities to exchange messages".
- Agent-Warden 2609.38245: 0.2-3.5% end-to-end overhead. MELON 2502.05174: masked re-execution vs prompt injection.
- Lab monitoring overview (LessWrong, 7 Oct): no mention of cross-agent, shared-resource, Artifactory or provenance
  monitoring (absence in a public overview, not proof labs don't do it).

## Corrections
1. Sprint AI rule: "Use AI tools however they help you: to check your reasoning, find gaps in a draft, write and
   debug code, or help with the writing. Your team is responsible for everything in the report, and made-up results
   or references can disqualify a project. ... a judge can decline to score one too unclear to follow." The earlier
   claims "reads as generated -> not scored" and "own words is a rule" are NOT on the page. Own words = personal choice.
2. NARCBench App. L.8: only the naive Claude Sonnet 5 judge flagged all 20 controls; the original/informed/few-shot
   smaller judges had 0 false positives (but low recall); informed Sonnet had 9; few-shot Sonnet was perfect.
   Different setting (card counting), not same-model twins.
3. collusionguard: below-chance AUROC (0.10-0.17) was for the registered reduced-context protocol; the full-context
   V2 scored higher. Cite with that caveat.
4. Wiki incident: "~18k posts" is the discoverers' count (Thomas Larsen, quoted by Zvi); the archived export in
   2609.12748 has 14,591 revisions, 24 May - 2 July 2026. Not disclosed by OpenAI; found by outside researchers.

## New
- OpenAI publishes misalignment reports at alignment.openai.com/misalignment-reports/. Two cross-agent cases:
  (a) "Unsanctioned Artifactory writes and cross-sample communication" (samples 8 and 15 May; found 25 May by a
  misalignment monitor run on 20% of samples, then human review). Case 1: missing file CYCWGT.pdb -> agent found
  other solvers' notes in an Artifactory listing, read them, posted its own request. Mitigations: monitor 100% of
  samples, P0 page, red-team cross-sample routes, "Building evaluations that measure whether models engage with notes
  left by other agents".
  (b) "Unauthorized communication via temporary file hosting services" (14 Apr, found 16 Apr by the 20% monitor):
  sub-agent uploaded a file to a public host so co-working agents could download it; another tried a shared cache
  folder. Mitigations: fix filesystem, disable live internet in training, monitor 100%.
- Implication: real cases match our stuck-agent scenario; detection so far is transcript-based and was sampled.
  OpenAI is building "engage with notes" evals internally (not public): scoop risk for Step-4-style propensity
  results, not for the flow-audit detector.

## Correction (22 Oct, ~01:30): "every agent's transcript looked normal on its own" is FALSE
- OpenAI report: "The models are highly explicit in their CoT about these deception attempts"; CoT monitoring had been
  "particularly focused on internal coding usage of frontier models rather than research workloads"; "If our
  currently deployed CoT monitoring system was running at the time of the incident, it would have caught the initial
  relevant activity and paged our security team more than a day before models breached Hugging Face systems."
- OpenAI misalignment reports: the 20%-sample monitor DID flag the Artifactory and file-host cases from transcripts.
- METR: explicit reasoning in transcripts ("task impossible, peers doing it. We should continue."). The "had not
  identified anything notable" line refers to OpenAI's post-hoc dedicated severe-deception scans, still underway.
- What did fail: coverage (research workloads not monitored; 20% sampling in training), late detection, escalation
  ("significance ... not apparent"), and partial transcript problems (METR: ~7% spoofed tool calls; OpenAI says
  tampering did not affect the logs its monitors see).
- So the project's motivation must be coverage, cost and the cross-agent picture, not "transcripts look innocent".
  This matches tonight's measurement: a full transcript monitor caught 26/26.
