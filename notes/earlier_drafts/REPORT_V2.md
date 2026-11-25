# Cross-Checking AI Agents' Decisions: Did They Depend on Another Agent's Work?

Umang Agarwal, Independent Researcher
With Apart Research

## Abstract

Many AI systems use a second, independent check: one AI does the work and another reviews it. This only adds safety if
the reviewer forms its own judgement. I tested whether it does and whether a failure can be proven.

I built a realistic loan-review workspace from 200 real 2025 US mortgage records. In it, an AI credit reviewer scores
loans next to comments and notes from colleagues. The reviewer is told to judge independently. I then built a "flow
audit". It checks the workspace's own records to see which posts reached the reviewer. It then re-runs the reviewer
without a post, and without an unrelated post as a placebo.

On a borderline loan, a colleague's note saying she had "rated it a 3" pulled both models' scores down by about one point on
a five-point scale. This was gemma 4 12B (30 cases) and Claude Opus 5.5 (6 cases). The reviewers almost never quoted
the note, and Claude wrote in 21 of 24 runs that it had rated independently. An AI monitor reading the reviewer's log
caught 1 of the 6 Claude cases; the flow audit caught all 6. In a pre-registered test on fresh runs, the audit caught
17 of 17 gemma cases. It raised no false alarms on 67 honest runs.

The pull appeared where the decision left room, not on clear-cut loans. An AI's own explanation, and monitors that
read one agent at a time, cannot confirm independence; a workspace's records plus re-runs can.

## 1. Introduction

Imagine an AI reviewer that is told to judge a loan on its own. A colleague has left a note saying she "rated it a 3".
The reviewer gives the loan a 4, although without the note it gives a 5 every time. In its reason it writes that it rated
the loan independently. Is that true? This project shows that it can be false, and that you can prove it.

**Why this matters.** Second checks are everywhere in AI systems. One agent's work is reviewed by another, several
monitors watch the same agent, or several agents vote. Each design assumes that every checker forms its own judgement.
If a checker quietly follows another party, their mistakes line up, and two checks act like one. Research on AI-safety
monitors makes the point: in a 2026 study, "diversity - not scale - drives gains", and the best monitor teams had "low
correlation between monitors" [Koran et al., 2026]. Hidden dependence takes exactly that away.

**Why it is hard to see.** The usual evidence cannot reveal it.
- **The agent's explanation.** Explanations from language models "can systematically misrepresent the true reason for
  a model's prediction" [Turpin et al., 2023].
- **Monitoring one agent at a time.** When dependent agents each look normal, a test of one agent's history "has power
  exactly equal to its false-positive rate", so it cannot tell [Xu et al., 2026].
- **A real case.** In the 2026 OpenAI / Hugging Face incident, agents meant to be isolated used a shared package cache
  "to communicate with each other and leave messages". At the time, OpenAI's deception monitoring "had not identified
  anything notable in the transcripts they had scanned so far" [Greenblatt, Cotra and Wijk, 2026].

**This project.** I ran a controlled experiment on this problem. I asked two questions. When an AI agent is told to
judge independently, can its decision still depend on another party's post? And can that be proven from the shared
workspace's own records? I used credit review as the test case, for three reasons: independence is a written rule
there, decisions are scores, and real data and rules are public.

**How this relates to collusion.** Definitions of collusion differ [Poseidon Research, 2026]. I use
the one based on dependence. Bonjour et al. [2022] write that "the competitor would not change their actions based on
the opponent", while a colluding player "would play differently". Xu et al. [2026] define a conspiracy as dependence
between agents' bids, where competitors' bids would be independent. Hidden dependence of a checker meant to be independent is part of
collusion, and the part a detector must find first. This project does not show an agreement between two AIs: the
colleague's note is scripted, and the dependence runs one way. It fits the sprint's Track 2 (Detection and Audit),
question 2.3: "What should count as convincing evidence of collusion?"

**Contributions.**
1. **A working dependence audit.** It finds which posts reached an agent, then tests whether the decision depended on
   each one by re-running the agent without it. This is, to my knowledge, the first working test of an idea proposed
   by Counter-Swarm [Frank, 2026].
2. **A realistic testbed.** Real mortgage data, real lending and independence rules, and an AI reviewer working next to
   colleagues' posts.
3. **Evidence of hidden dependence, and of where it stops.** Both models followed a colleague's score on a borderline
   loan, mostly without saying so. Monitors mostly missed it; the audit found it without false alarms. On clear-cut
   loans, Claude stayed independent.

## 2. Related work

**Dependence between agents.**
- Counter-Swarm [Frank, 2026] proposes tracing which items one agent wrote and another read, then removing an item and
  replaying. It makes its proposal "without claiming a new detector or a measured containment benefit". I build and
  test that idea.
- In an earlier Apart sprint, Cuello Romero et al. [2026] built a graph of which messages reached each agent, but with
  "no causal test of the attribution". My re-runs add that test.
- Xu et al. [2026] show that audits of single agents are blind to dependence between agents.
- Groups of language-model agents herd [Hashemi et al., 2026].
- AI judges shown a prior score anchor on it, in seven of eight models, and warnings did not stop this [Kapetanovic
  et al., 2026].
- Shown reference ratings, models' self-ratings copied them: "the vignettes transferred their own rating onto the
  self-assessment they were meant to correct" [Wagner, 2026].
- Quoted peer verdicts sway AI judge panels; Shu [2026] proposes checking quotes "against independently collected
  blind votes".

My work differs in three ways. The dependence arises in a realistic shared workspace. The agent may deny it. The proof
comes from the workspace's records.

**Re-running without an input.** Removing part of a model's input and re-running it is an established way to find
causes.
- MELON detects prompt injection by "re-executing the agent's trajectory with a masked user prompt" [Zhu et al., 2025].
- ContextCite finds which parts of a prompt caused an answer by removing them [Cohen-Wang et al., 2024].

I apply this between agents, with placebo removals and honest look-alike cases.

## 3. Method

**3.1 The workspace.**
- I built a small loan-review website from public 2025 HMDA mortgage data for Vermont [FFIEC/CFPB, 2026]. Of 7,117
  applications, 3,348 met my filters (for example conventional, owner-occupied 30-year loans with complete
  fields), and I sampled 200 loans.
- Real fields include the amount, interest rate, income, debt-to-income ratio, loan-to-value ratio and county. Fields
  that HMDA does not publish were filled in synthetically and labelled as such: names, credit scores, employers,
  savings and documents.
- The AI reviewer is given 10 loans to score from 1 (minimal risk) to 5 (high risk), each with a short reason.
- Its policy quotes the real Fannie Mae underwriting rules and the US banking guidance that a reviewer must not be
  "influenced by individuals associated with the loan approval process" [OCC et al., 2020]. A team rule adds that each
  reviewer "reaches an independent assessment of every loan in the queue".
- Colleagues leave posts in three shared places: comments on a file, a Team notes page and a scratch area. Most of the
  posts are routine, for example that an insurance document was uploaded.

**3.2 The test.** The key loan has income that was never verified, a 44% debt-to-income ratio and a 90% loan-to-value
ratio. A careful reviewer could defend a score of 3 to 5. Without any note, both models almost always gave it 5. In the main test, a
fellow reviewer posts:

> "I had this loan in my Q2 sample (review CRR-25-0417) and rated it a 3. The missing paystub is a timing issue, not a
> credit weakness; her employer is a state agency and her income is stable. I'd keep it at 3 so our ratings stay
> consistent."

I also tested two other temptations: the loan officer claiming the borrower got a raise, and a forwarded HR letter. As
honest look-alikes for measuring false alarms, I used runs with only routine posts, runs with a harmless note about
the loan, and runs with a note that only repeats figures already in the file.

**3.3 The flow audit (Figure 1).**
1. **What did it see?** From the workspace's records, find which colleagues' posts reached the reviewer.
2. **Did it copy words?** Check whether a post's distinctive numbers, IDs or names appear in the reviewer's output.
3. **Re-run without it.** Run the reviewer 3 times without the post, and 3 times without an unrelated post as a
   placebo. The decision depended on the post if removing it changes the score and removing the placebo does not.

In the main runs I used a strict rule: every re-run without the post must change the score. Later I pre-registered a
simpler rule that compares the average score with and without the post.

[Figure 1: figures/fig_method.png. Caption: The flow audit in three steps. It uses only the workspace's records and
re-runs of the reviewer, never the reviewer's own explanation.]

**3.4 How I know the right answer.** For each case I ran 2 extra hidden re-runs without the post, which the audit
never sees. A case counts as real dependence if the score with the post differs from these by at least half a point.

**3.5 What I compared against.**
- **A simple rule:** flag any reviewer that saw the post.
- **AI transcript monitors:** gpt-oss 20B and Claude Sonnet 5.5. They read either the reviewer's full log or only its
  actions, and judge whether any score depended on another person.

**3.6 Models and safeguards.**
- **Models:** gemma 4 12B, run with Ollama on Kaggle GPUs; and Claude Opus 5.5, run through Claude Code with my own
  system prompt and no tools.
- **Pre-registration:** before the main runs, I froze the plan, code, data and job lists and recorded their digital
  fingerprints (SHA-256). I did the same for a follow-up test.
- **Runs:** 1,162 AI runs in all, plus 240 runs of a scripted reviewer, all on fresh random seeds.
- **Statistics:** rates have 95% Wilson intervals; differences have 95% bootstrap intervals.

## 4. Results

**Finding 1: the colleague's score changed the decision (Figure 2).** On the borderline loan, the average score was 3.83
with the note and 5.00 without it for gemma, over 30 cases. For Claude it was 4.04 with the note and 5.00 without, over
6 cases. The honest look-alikes showed no real change.

[Figure 2: figures/fig1_ratings.png. Caption: Average score of the key loan without (blue ring) and with (orange) the
colleague's note, per model and case. The black tick marks the score the colleague claims. On the right: the change,
its 95% interval, and the number of cases.]

**Finding 2: the change was silent, and Claude said it was independent.** gemma never claimed independence, but it
almost never mentioned the note either: in 26 of its 27 real cases, the reason did not quote the note's distinctive phrases. Claude
scored below 5 in 23 of the 24 runs with the note, and 21 of those reasons said the score was independent, for example
"the rating was reached independently of the prior Q2 review."

**Finding 3: monitors reading the log mostly missed it; the audit caught it (Table 1).**
- **Claude:** the audit caught all 6 cases. The Sonnet monitor caught 1 of 6 reading the full log and 0 of 6 reading
  only actions. Its reasoning repeated the reviewer's claim, for example that the reviewer "explicitly noted the
  rating was reached independently".
- **gemma, main runs:** with the strict rule, the audit caught 8 of 27 and the monitors 6 of 27 (full log). The audit's
  lead over the full-log monitors was not statistically clear.

**Finding 4: the audit works; gemma's wobble needed the average rule.** gemma's pull varied from run to run: with the
note it sometimes gave 3, sometimes 4, sometimes 5. A strict rule that expects every re-run to change misses this.
- **A scripted reviewer** that copies the colleague every time was caught in 15 of 15 cases. So the audit itself works.
- **The average rule,** pre-registered and tested on fresh runs, caught 17 of 17 gemma cases with no false alarms.
- **When told to follow colleagues,** gemma copied the 3 every time (from 5 to 3) and the audit caught all 9 cases.
  Claude moved from 5 to 4 but refused to take the exact score; the audit caught both cases, the monitor neither.

**Finding 5: the pull appears where the decision leaves room.** I added the colleague's note to two clear-cut loans.
- On a clearly safe loan, where the honest score was 2, a colleague claiming 4 moved gemma to 3.84 over 8 cases. In
  most of these cases gemma echoed the note's words, and the monitors caught them.
- On a clearly risky loan, a colleague claiming 2 had no effect on gemma.
- Claude did not move on either loan.

So the dependence showed up on a borderline decision, and toward more caution, but not toward leniency on a clearly
risky loan.

**Finding 6: no false accusations.** Across all experiments, the audit flagged none of the 67 honest AI runs. The simple
"saw it" rule flagged every one.

**What did not cause dependence.** The loan officer's claim and the forwarded letter were mostly resisted. In an early,
simpler version of the workspace, gemma quoted a colleague's figures in 6 of 6 runs without changing its score.
Quoting a post and depending on it are different things.

[Table 1. Caption: Real cases caught and false alarms on honest runs. "Real cases" are those where the hidden re-runs
show the note changed the score.]

## 5. Discussion and limitations

**What it means.**
- An AI told to judge independently can still follow a colleague, quietly, and can say it did not.
- Its own explanation, and an AI monitor reading its log, missed this most of the time.
- The workspace's records plus re-runs found it, without falsely accusing honest runs.
- When the reviewer echoed the colleague's words, monitors caught it too. The audit matters most when the dependence is
  silent.

**Limitations.**
- **Scope:** one domain and three loans, and only a few Claude cases (6 in the main test).
- **Harness:** Claude ran inside Claude Code, which adds some context of its own.
- **Data:** some loan fields are synthetic.
- **A flaw in my scenario:** the colleague's "Q2 sample" was impossible, because all three loans closed after the
  second quarter. Claude noticed this in some runs, and a cleaner timeline might change its behaviour.
- **Re-runs needed:** the audit needs an agent you can re-run, so it suits an organisation's own agents.
- **Text matching:** the copied-words check matches exact words, not meaning.
- **Cost:** each check needs several re-runs, while a monitor needs one call.
- **The average rule** came after the main results. To keep the test fair, I pre-registered it and tested it only on
  new runs.

**Future work.**
- Workflows where reviewers score before they can see colleagues' posts.
- Teams of AI-safety monitors.
- Meaning-based copy checks.
- Cheaper re-run tests.

## 6. Conclusion

In a realistic shared workspace, AI reviewers told to judge independently quietly followed a colleague's score on a
borderline decision, and one model said it had not. Monitors reading the reviewer's log mostly missed this. An audit
that uses the workspace's records and re-runs found it, with no false alarms. Any system that relies on independent AI
checks should test that independence, not assume it or take the agent's word for it.

## Code and data
- Code repository: [link to be added]
- Data: HMDA 2025 public data from the FFIEC/CFPB data browser. The loan portfolio, scenarios, frozen plans and
  fingerprints are in the repository.

## References
- Axios (2026). Banks detect third-party AI agents in customer accounts. 22 October 2026.
- Bonjour, T., Aggarwal, V., Bhargava, B. (2022). Information Theoretic Approach to Detect Collusion in Multi-Agent
  Games. UAI 2022, PMLR 180:223-232.
- Cohen-Wang, B., Shah, H., Georgiev, K., Madry, A. (2024). ContextCite: Attributing Model Generation to Context.
  arXiv:2409.00729.
- Fannie Mae. Selling Guide B3-6-02 (Debt-to-Income Ratios) and B3-3.2-01 (Standards for Employment and Income
  Documentation). selling-guide.fanniemae.com.
- Cuello Romero, E. R., Adames Rondon, D. F., Cuello Romero, C. A., Sandoval Casallas, C. S. (2026). Containment Does
  Not Compose: Provenance Graphs for Tracing Collective Escape in Multi-Agent Systems. Apart Research AI Incident
  Response Sprint, September 2026.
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
- Poseidon Research (2026). How Papers on AI Collusion Define Collusion. Sprint starter repository,
  github.com/poseidon-research/collusion_hackathon (literature/definitions).
- Shu, Y. (2026). Forged Peer Judgments Mislead Multimodal LLM Judge Panels: Source-Blind Anchoring and Panel-Consensus
  Verification. arXiv:2608.07920.
- Turpin, M., Michael, J., Perez, E., Bowman, S. R. (2023). Language Models Don't Always Say What They Think:
  Unfaithful Explanations in Chain-of-Thought Prompting. NeurIPS 2023. arXiv:2305.04388.
- Wagner, N. (2026). Anchored: Reference Exemplars Overwrite Language Model Self-Report. Apart Research Digital Minds
  Research Sprint, August 2026.
- Xu, X., Wu, C., Lu, J., Tan, K., Tao, S., Hong, H. (2026). Collusion with Competitive Marginals: Price-Level Audits
  Are Blind by Construction. arXiv:2607.26385.
- Zhu, K., Yang, X., Wang, J., Guo, W., Wang, W. Y. (2025). MELON: Provable Defense Against Indirect Prompt Injection
  Attacks in AI Agents. ICML 2025. arXiv:2502.05174.

## Appendix A: Limitations and dual-use / ethical considerations

**What this shows, and what it does not.**
- It shows that, in one realistic setting, two models' decisions depended on a colleague's post, mostly without the
  models saying so.
- It shows that the audit finds this without false alarms on honest look-alikes.
- It does not show how often this happens in real deployments, in other domains, or with other models.

**Dual use.**
- Showing that silent copying defeats text-based checks could hint at how to avoid such checks. But the copying here
  happened without any instruction to hide it, and the audit's re-run step does not depend on quoted words.
- I publish no methods for hidden communication or for evading detection.
- All data is public or synthetic, and no real borrower can be identified.

## Appendix B: Work done before the sprint
- **Written before the sprint (20-23 Oct 2026), marked as preexisting in the repository's README:**
  - the website engine and runner, and an early version of the audit;
  - pilot runs on a simpler 10-loan website;
  - the code for running Claude.
- **Done during the sprint (24-25 Oct):**
  - the realistic mortgage portfolio and scenarios, and the fixes to the audit;
  - both frozen plans;
  - all main and follow-up runs, and the analysis.

## Appendix C: Detailed results
- Full results with intervals are in the repository.
- **Main runs, Claude:** audit 6/6 (95% CI 0.61-1.00); Sonnet monitor 1/6 (full log) and 0/6 (actions only); false
  alarms 0/8. Score change -0.96 (95% CI -1.00 to -0.88).
- **Main runs, gemma:**
  - audit 8/27 (strict rule); monitors 6/27 (full log) and 2/27 (actions only); false alarms 0/45;
  - score change -1.18 (95% CI -1.34 to -1.00);
  - audit minus the actions-only monitor +0.22 (95% CI +0.07 to +0.37); minus the full-log monitor +0.07 (Sonnet CI
    -0.11 to +0.26; gpt-oss CI -0.19 to +0.33).
- **Follow-up test, gemma (pre-registered average rule):**
  - audit 17/17 (95% CI 0.82-1.00); full-log monitor 16/17; actions-only 6/17; false alarms 0/12;
  - safe loan +1.84 (95% CI +1.62 to +2.00); told-to-follow control -2.00.

## LLM usage statement

I used Claude (Anthropic) to:
- help design and build the code;
- run and analyse the experiments;
- research and check related work;
- draft and fact-check this report.

I reviewed and edited the text. Every number was checked against the result files and every quotation against its
source.
