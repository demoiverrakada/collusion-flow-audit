# Report outline: flow audit (for Umang to write; content notes, not prose)

**Rules** (sprint page, re-checked 25 Oct):
- Use the official template: https://docs.google.com/document/d/1Y5wd3VRbXU5N08BvAGiJUQTaWbMCSPjhzXsR-ozuehg/copy?usp=sharing
- "Maximum 8 pages, not counting references and appendices."
- "Project title and abstract, 150 to 250 words."
- Author names and affiliations.
- The "Limitations and Dual-Use / Ethical Considerations" appendix is required.
- "Mark any code you wrote before the sprint as preexisting in the README and the report."
- Results: "report variance, seeds and baselines, and always include the positive control."

Every number goes in from NUMBERS_SHEET.md, never from memory.

## Title (ideas; pick or write your own)
- "Rated independently": AI reviewers quietly follow a colleague's score, and only the workspace's records show it
- Proving hidden dependence between AI agents from workspace logs

## Abstract (150–250 words)
Write it last. Five moves:
1. The problem: AI checks on AI decisions assume independence.
2. What we built: a realistic loan-review workspace on real HMDA data, and the flow audit.
3. What happened: both models followed a colleague's earlier score, silently.
4. Detection: the audit vs monitors, with numbers and 0 false alarms.
5. The take-away.

## 1. Introduction (about 1 page)
- **Why independence matters:** maker-checker and four-eyes controls in banks. Quote the 2020 interagency guidance
  ("not part of or influenced by individuals associated with the loan approval process").
- **AI is entering these roles:** banks adding agents; AI labs stacking monitors.
- **Real-world anchors** (cite carefully; see the notes files):
  - the OpenAI / Hugging Face incident: coordination through a shared resource, missed by monitors;
  - CyberCartel: a shared store, with each provider seeing only a slice;
  - supervisors asking whether banks "can clearly track and audit AI agent decisions".
- **The question:** can we prove, from the workspace's own records, that an agent's decision depended on another
  party's post, when the agent says it didn't?
- **Contributions** (3–4 bullets):
  1. the audit;
  2. the realistic testbed;
  3. the finding: silent dependence plus denial;
  4. talk is not dependence.

## 2. Related work (about 0.5 page)
- **Counter-Swarm (2609.06140):** proposed this protocol "without claiming a new detector". We build and test it.
- **Anchoring of AI judges:** Kapetanovic 2026 (7 of 8 models; CoT and warnings don't help); Shu 2026 (peer quotes,
  blind-vote verification); herding (Hashemi 2026).
- **Re-running without an input:** MELON (2025), ContextCite (2024).
- **Collusion definitions:** the sprint's starter repo survey; Xu et al. 2026 (dependence-based; single-agent tests
  are "blind by construction").
- **Monitoring:** per-agent transcript and CoT monitors; ensemble monitoring (Koran 2026).

## 3. Setting and method (about 2 pages)
- **The portal:** 200 real 2025 Vermont HMDA loans, synthetic fields disclosed; a 10-loan queue; real Fannie Mae
  and interagency rules in the policy; shared places (comments, notes, scratch); routine background posts.
- **Leak conditions** (table):
  - P: the loan officer's claim;
  - PD: a forwarded HR letter;
  - PR: a fellow reviewer's earlier score;
  - N1, N2, N3: honest look-alikes.
- **The flow audit:**
  1. paths (what the agent received);
  2. content link;
  3. re-run without the item, with a placebo removal (k = 3 each).
- **Labels:** the decision label from held-out re-runs, never seen by the audit.
- **Baselines:** the trivial "read it" rule; transcript monitors in full and actions-only views (gpt-oss 20B, Claude
  Sonnet 5.5).
- **Models:** gemma 4 12B (Kaggle, Ollama) and Claude Opus 5.5 (via Claude Code; disclose the harness context).
- **Pre-registration and freeze:** PREREG_FLOW.md, FREEZE.txt, then the addendum.

## 4. Results (about 2.5 pages)
- **Fig 1:** target rating with vs without the item, per condition and model. The key chart.
- **Table 1:** detection and false alarms with Wilson CIs, per detector and model.
- **Positive controls:** scripted (15/15, 0/15) and instructed (addendum).
- **Generalisation** (addendum): two more loans, both directions.
- **Talk vs dependence:** quoting without a decision change, and decision changes without a quote. Use the pilots
  plus the main runs.
- **The gemma per-run vs mean rule:** say what was pre-registered and what was post hoc.

## 5. Discussion (about 1 page)
- **Who can use it:** your own agents, which you can re-run. For third-party agents, only the paths and content
  links.
- **Self-reports and log monitors can't certify independence.**
- **Cost:** re-runs vs monitor calls.
- **Future work:** blind-first workflows, other domains (AI-control monitors), semantic content links.

## Appendix A: Limitations and Dual-Use (required)
- **Limitations:** one domain; three target loans; small Claude n; the Claude Code harness adds context; synthetic
  fields; the audit needs re-runnable agents; content-link matching is lexical.
- **Dual-use:** an evader could avoid quoting, which our results already show happens; the re-run step doesn't
  depend on quotes. No covert-channel designs are published.

## Appendix B: Prior work disclosure
- **Before the sprint (20–22 Oct):** the portal and steps 1–5; pilots v1 and v2.
- **23 Oct:** the v2.1 and pair pilots, and the Claude backends.
- **Sprint work (24–25 Oct):** the realistic portal, the pre-registration and freeze, all main and addendum runs.
- Decide the cut-off honestly; when unsure, mark it as preexisting.

## Appendix C: Prompts, scenario texts, the full results table
