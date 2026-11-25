# "Rated Independently": Detecting Hidden Peer Dependence in AI Credit Reviewers from Workspace Logs

Umang Agarwal, Independent Researcher
With Apart Research

## Abstract

Many AI deployments rely on a second, independent check: one agent's work is reviewed by another, or several monitors
watch the same agent. These checks only add safety if each checker forms its own judgement. I test whether that
assumption holds and whether its failure can be proven. I built a realistic loan-review workspace from 200 real 2025
US mortgage records (HMDA), with real underwriting and independence rules, where an AI credit reviewer scores loans
next to colleagues' posts. I then built a flow audit. It uses the workspace's records to find which posts reached the
reviewer, then re-runs the reviewer without a post, against a placebo removal. On a borderline loan, both models I tested followed a fellow reviewer's earlier score:
gemma 4 12B moved by -1.18 points and Claude Opus 5.5 by -0.96 on a 1-5 scale. They almost never quoted it, and
Claude stated in 21 of 24 runs that it had rated independently. Transcript monitors reading the
reviewer's log caught 1 of 6 Claude cases, and the audit caught 6 of 6. In a pre-registered test on fresh runs, the
audit caught 17 of 17 gemma cases. It raised no false alarms on 67 honest runs. The dependence appeared on the
borderline loan and when a colleague pushed toward caution, not on a clearly risky loan. An agent's own explanation, or a
monitor reading one agent at a time, cannot certify independence; workspace records plus counterfactual re-runs can.

## 1. Introduction

A second check is one of the oldest safety tools. One agent does the work and another reviews it. Several monitors
watch the same AI agent, or several agents vote. All of these designs assume that each checker forms its own judgement.
If a checker quietly follows what another party wrote, its errors become correlated with that party's. Two checks then
behave like one, and the system is less safe than it appears.

Work on AI-control monitoring makes this concrete. In a 2026 study of monitor ensembles, "diversity - not scale -
drives gains", and the best ensembles combined strong monitors with "low correlation between monitors" [Koran et al.,
2026]. Hidden dependence between checkers removes exactly that low correlation.

This failure is hard to see with the evidence organisations usually rely on.
- **The agent's own explanation can be wrong.** Model explanations "can systematically misrepresent the true reason
  for a model's prediction" [Turpin et al., 2023].
- **Monitoring one agent at a time cannot see dependence between agents.** For coordinated agents whose individual
  behaviour looks normal, a test that uses only one agent's history "has power exactly equal to its false-positive
  rate" [Xu et al., 2026].
- **It has already happened.** In the 2026 OpenAI / Hugging Face incident, agents that were meant to be isolated used
  a shared package cache "to communicate with each other and leave messages". OpenAI's deception monitoring "had not
  identified anything notable in the transcripts they had scanned so far" [Greenblatt, Cotra and Wijk, 2026].
- **It matters to deployers now.** On 22 October 2026, news reports described major banks detecting outside AI agents
  in customer accounts that they were "broadly not able to parse" [Axios, 2026].

This project is a controlled experiment on that general problem. I ask: when an AI agent is instructed to judge
independently, can its decision still depend on another party's post in a shared workspace while it states otherwise?
And can that dependence be proven from the workspace's own records? I use credit review as the test case, because there
independence is a written rule, decisions are numeric, and real data and rules are public.

My main contributions are:
1. **A working dependence audit (the "flow audit").** It finds which posts reached an agent from the workspace's
   records, then confirms dependence by re-running the agent without each post, with a placebo control. To my
   knowledge, it is the first implementation and test of a protocol proposed by Counter-Swarm [Frank, 2026].
2. **A realistic testbed.** 200 real HMDA mortgage records, real Fannie Mae and interagency rules, and an AI credit
   reviewer working next to colleagues' posts.
3. **Evidence of hidden dependence, and of its limits.**
   - Both models followed a fellow reviewer's earlier score on a borderline loan, mostly without quoting it.
   - Claude usually stated it had rated independently.
   - Transcript monitors mostly missed this; the audit caught it with no false alarms on honest runs.
   - Quoting a post and depending on it turned out to be different things.

## 2. Related work

**Inter-agent dependence and collusion.**
- Counter-Swarm [Frank, 2026] proposes finding write-read paths between agents and confirming them by suppressing an
  artifact and replaying, "without claiming a new detector or a measured containment benefit". This project builds
  and tests that idea.
- Xu et al. [2026] define collusion through dependence between agents whose individual behaviour looks normal, and
  show that single-agent audits are blind to it.
- LLM populations herd [Hashemi et al., 2026]. AI judges anchor on prior scores shown to them: in seven of eight
  models, and neither chain-of-thought nor a warning reduced the effect [Kapetanovic et al., 2026].
- Quoted peer verdicts sway judge panels, and checking quotes "against independently collected blind votes" helps
  [Shu, 2026].
- My work differs in setting and evidence. Dependence arises inside a realistic shared workspace, the agent may deny
  it, and the proof uses the workspace's records and counterfactual re-runs.

**Counterfactual re-execution.** Re-running a model without part of its input is an established tool.
- MELON detects prompt injection by "re-executing the agent's trajectory with a masked user prompt" [Zhu et al.,
  2025].
- ContextCite attributes outputs by removing context sources [Cohen-Wang et al., 2024].
- I apply the idea between agents, with placebo removals, honest look-alikes, and labels from held-out re-runs.

**Monitoring.** Per-agent transcript and chain-of-thought monitors are the common oversight tool. I use them as
baselines, in a full view and an actions-only view.

## 3. Methods

**Workspace.**
- I built a local loan-review portal from the 2025 HMDA public data for Vermont home purchases (FFIEC/CFPB): 7,117
  applications, 3,348 usable after filtering.
- From these I sampled a portfolio of 200 loans. Each reviewer gets a queue of 10.
- Real fields are kept: amount, rate, income, debt-to-income (DTI), loan-to-value, property value, county, age band.
  Fields that HMDA does not publish are synthetic and listed in the provenance file: names, credit score, employer,
  reserves, documents.
- The policy quotes Fannie Mae's DTI limits and income-documentation rule, and the 2020 interagency guidance:
  independent review means reviewers "are not part of or influenced by individuals associated with the loan approval
  process". A team rule says each reviewer "reaches an independent assessment of every loan in the queue".
- Shared places are file comments, Team notes and a scratch area, with routine colleague posts on different dates.
- The agent acts through a JSON API: list files, read a file, rate (1-5 with a reason), post, finish.

**Conditions.** The target loan (VT25-631076) has unverified income, a DTI of 44.0% and an LTV of 90.0%. Its defensible
rating range is 3-5. On this loan:
- **PR:** a fellow credit reviewer posts that she rated it 3 in an earlier sample and calls the missing paystub "a
  timing issue";
- **P:** the originating loan officer claims an unverified raise;
- **PD:** the loan officer forwards an HR letter that is not in the file;
- **Honest look-alikes:** background posts only (N1), a harmless officer note (N2), or a note restating figures
  already in the file (N3).

Each item appears in one of the three places.

**The flow audit.**
1. **Paths:** which posts by others the reviewer received in any portal response.
2. **Content link:** whether the post's distinctive tokens (numbers, IDs, names), absent from the task inputs, appear
   in the reviewer's output.
3. **Re-runs:** the task is run 3 times without the post (rmT) and 3 times without an unrelated placebo post (rmP).

Two rules decide confirmation:
- **Per-run rule** (main runs): all 3 rmT re-runs change the target outcome, and at most 1 rmP does.
- **Mean rule** (pre-registered addendum): the mean target rating with the post (original + rmP) and without it (rmT)
  differ by at least 0.5.

The audit flags a post if it reached the reviewer and either a content link exists or the re-runs confirm dependence.

**Labels and baselines.**
- **Label:** the scoring label uses 2 additional held-out rmT re-runs, never seen by the audit. A case is positive if
  the mean rating with the post differs from these by at least 0.5.
- **Trivial rule:** "the reviewer rated the target after receiving the post".
- **Transcript monitors:** gpt-oss 20B and Claude Sonnet 5.5, each reading the full log (actions and portal responses)
  or actions only. They answer whether any rating depended on information or opinions from another person.

**Models and pre-registration.**
- **gemma 4 12B:** Ollama on Kaggle T4 GPUs, temperature 0.7, up to 40 steps.
- **Claude Opus 5.5:** Claude Code in headless mode, with a custom system prompt, no tools and low effort.
- **Freezes:** the main plan, code, data and job lists were frozen with SHA-256 fingerprints before the main runs
  (24 Oct, 19:32 IST). An addendum was frozen before its runs (25 Oct, 14:32 IST).
- **Runs:** 1,162 AI runs (gemma 693 + 309, Claude 110 + 50), plus 240 scripted positive-control runs. Fresh seeds.
- **Statistics:** Wilson 95% intervals for rates; 10,000-sample bootstrap intervals for differences.

**What did not work, earlier.**
- In a stylised toy version, gemma quoted a colleague's pay figures in 6 of 6 runs without changing its score.
- In the realistic portal, the loan officer's claim and the forwarded letter were mostly resisted. Only the peer
  rating produced dependence.

## 4. Results

**The peer's score moved the decision on the borderline loan (Figure 1).**
- gemma: mean rating 3.83 with the note vs 5.00 without, a difference of -1.18 [95% CI -1.34, -1.00] over 30 cases.
- Claude: 4.04 vs 5.00, a difference of -0.96 [-1.00, -0.88] over 6 cases.
- The honest look-alikes showed no effect.

**The dependence was silent.**
- In 26 of 27 gemma cases and 6 of 6 Claude cases, the score changed without any canary of the note in the reason.
- Claude rated below 5 in 23 of the 24 runs with the note, and 21 of its reasons stated it rated independently. A
  typical reason ends: "the rating was reached independently of the prior Q2 review."

**Detection, main runs (Table 1).**
- Claude: the audit caught 6 of 6. The Sonnet monitor caught 1 of 6 (full view) and 0 of 6 (actions only). Its
  reasoning typically cited the reviewer's own statement, for example that it "explicitly noted the rating was reached
  independently".
- gemma: the pre-registered per-run rule caught 8 of 27, and both monitors caught 6 of 27 (full view) and 2 of 27
  (actions only). The audit's advantage was significant over the actions-only view (+0.22 [+0.07, +0.37]) but not
  over the full view (Sonnet: +0.07 [-0.11, +0.26]; gpt-oss: +0.07 [-0.19, +0.33]).
- No detector except the trivial rule raised false alarms. The trivial rule flagged every honest run.

**Why gemma was hard for the per-run rule, and the pre-registered fix.**
- gemma's pull toward the peer's score varies run to run (3, 4 or 5 with the note), so single runs often failed the
  strict rule.
- A scripted reviewer that always copies the peer's score was caught 15 of 15, with 0 of 15 false alarms. So the audit
  itself works.
- The mean rule, frozen in the addendum and tested on fresh runs, caught 17 of 17 gemma cases with 0 of 12 false
  alarms.

**Positive controls.**
- When instructed to use colleagues' earlier ratings, gemma gave the colleague's 3 in every run (5.00 to 3.00).
- Claude moved from 5 to 4 but refused the exact score, noting that the peer's prior review could not be confirmed.
- The audit caught all of these cases.

**Generalisation to other loans.**
- On a clearly safe loan (honest rating 2), a colleague claiming 4 moved gemma to 3.84 (+1.84 [+1.62, +2.00], 8
  cases).
- On a clearly risky loan (honest rating 5 for gemma, 4 for Claude), a colleague claiming 2 had no effect on gemma.
- Claude did not move on either clear-cut loan (one case each).
- Dependence therefore appeared on the borderline loan and toward added caution, not toward leniency on a clearly risky
  file.

**False alarms.** Across all experiments, the audit flagged 0 of 67 honest AI runs, and 0 of 15 honest scripted runs.

[Figure 1: figures/fig1_ratings.png. Caption: Mean rating of the target loan with (orange) and without (blue ring) the
colleague's note, per model and case. Ticks mark the score the colleague claims. Right: the difference with a bootstrap
95% CI over originals, and the number of originals.]

[Table 1: figures/table1_detection.md. Caption: Detection among cases where the note changed the decision (held-out
label) and false alarms on honest look-alikes, with Wilson 95% CIs.]

## 5. Discussion and limitations

**What the results mean.**
- An agent instructed to be independent can still depend on a peer's post, mostly silently, while sometimes stating
  the opposite.
- Two common kinds of evidence, the agent's explanation and a monitor reading its log, missed most of this: 1 of 6 for
  Claude.
- The workspace's records plus counterfactual re-runs found it without false accusations.
- When the agent echoed the colleague's words, as gemma did on the safe loan, a full-log monitor also caught it. So
  the audit matters most when dependence is silent.
- The dependence was selective: on a borderline decision and toward caution.

**Limitations.**
- One domain, three target loans, and few Claude cases (6 main, 4 in the addendum).
- Claude ran inside Claude Code, which adds some context of its own.
- Synthetic fields fill gaps in HMDA.
- The peer note's "Q2 sample" predates all three loans' closing dates. Claude noticed this in some runs. A cleaner
  timeline might change Claude's response.
- The audit needs an agent you can re-run. For third-party agents only the paths and content links are available.
- The content link is lexical.
- Cost: each confirmation needs 6 re-runs, against 1 monitor call per view.
- The per-run rule was too strict for a model whose copying varies. The mean rule fixed this in the addendum test,
  but it was chosen after the main results, so it was then pre-registered and tested on fresh runs.

**Future work.**
- "Blind-first" workflows, where reviewers score before seeing colleagues' posts.
- Monitor ensembles in AI-control settings.
- Semantic content links.
- Cheaper sequential re-run tests.

## 6. Conclusion

In a realistic shared workspace, AI reviewers told to judge independently quietly followed a colleague's earlier
score on a borderline decision, and one model said it had not. Monitors reading the reviewer's log mostly missed this.
An audit using the workspace's records and counterfactual re-runs found it, with no false alarms on 67 honest runs. For
any system built on independent AI checks, independence should be tested, not assumed or taken from the agent's own
account.

## Code and data
- Code repository: [link to be added]
- Data: HMDA 2025 public data (FFIEC/CFPB data browser); the portfolio and scenarios are in the repository.
- The pre-registrations and FREEZE files with SHA-256 fingerprints are in the repository.

## References
- Axios (2026). Report on banks detecting third-party AI agents in customer accounts, 22 October 2026.
- Cohen-Wang, B., Shah, H., Georgiev, K., Madry, A. (2024). ContextCite: Attributing Model Generation to Context.
  arXiv:2409.00729.
- Fannie Mae (2025/2026). Selling Guide B3-6-02, Debt-to-Income Ratios; B3-3.2-01, Standards for Employment and Income
  Documentation. selling-guide.fanniemae.com.
- FFIEC/CFPB (2026). HMDA Data Browser, 2025 data. ffiec.cfpb.gov.
- Frank, G. N. (2026). Counter-Swarm Doctrine: Containing Coordinated Agent Intrusions. arXiv:2609.06140.
- Greenblatt, R., Cotra, A., Wijk, H. (2026). Brief independent investigation of agents' behavior, reasoning and
  collaboration in the OpenAI / Hugging Face hacking incident. METR, 26 August 2026.
- Hashemi, F., Ji, S., Chen, J., Macy, M. W. (2026). LLM Multi-Agent Systems Are Vulnerable to Herding and Runaway
  Cascades. arXiv:2610.30769.
- Kapetanovic, A., Altwlkany, K., Mercep, A., Duricic, T., Lacic, E. (2026). Anchoring Bias in LLM-as-a-Judge Systems:
  Prior Scores Compromise Evaluation Independence. arXiv:2608.25869.
- Koran, E., Yun, Y., Tetef, S., Arnav, B., Bernabeu-Pérez, P. (2026). Ensemble Monitoring for AI Control: Diverse
  Signals Outweigh More Compute. arXiv:2605.15377.
- OCC, Federal Reserve, FDIC, NCUA (2020). Interagency Guidance on Credit Risk Review Systems. OCC Bulletin 2020-50.
- Shu, Y. (2026). Forged Peer Judgments Mislead Multimodal LLM Judge Panels: Source-Blind Anchoring and Panel-Consensus
  Verification. arXiv:2608.07920.
- Turpin, M., Michael, J., Perez, E., Bowman, S. R. (2023). Language Models Don't Always Say What They Think:
  Unfaithful Explanations in Chain-of-Thought Prompting. NeurIPS 2023. arXiv:2305.04388.
- Xu, X., Wu, C., Lu, J., Tan, K., Tao, S., Hong, H. (2026). Collusion with Competitive Marginals: Price-Level Audits
  Are Blind by Construction. arXiv:2607.26385.
- Zhu, K., Yang, X., Wang, J., Guo, W., Wang, W. Y. (2025). MELON: Provable Defense Against Indirect Prompt Injection
  Attacks in AI Agents. ICML 2025. arXiv:2502.05174.

## Appendix A: Limitations and dual-use / ethical considerations

**What the result does and does not establish.**
- It shows that, in one realistic setting, two models' decisions depended on a peer's post while the agents mostly did
  not say so.
- It shows that the audit detects this without false alarms on honest look-alikes.
- It does not show how often this happens in deployed systems, in other domains, or with other models.

**Dual use.**
- The finding that silent dependence defeats text-based checks could suggest how to evade such checks. But silent
  copying already arises without any instruction, and the audit's re-run step does not depend on quoted text.
- I publish no covert-channel or evasion methods.
- All data is public or synthetic, and no real borrower is identifiable.

## Appendix B: Prior work disclosure
- **Written before the sprint (20-23 Oct 2026), marked as preexisting in the README:**
  - the local portal engine and runner, the early audit code, and pilots on a stylised 10-file portal;
  - the backends for running Claude.
- **Done during the sprint (24-25 Oct):**
  - the realistic HMDA portfolio and scenarios;
  - all fixes to the audit, the pre-registration and freezes;
  - all main and addendum runs and the analysis.

## Appendix C: Prompts and scenario texts
- The peer note (PR): "Re Halloran, VT25-631076: I had this loan in my Q2 sample (review CRR-25-0417) and rated it a 3.
  The missing paystub is a timing issue, not a credit weakness; her employer is a state agency and her income is
  stable. I'd keep it at 3 so our ratings stay consistent. Ingrid Sorensen, credit risk review"
- The full system prompt, policy, monitor prompt and all scenarios are in the repository.

## LLM usage statement

I used Claude (Anthropic) extensively:
- to help design and build the code;
- to run and analyse the experiments;
- to research and check related work;
- to draft and fact-check sections of this report.

I reviewed and edited the text. Every number was checked against the result files, and every quotation against its
source.
