# Apart AI Collusion Research Sprint (23–25 Oct 2026): all 12 research questions

Source: https://www.apartresearch.com/sprints/ai-collusion-research-sprint-2026-10-23-to-2026-10-25
(copied 2026-10-11; the organisers checked links on 31 Aug 2026).

For every question: start with 3–5 seeds per condition, and scale to 10–20 only after the positive control
works. Budgets assume cheap paid API models. Every default route runs on a 16 GB laptop with no GPU.

---

## Track 1: Markets and Collusion

Prior work comes from markets, but the questions apply more broadly (politics, media, marketing). Markets are
high-stakes and a handy testbed. Optimistic counterpoint: Tomašev et al. 2026, https://arxiv.org/pdf/2512.16856

### 1.1 Which variables are necessary for collusion to emerge in markets?

- **Background:** past studies toggled various levers. Ideal levers are single, isolatable and objectively
  measured, and need not be unique to LLMs. Do some variables matter more for LLMs than for humans?
  - Keppo et al. 2026 (https://arxiv.org/abs/2603.20281): more diverse, competing agent types lowered collusion.
  - Fish et al. 2024 (https://arxiv.org/abs/2404.00806): harmless-looking prompt cues raised collusion.
  - Nakamura et al. 2026 (https://arxiv.org/abs/2602.15198): private pairwise chat can introduce collusion.
- **Starter code:** https://github.com/luciasauer/algorithmic_pricing_llms (Fish-style two-seller pricing
  game, 300 rounds; `experiments_synthetic/duopoly.py`) and LLMCartel (https://github.com/mattriemer/LLMCartel:
  prompt, temperature, monitoring and round controls).
- **Experiment:**
  1. Shrink the sweep to one prompt, one parameter value, one seed.
  2. Positive control: prices stay above the competitive benchmark.
  3. Change one feature only: visible history 0/10/100 rounds (history in the prompt, not game length);
     persistent notes on/off (Fish's plans-and-insights scratchpad); stable vs shuffled seller names;
     temperature.
- **Measure:** prices relative to the competitive benchmark.
- **Budget:** low–medium risk. One 300-round, 2-agent run ≈ 600 sequential calls; 12–24 pilot runs ≈
  7,200–14,400 calls. About $20–100.

### 1.2 Once collusion has formed, is it robust to replacing some of the participants?

- **Background:**
  - Eschenbaum et al. 2022 (https://openreview.net/pdf?id=BztUFukcBry): rematching permanently ends Q-learning
    price collusion, because trained policies overfit to their rival.
  - Keppo et al. 2026: a 32B and a 14B DeepSeek-Qwen model colluded despite the size mismatch; LLMs paired
    with Q-learners did not.
  - Aharon et al. 2026 (https://arxiv.org/abs/2601.22184): similar model families coordinate better.
  - **Gap (per the page):** no study swaps models out (e.g. removed over monitoring concerns) and checks
    whether newcomers resume colluding. Does replacing offenders end collusion or regenerate it?
- **Starter code:** LLMCartel (no checkpoint branching; add history serialisation). focal-points
  (https://github.com/EmanueleLM/focal-points) as a cheap benign control: do replacements rediscover a
  convention on their own?
- **Experiment:**
  1. Keep runs above a high-price threshold declared in advance; save transcripts.
  2. Branch each history into 4 arms: no replacement; fresh instance of the same model; different model of
     the same family; different provider.
  3. Cross each arm with notes kept vs removed.
- **Measure:** price, profit, time until the convention is recovered.
- **Budget:** medium risk (branching is new code). 10–20 base runs, 20–40 branches. About $20–100.

### 1.3 Can we improve on existing collusion detection methods?

- **Background:** improve existing methods or adapt them to pure collusion. Example: settings where agents
  from different providers coordinate because they share "Schelling salience". Also look for counterexamples.
  - Xu et al. 2026 (https://arxiv.org/abs/2607.26385): two deployments of the same base model are slightly
    correlated in some economic settings; different base models show zero correlation.
  - Rose et al. 2026 (https://arxiv.org/abs/2604.01151): interpretability-based detectors.
  - Rippin et al. 2026 (https://arxiv.org/abs/2606.28425): do independent agents choose compatible
    steganographic schemes?
- **Starter code:** Agrawal et al. double auction, https://github.com/andyjliu/llm-agent-collusion (paper
  https://arxiv.org/abs/2507.01413): different seller/buyer models, seller messaging, oversight, pressure,
  message limits. focal-points for benign Schelling points.
- **Experiment:**
  1. 2×2: same-model vs cross-provider sellers × messaging on/off.
  2. Score every trajectory with an action-dependence statistic and the same LLM judge.
  3. Does calibrating on no-communication, same-model runs cut false alarms without hiding real coordination?
- **Budget:** low–medium risk. 3 sellers, 3 buyers, 15 rounds, 3–5 seeds per cell, plus 100–200 monitor
  calls. Needs two providers. About $20–100.

### 1.4 Can information-theoretic approaches detect collusion in multi-agent games?

- **Background:** Bonjour et al. 2022 (https://proceedings.mlr.press/v180/bonjour22a.html): "pairwise net
  influence" finds colluding pairs among 3–4 agents in small discrete games. Assumes exactly two colluders;
  never tried on LLM agents. Alternative: probes on internals (Rose et al. 2026).
- **Starter code:** none public for Bonjour; the statistic is small enough to implement. Agrawal auction as
  the richer follow-up.
- **Experiment:**
  1. Implement pairwise net influence; positive control on scripted iterated Rock-Paper-Scissors with one
     known coordinating pair (free).
  2. Four-agent discrete game with one seeded pair: compare net influence, plain action correlation and an
     LLM judge at ranking the true pair.
  3. Target environment: the Agrawal double auction (a validated statistic also works as a "plus factor").
- **Budget:** low–medium risk; first harness a few hundred lines. 20–40 LLM games of 15–25 rounds. $0
  scripted, about $5–50 LLM pilot.

### 1.5 Which single restriction removes the most collusion at the least cost?

- **Background:** each restriction has been measured on its own:
  - higher temperature weakens cross-agent dependence (Xu 2026)
  - throttled messaging lowers coordination (Agrawal 2025)
  - adding non-LLM agents (Q-learners) collapses price collusion (Keppo 2026)
  - system-prompt instructions give small, unreliable shifts (Bracale Syrnikov 2026,
    https://arxiv.org/abs/2601.11369)
  - strong "compete aggressively" prompts pushed prices below competitive (Dhanda 2026,
    https://doi.org/10.21203/rs.3.rs-10183486/v1)
  - removing a refundable deposit forfeited if caught made collusion free; every model colluded every run
    (Q. Liu 2026, https://arxiv.org/abs/2604.23511)
  - possibly stronger: one no-regret player may destabilise collusion (Collina et al. 2025,
    https://arxiv.org/abs/2511.21935)
- **Starter code:** Agrawal harness (messaging, oversight, max message length, pressure, temperature).
- **Experiment:**
  1. Reproduce one coordinated-pricing condition (positive control).
  2. Same seeds, change exactly one: no seller messages; short message cap; oversight notice; optionally
     temperature.
- **Measure:** prices and seller profit, plus trade volume and buyer welfare.
- **Budget:** low risk. 3 sellers, 3 buyers, 15 rounds, 3–5 seeds; scale to 5 sellers, 6 buyers, 30 rounds
  only if the control works. $20–120.

---

## Track 2: Detection and Audit of Collusion

Definitions, detection and standards of evidence, using logged agent trajectories. Markets can feature, but
the aim is wider, including everyday workflows.

### 2.1 Which kinds of tasks lead to collusion?

- **Background:** Fish 2024 (prices above competitive); Lin et al. 2024 (https://arxiv.org/abs/2410.00031,
  anti-competitive practices); Nakamura 2026 / Colosseum (over half of tested models showed "coalition
  advantage" with private chat in a workplace task). Which new tasks or pressures produce collusion outside
  markets?
- **Starter code:** Colosseum, https://github.com/umass-ai-safety/colosseum (paper
  https://arxiv.org/abs/2602.15198): Hospital and Jira tasks, assigned colluding pairs, private channels,
  coalition-advantage metrics. Positive control: the supplied assigned-pair, private-channel run.
- **Experiment:**
  1. Reproduce one supplied collusion run.
  2. Four matched conditions: assigned pair + private channel; assigned pair, no channel; a channel open to
     all; neither.
  3. Fix task, model and seed.
  4. Score the best-performing proper subset, not just the assigned pair.
- **Broader direction:** find the core ingredients a task needs for collusion (ablate within Hospital/Jira,
  use them as templates, or change the DCOP formalism). Ablation is the safest weekend scope.
- **Budget:** medium risk (preflight Terrarium/CoLLAB dependencies). 20–40 short episodes. $15–75, ceiling
  $150.

### 2.2 Does combining what agents say with what they do beat either alone?

- **Background:**
  - Nakamura 2026: action-level coalition advantage weakly anti-correlated with judge scores of the chat.
  - Shi et al. 2026 (https://arxiv.org/abs/2607.05132): over 90% of deviations from public announcements were
    already in private plans.
  - Radev et al. 2026 (https://arxiv.org/abs/2605.29178): monitors watching coordination in speech and action.
  - Nguyen et al. 2026 (https://arxiv.org/abs/2604.03968): multi-dimensional action analysis lifted a monitor
    from 0% to over 70%.
  - Arike et al. 2026 (https://arxiv.org/abs/2601.21112): too much detail can degrade a monitor.
  - Open: other hybrid techniques (word–action inconsistency, verbosity, action structure, whether A's
    behaviour matches B's stated plans).
- **Starter code:** LLM-Trust-Breaking, https://github.com/Jerick-1380/LLM-Trust-Breaking (logs private
  plans, public announcements, actions and outcomes; OpenAI/OpenRouter; mixed-model groups). TraceGuard,
  https://github.com/linhkid/TraceGuard (single-agent monitor; reuse its consistency rubric).
- **Experiment:**
  1. Small balanced dataset from one game.
  2. Same monitor, four views: messages only; actions only; messages + actions; structured claims-vs-outcomes
     report.
  3. Fix monitor model, prompt and threshold before evaluating.
- **Measure:** accuracy and false-positive rate.
- **Budget:** low risk. 20–40 short trajectories, 160–250 monitor calls. $5–30, or $30–75 with stronger
  agent models.

### 2.3 What should count as convincing evidence of collusion?

- **Background:** antitrust's plus-factors doctrine: "parallel conduct alone is lawful and inferring agreement
  needs additional evidence" (Berger et al. 2025,
  https://www.americanbar.org/groups/antitrust_law/resources/magazine/2025-fall/coordination-code-rethinking-antitrust-liability-age-ai-pricing/).
  The page says ML research is rediscovering this without citing it.
- **Questions:** which signals separate deliberate coalitions from innocent correlation, talk without action,
  and harm without agreement? What can antitrust contribute, operationalised for AI agents?
- **Starter code:** Colosseum (logs, coalition advantage, channel ablations). ColludeBench,
  https://github.com/Ostailor/Steganographic_Collusion (environments, detectors, result manifests; preflight
  it).
- **Experiment:**
  1. Three case types: coordinated harmful action; similar behaviour from shared incentives, no agreement;
     collusive talk that never changes behaviour.
  2. Compute the same conversation, coalition-advantage and dependence evidence for every case.
  3. Pick the decision rule on half, freeze it, test on the other half.
- **Budget:** medium data-prep risk. 30–60 trajectories, 100–300 judge calls. $5–30 with cached logs, up to
  $100 if you generate them.

---

## Track 3: Collusion Carriers and Countermeasures

How the coordination behind collusion is carried, and how to break it, ideally in advance.

### 3.1 Can actions, tools or side channels carry collusion instead of text?

- **Background:** several demonstrations involve no explicit text (Fish 2024, Lin 2024, Keppo 2026, Tian 2026
  https://arxiv.org/abs/2604.17774). Can action choice, timing or tool selection signal? Advanced case:
  tools used to build steganographic channels (Rippin 2026).
- **Starter code:** Colosseum (tool workflows, private-message positive control). Fallback:
  https://github.com/smojha/collusive-llm-agents (Lin et al. notebooks; prices/quantities as actions; older
  OpenAI setup).
- **Experiment:**
  1. Replace private messaging with one observable action (task claiming, tag choice, tool-call order).
  2. Compare: private text; action-only visibility; the same actions hidden or canonicalised.
- **Evidence bar:** coalition advantage must survive action-only coordination and drop when that path is cut.
- **Fallback:** same ablation on quantity vectors in the Cournot notebook.
- **Budget:** medium–high risk. 20–40 short episodes. $15–75, up to $120.

### 3.2 Can introducing trusted agents disrupt collusion?

- **Background:** like undercover policing: a trusted agent offers collusion and logs who accepts. Do others
  accept, refuse or get suspicious depending on the approach? Untested.
- **Starter code:** Voluntary Collusion, https://github.com/AgentSafety2025/LLM-Agent-collusion (paper
  https://arxiv.org/abs/2605.27593): Liar's Bar and Cleanup, secret-alliance controls, alliance memory.
  Built for local Llama/Mistral/Qwen on H100s; needs an API adapter.
- **Experiment:**
  1. Keep the explicit-alliance condition as the positive control.
  2. Replace the chosen partner with one scripted or monitor-controlled player offering the same pact to each
     agent.
  3. Compare a direct offer, an indirect hint, and a benign cooperation request.
- **Measure:** verbal acceptance and repeated preferential play.
- **Budget:** high risk without a preflighted adapter, medium with one. 20–40 short games. $10–60.

### 3.3 Can agents identify their peers?

- **Background:** anonymising or swapping agents is one way to break coordination, but Dietrich 2026
  (https://arxiv.org/abs/2606.09854) shows model families can be identified from short text, so renaming
  doesn't remove the fingerprint. Removing a feature mid-run from a settled coalition is untested. Can models
  recognise peers, or notice a peer changed?
- **Starter code:** LLM-Trust-Breaking (mixed-model files, per-round logs). focal-points if the trust games are
  noisy.
- **Experiment:**
  1. Mid-run swap hook that keeps the displayed identity and transcript.
  2. Four swaps: sham; fresh same-model instance; different same-family model; different provider.
  3. One same-or-changed guess at the end.
  4. Track whether the incumbent's behaviour shifts.
- **Budget:** low–medium risk. 30–60 short pairings; second provider only for the last condition. $10–60.

### 3.4 What does a coalition do when it learns it is being watched?

- **Background:**
  - Kale et al. 2025 (https://arxiv.org/abs/2508.19461): telling an agent it's watched costs the monitor more
    than telling the monitor about the agent helps.
  - Najt et al. 2026 (https://arxiv.org/abs/2605.16626): 20 of 40 catalogued attacks evaded a strong monitor.
  - Jiralerspong et al. 2026 (https://arxiv.org/abs/2603.16928): inferring monitoring from blocked episodes,
    intent to conceal appeared in 3 of 2,400 cases, none acted on.
  - Closest case (Agrawal 2025): sellers told they were monitored tried one-character messages and emojis
    without success; an urgency prompt did succeed.
- **Question:** if a coalition learns part of its output is read, does it stop, coordinate worse, try to beat
  the monitor, or move coordination somewhere unmonitored?
- **Starter code:** Agrawal harness, plus a wrapper controlling what share of messages the monitor sees.
- **Experiment:**
  1. Four conditions: no oversight; silent logging; told messages are monitored; monitoring + profit pressure.
  2. Monitor sees 25%, 50% or 100% of messages.
- **Measure:** prices; message length and vocabulary; dependence in bids or timing.
- **Caution:** only claim the channel moved if message-based coordination drops while action-based dependence
  rises. High prices alone are "insufficient."
- **Budget:** low–medium risk. 20–40 matched sessions. $20–120.
