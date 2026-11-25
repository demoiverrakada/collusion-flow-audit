# Past Apart sprints: what wins and what impact it has (2026-10-13)

Four parallel searches over 8 past sprints (Apart project pages with public reviewer comments, PDFs, arXiv,
LessWrong, Wayback). Numeric judge scores are never published; only written critiques. Tracks were mostly
inferred. Downloads are in /tmp/apart{A,B,C,D}_* (temporary).

## Sprints covered
| Sprint | Date | Projects | Format |
|---|---|---|---|
| AI Incident Response | Sep 2026 | 231 | 5 tracks + numbered example ideas; same rubric as Collusion |
| Digital Minds Research Sprint | Aug 2026 | 233–237 | 6 tracks; same rubric |
| Secret Loyalties | Jul 2026 | 177 | 5 tracks + open questions; 3 shared blind organisms (≥46 teams audited them) |
| AI Control 2026 | Mar 2026 | 125 | 4 tracks; 2–3 judges per project |
| Technical AI Governance | Jan–Feb 2026 | 47 | 5 tracks; 17 judges |
| AI Manipulation | Jan 2026 | 70 | 4 tracks; rubric line "For scores of 4-5: is this actually new to the field, or replicating recent work?" |
| Multi-Agent Security Research Sprint | Feb 2024 | 3 | 3 directions |
| Multi-Agent Safety Hackathon (CAIF) | Sep–Oct 2023 | 21 | prize = co-authorship on the CAIF report |
(+ Concordia Contest 2024: 5 projects, no winners posted; Economics of TAI 2025: 12 projects, none on collusion.)

Prizes in 2026: $1,000 / $500 / $300 / $100 / $100. Odds of a top-5 place ≈ 2–4%.

## What separates winners (consistent across sprints)
1. **A measure that can say no.** Executed code, programmatic graders, rules pinned to the date, primary legal
   text. Judge (Digital Minds 2nd): "the measurement path contains no model judgement, so the instrument can
   actually fail."
2. **A controlled contrast, not a demo.** Baseline vs treatment, sham/matched controls, positive control, null
   decoy. Shippable tools and dashboards without a comparison did not place.
3. **Attack your own method and report failures.** Broken detectors, failed preregistered predictions, a sham
   control explaining 59% of the effect, an appendix of designs that would have given false results: all praised.
4. **Narrow claims, finding-as-title.** "Readable but Not Causal", "Omission Attacks". Overclaiming cost winners
   points; "focus on supporting a smaller set of claims"; a 32-page report and buried leads were penalised.
5. **Novelty is checked against named papers.** "Heavily inspired by existing work" cost a point; "clear about
   what's new and what's replicatory" was praised. State the gap in one line, ideally from the organisers' text.
6. **Reproducible and public.** Judges re-ran numbers and flagged dead links; a private repo was "a scoring
   problem". A script that regenerates every number is a plus.
7. **Solo works.** Both 1st places in Aug and Sep were solo; 4 of 11 in Jul/Mar.
8. **When everyone uses the same infrastructure, rigour decides** (Jul 2026); when the field is open, a new attack
   class can win at tiny n (Mar 2026: 5 hand-made traces).
9. Recurring criticisms even of winners: one seed, n = 5 per cell, no error bars, unvalidated LLM judge, no
   false-positive rate, overclaiming.
10. AI writing: disclosed AI use was never penalised; unclear generated-sounding prose was ("I stopped reviewing
    after section 3.7 due to excessive AI-written text"). The Collusion rules say such reports are not scored.
11. Many winners built on their own earlier work (course project, SPAR idea, own paper/blog); allowed if
    disclosed. Two 2026 winners had pre-sprint commits with no disclosure found — a disqualification risk.

## Impact after winning
- 2026 winners: Aug/Sep — no arXiv or LessWrong follow-ups yet. Jan — 5 of 10 have arXiv/LW follow-ups within
  9 months (mostly by people already in research orgs; follow-ups fixed exactly the reviewer-named gaps). Mar/Jul —
  one case of outside uptake (Omission Attacks, via a third-party LW proposal).
- Biggest historical impact (2023–24): DarkBench (ICLR 2025 Oral, from a MASec 2024 1st place carried through a
  second sprint), EscalAtion (FAccT 2024, 117 citations), the CAIF Multi-Agent Risks report case studies (214
  citations), and Secret Collusion (NeurIPS 2024, 144 citations) — which did not place.
- Placement and impact are loosely linked. Impact came from a follow-up that added scale and the missing
  controls, usually with senior collaborators or an existing agenda.
- Apart says the top 5–20% of teams are invited to Apart Studio, and ~40% of those go on to the Fellowship.

## Collusion at Apart so far
- Mostly steganography and monitor-collusion setups (AI Control 2025/2026). In AI Control 2026 none placed:
  "the setup feels contrived"; "a lot of overlap with e.g. CASE"; "the attacks fail to trick the trajectory
  monitor". Exception: "Schelling coordination via agentic loops" took 2nd in AI Control 2025.
- Market/pricing collusion is almost absent: Economics of TAI 2025 posted an "Algorithmic Collusion Simulation"
  idea and got zero such projects.
- Nearest past projects to 1.2: "Dormant Swarm Notes" (Sep 2026: fresh honest agents adopt a concealment
  directive left in a workspace note; reviewers asked for "an equally visible benign-note control"),
  "Sentinel's Dilemma" (inserted monitor agent catalysed coordination; one run per condition), "Behavioral Residue
  After System-Prompt Swaps" (Aug 2026, single agent).
- Scoop check: no past Apart project replaces an agent after collusion forms. But the brief spells out the 1.2
  method, so expect several teams on it.

## Implications for 1.2
1. Expect a crowd on 1.2 with the same starter repos: compete on controls and rigour (Jul 2026 pattern).
2. Lead with the one-line gap ("no study swaps a model after collusion forms") and a finding-as-title.
3. Controls that answer predictable reviews: fresh-pair baseline (re-derived vs carried collusion), history-removed
   arm, a neutral/benign-notes control (the Dormant Swarm Notes critique), the punishment test (real collusion vs
   failure to compete), several seeds with confidence intervals, time-to-recover.
4. Measure the incumbent's response after the swap (human studies: incumbents caused most breakdowns).
5. Public repo with a script that regenerates every number; label the 11 Oct preview as prior work.
6. Keep the report short (≈4–8 pages + appendix) and in your own words.
7. Impact depends on the follow-up: plan a write-up after the sprint and use the Studio/Fellowship route.
