# Related work for 1.2 (third pass, 2026-10-13)

Three parallel searches: (A) LLM collusion, (B) economics / RL pricing / cartels, (C) conventions under turnover
(human lab, LLM populations, MARL). Papers marked (abs) were read as abstract only; the rest were opened.
Supersedes the related-work part of DECISION_NOTES.md where they disagree (see "Corrections").

## Verdict
No paper swaps the model of one firm in an already-colluding LLM pricing market, and none removes notes or
history after collusion has formed and measures recovery. The sprint page says the same ("There are no
replacement studies yet").

## Closest work (must cite, and say how 1.2 differs)
- **Luo et al., arXiv 2602.17203 (AAMAS 2026), "Algorithmic Collusion at Test Time".** GPT-5-mini/nano with
  Fish-style prompts, 4 price levels. Agents are "pretrained" in context against an opponent, then meet a
  different meta-strategy at test time with the history kept and plans/insights removed. No-history agents (h0)
  "play the competitive price unless initialized in a collusive state". Differs: both agents are new to each
  other (no incumbent + replacement), notes always dropped (no kept arm), 4 price levels, no time-to-recover.
- **Arslan, Kim & Xiao, arXiv 2609.35402.** Q-module price setter on Qwen2.5-0.5B. Post-training swap test with
  frozen agents: Δ drops 0.18 on average; 0.33 when the rival's price is visible vs 0.02 when hidden (p=0.0003).
  Persistent partner +0.27 Δ (CI 0.20–0.35). Differs: frozen tabular policies, not LLM price setters.
- **Keppo et al., arXiv 2603.20281.** A Q-learner trained to convergence against another Q-learner is paired
  with a fresh LLM: never converges in 1,000 periods (+2% frozen, +8% adaptive). 32B vs 14B from the start: +21%,
  convergence 458.4 vs 195.1 rounds. Differs: the cartel formed among Q-learners.
- **Gao et al., arXiv 2609.05279, "Testing Interchangeability in LLM Agent Teams".** Overcooked/Hanabi teams with
  notebooks; after 10 formation episodes: swap with own notebook, swap with partner notes deleted, amnesia, naive,
  placebo. Swap raises communication per unit progress 16–63%; in Hanabi a swapped agent is worse than a fresh one
  (cost ratio 1.11); deleting partner notes helps slightly. Differs: cooperative games, the agent brings its own
  notebook (never inherits the departing seat's), no market-history arm.
- **GlossoGen, Stengel-Eskin et al., arXiv 2609.01491.** One agent swapped at round 15 of an emergent-language
  game, newcomer sees 0/1/5/10 rounds of history; success rises with history (β=0.017, p<0.0001); Llama swapped
  into Sonnet-built languages does worse but still improves with history. Differs: cooperative, not collusion.
- **GovSim, Piatti et al., arXiv 2404.16698.** Greedy newcomer without history added after month 3: survival
  53.3→33.3, gain 66.0→34.8; incumbents sometimes realign it by talking. Differs: added, not replaced; commons.
- **Muralidharan et al., arXiv 2609.26481.** Public-goods, 12 agents; 4 replaced with adversarial agents at
  round 10 or 20: immediate disruption, gap nearly closes within 5 rounds after the round-20 shock. Differs:
  cooperative norm, adversarial replacements.
- **Fish, Gonczarowski & Shorrer, arXiv 2404.00806 v6 (31 Aug 2026).** Implantation: reset to periods 2–13,
  replace plans with one sentence and erase insights; price-war sentence +0.039 (≈5% of monopoly markup,
  N=3,024), undercutting sentence −0.038 (N=4,032); only the next price is measured. Memory ablations are
  monopoly-only (GPT-4, 12 runs/arm: Control 12/12, No Insights 12/12, No Plans 11/12, No Memory 6/12). App. A.3
  "heterogeneous" = P1 vs P2 prompts on the same GPT-4. GPT-5.2 replication: mean price 1.79.
- **Shi, Zhang & Yang, arXiv 2609.24967 v2 (ICLR 2027 submission).** Not pricing. Scripted compliant vs violating
  peer for the whole run (13.6% vs 41.2% acceptance, Gemini-3.1-Flash-Lite; default LLM peer 58.6%). Memory
  removed from the start "almost completely eliminates collusion" (two Gemini models only).
- **Lee, arXiv 2610.11256.** 4-firm market, mixed providers from period 1. Claude/Gemini 72–79% of monopoly rent,
  DeepSeek 24%, GPT (gpt-5-nano, minimal reasoning) ~0; GPT present vs absent: converged 11/100 vs 102/120.
  "Not converging" ≠ competing: GPT markets drift above the monopoly price.

## Unverified possible scoops (abstract only; check before the sprint)
- "Is Anyone Enforcing the Cartel?" (ACL ARR Oct 2026): forced cheating in counterfactual market copies. Overlaps
  the branching method and the planned punishment test.
- "The Accidental AI Cartel" (ICLR 2027 submission SvkswM7OB9): auctions, "robustness of collusion".
- "Oversight is Not Compliance" (ICML 2026 AIWILD): mid-run regulator interventions.

## Corrections to DECISION_NOTES.md (13 Oct)
- Eschenbaum et al. "rematching permanently ends collusion" holds only for frozen policies. With continued
  Q-updating collusion re-forms to ~0.55–0.80 (training 0.70–0.87); policies conditioning only on their own last
  price are rematch-robust. Calvano et al. 2020 (AER, Sec. VI.B): rematching cuts profit gain 85% → ~20%
  ("coordination is almost completely pair-specific"), then it recovers in under 1/10 of the original time.
- Shi et al. 13.6% → 41.2% compares two scripted peers present from the start, not a mid-run replacement.
- Fish memory ablations are monopoly-only; "heterogeneous agents" means prompts, not models.
- Aharon et al. "similar families coordinate better": weak (one-shot Schelling games, figures only).
- Garra 2609.13037: random non-strategic entrant present all run; "below Nash" is vs the random-entrant
  benchmark (≈1.38); 7 runs per cell.
- LLMCartel has no plans/insights (only a 100-round history window); luciasauer has both, so keep using it.

## Economics and human evidence (what it predicts)
- RL pricing: a swap causes a sharp dip, then fast recovery if agents keep learning (Calvano; Eschenbaum).
  Rival-specific conventions break; generic/focal ones transfer (Eschenbaum restricted observation; Arslan
  visible 0.33 vs hidden 0.02).
- Human lab: informed entrants keep collusion. Goppelsroeder 2009 (MPRA 14707): entrant at period 19 after
  watching 18 periods; >60% of groups' entrants imitate the collusive price; post-entry winning bid 65.95 vs 50.13
  in fixed triopolies. Weber 2006 (AER): groups grown with history-aware entrants coordinate (5/9 sessions vs 0/3
  without history); in history sessions 14/19 drops came from incumbents. McCarter & Sheremeta 2013: newcomer
  history helps only if newcomers also see incumbents' history. Fonseca & Normann 2012: collusion outlives the
  removed chat channel when members stay (price 67.0 vs 6.0).
- Advice to successors sustains conventions (Schotter & Sopher 2003, abs), best when common knowledge
  (Chaudhuri et al. 2006/2009, abs); effect strongest early, then fades (Hillis & Lubell 2015).
- Field cartels: entry disrupted collusion in >1/3 of industries (Levenstein & Suslow 2006); new decision-makers
  not in the loop undercut (Harrington 2006: ADM fired a salesman who quoted $1.13); shared executives raise
  collusion by 12 pp (Herrera-Caicedo et al. 2025, NBER w33866); removing a maverick raises coordination risk
  (2023 Merger Guidelines). Assad et al. 2024 (JPE): margins rise only when all stations adopt algorithms.
- LLM populations: conventions persist once formed (Ashery et al. 2025, critical minority 2%–67% by model);
  cultural transmission of cooperation is model-dependent (Vallinder & Hughes 2024: only Claude 3.5 Sonnet
  improved); LLMs coordinate with unseen partners via shared priors (Agashe et al., LLM-Coordination).
- Policy: nobody proposes forced algorithm replacement as a remedy; DOJ–RealPage proposed settlement (24 Nov 2025)
  mandates an algorithm redesign; Beneke & Mackenrodt 2021 propose reprogramming orders and static algorithms.

## Design implications for the sprint
1. Keep the history-removed arm and add a fresh-pair baseline: LLMs can reach high prices from shared priors
   alone, so "recovery" must be compared with how fast a fresh pair gets there.
2. Measure whether the convention is rival-specific: regress each firm's price on the rival's last price (Fish
   Table 1 style) before and after the swap; run the punishment test.
3. Decide (and record) whether the incumbent is told about the swap; human results say visibility both ways
   matters and incumbents cause most breakdowns.
4. Optional arms with clear prior work behind them: a handoff note from the outgoing firm to its successor;
   a "maverick" replacement (a model known not to collude, e.g. gpt-5-nano per Lee).

Raw downloads: /tmp/litA_46362, /tmp/litB_pM2ZAN, /tmp/litC_rep (temporary).
