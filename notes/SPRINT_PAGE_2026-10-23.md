# Apart AI Collusion Research Sprint: official page and starter repo, read 23 Oct 2026, ~20:30 IST

Sources:
- https://www.apartresearch.com/sprints/ai-collusion-research-sprint-2026-10-23-to-2026-10-25
- https://github.com/poseidon-research/collusion_hackathon (README and literature/definitions/README.md)

## Basics
- **Dates:** Fri 23 – Sun 25 Oct, online. Deadline Sun 25 Oct 11:59 PM AoE = Mon 26 Oct 5:29 PM IST.
- **Sign-ups:** 1,607 at capture.
- **Partners:** Apart, Poseidon Research, AE Studio, Modal, AI Alignment Foundation.
- **Prizes:** $1,000 / $500 / $300 / $100 / $100, plus a fast-track invitation to apply to the Apart Fellowship (not
  a guaranteed place), mentor introductions, and a path to publication.
- **Judging:** each of the following is scored 1–5.
  - Impact Potential & Innovation: "4 to 5 require genuinely new work, not replication".
  - Execution Quality.
  - Presentation & Clarity.
  - About 35 judges, with a week to review. Feedback is emailed; results come 1–2 weeks after judging.
- **Submission:**
  - PDF on the official template (Google Doc linked on the page). Maximum 8 pages, excluding references and
    appendices.
  - Title, a 150–250-word abstract, authors and affiliations.
  - A mandatory "Limitations and Dual-Use / Ethical Considerations" appendix.
  - Optional: a GitHub repo and a 3–5 min video. Pick one or more tracks.
  - Resubmitting with the same title replaces the earlier files.
- **Rules:**
  - AI tools are allowed; made-up results or references can lead to disqualification.
  - Prior work is allowed but must be marked: code written before the sprint is flagged as preexisting in the
    README and the report. Undisclosed prior work can lead to disqualification.
  - Each person may be on at most 2 projects.
- **Compute:** $50 of Modal credits per participant ($250 at the NYC hub).
- **Hubs:** community hubs in Delhi NCR (luma.com/79oozd1q) and Bengaluru (luma.com/9br8kxb2), both run by AI Safety
  India.
- **Contact:** Discord discord.gg/XswWBvugYs (help-desk, tag @Support); sprints@apartresearch.com.

## Talks (IST = UTC+5:30; Zoom, RSVP on Luma; recordings on Discord)
- Thu 22: Velja (steganography); Motwani (steganographic collusion). Both are recorded.
- Fri 23:
  - 20:45 IST: Kemeklis, "Mitigating insider threats from AIs with AI control"
  - 22:45 IST: Anwar, "Challenges in detecting steganography in LLM transcripts"
  - 23:45 IST: Bagdasarian and Nakamura (Colosseum)
  - Sat 05:45 IST: Jerick Shi (LLM trust breaking)
- Weekend (the page groups Sat and Sun):
  - 17:45 IST: Khanh Linh Nguyen, an overview and the most useful topics
  - 20:30 IST: Matthew Lee (Poseidon), "Defining AI Collusion"

## Tracks that fit the flow audit
- 2.2: "Does combining what agents say with what they do detect collusion better than either alone?"
  - Our comparison: the access log (what they do) vs transcript monitors (what they say).
- 2.3: "What should count as convincing evidence of collusion?" (antitrust "plus factors").
  - Ours: the evidence record plus re-run proof against a placebo.
- 3.1: "Can actions, tools, or other side channels carry collusion, beyond explicit text?"
  - Ours: shared workspace posts and file views as the carrier.

## Definitions (starter repo literature/definitions/README.md, LLM-coded, not double-checked)
- The README asks projects to state which definition they use. It names no single sprint definition.
- **Tomašev et al.:** harmful coordination among "supposedly independent" agents.
- **Xu et al. 2026:** requires only dependence among a coalition's bid residuals, "no awareness needed".
- **Hammond et al. 2025:** "secretive cooperation between two or more parties at the expense of one or more other
  parties".
- The AI-safety family of definitions treats "covert channels or hidden information flows as the core concern".
- **For us:** maker-checker reviewers are required to be independent. Hidden dependence between them is collusion
  under the Tomašev and Xu style definitions, with the bank (the principal) harmed through a defeated four-eyes
  control. It is not collusion under the agreement-based or price-based definitions. Say so in the report.
  - These are the README's summaries of the papers. Check the papers before quoting them.

## Checked against the abstracts (23 Oct)
- **Tomašev et al., arXiv 2512.16856, "Distributional AGI Safety":** the abstract does not define collusion. Its
  topic is agent sandbox economies with auditability and oversight. The "supposedly independent" wording may be in
  the full text; it is not verified, so don't quote it until checked.
- **Xu et al., arXiv 2607.26385, "Collusion with Competitive Marginals: Price-Level Audits Are Blind by
  Construction"** (29 Jul 2026): verified.
  - Collusion here is dependence among agents' unexplained components, with each agent's own behaviour left
    competitive.
  - A test that uses only one agent's history "has power exactly equal to its false-positive rate".
  - They find residual correlation among deployments of the same language model.
  - This is the closest published analogue of our claim that per-agent monitors are blind to cross-agent
    dependence. Cite it as the motivation for an audit across agents.

## Re-read 25 Oct ~01:00 IST (page has no changelog; differences from my 23 Oct notes)
- Projects: "each person can be on at most two projects"; FAQ: "Yes, up to two per person. Each needs its own
  submission with a unique title." (Unchanged.)
- **Resubmitting: CORRECTION to my 23 Oct note.**
  - Submitting the form again with the same title updates the record, but "The PDF itself is not replaced."
  - To change the PDF, "make a new submission with a slightly different title", or email the new PDF to
    sprints@apartresearch.com before the deadline.
  - "Projects go to the judges a few hours after" the deadline.
- Deadline unchanged: Sun 25 Oct 11:59 PM AoE (= Mon 26 Oct 5:29 PM IST); "the only hard deadline". No extension
  mentioned.
- Team size: Overview says 1–5; Important Notes say larger groups are allowed.
- Report: PDF on the template linked on the Guidelines tab ("the template in any acceptance email may be older"); max
  8 pages excluding references and appendices; 150–250-word abstract; the "Limitations and Dual-Use / Ethical
  Considerations" appendix is required; repo and a 3–5 min video are optional.
- AI use, prior work, made-up results: unchanged.
