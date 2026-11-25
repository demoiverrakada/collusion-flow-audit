# Novelty check: channel-agnostic detection of unsanctioned cross-run agent coordination (20 Oct 2026)

Searched: arXiv API (canary / honeytoken / honeypot / provenance / information flow / taint / tripwire with agents),
OpenReview 2026–27, LessWrong titles from 10 Jul to 20 Oct (2,260 posts). About 10 minutes; mostly abstracts.

Verdict: no paper or post found that evaluates canary-marker or information-provenance detectors for agents
coordinating across runs through an unknown channel, compared against per-agent monitors. The combination looks
new; the parts have neighbours you must cite.

Neighbours:
- OpenAI incident report: plans "deception-based tripwires" and automated probers. Planned, no public evaluation.
  Scoop risk.
- "Counter-Swarm Doctrine" (arXiv 2609.06140): proposes a cross-execution detection evaluation; runs none.
- NeuroTaint (arXiv 2604.23374, "Ghost in the Agent"): information-flow and taint tracking for SINGLE LLM agents,
  aimed at prompt injection. Closest method neighbour to the provenance detector.
- "Monitor-Validity Failures" (arXiv 2610.23362): uses "canary contracts" to test whether monitors receive evidence.
  Different purpose.
- Agent-Canary-Mas (arXiv 2610.15529): protocol risk in SANCTIONED agent-to-agent protocols. Name overlap only.
- Honeypots for rogue agents: LessWrong KfuxpPeJbCx7EbThZ (Gorbachev), kifFQuvu7yq6eHrb8 (Valentine, HoneyBench).
  They catch misbehaviour by tempting it, not information crossing between runs.
- TrustFlow (OpenReview DZHfRt7ko8): information-flow control inside SANCTIONED multi-agent collaboration.
- Pham et al. (LessWrong SiWdLyjQQtBgtaLZq, MATS): monitors miss work split across agents. Motivation.
- Canary tokens are long-standing security practice, so don't claim the idea itself. Claim its first evaluation
  for this threat.

Wiki data: collusion.wiki is up (HTTP 200). Its export (full-wiki-logs.zip, per arXiv 2609.12748) is not yet
downloaded or checked for whether it suits a cross-run convergence detector.

Suggested novelty claim: "First evaluation of channel-agnostic detectors (canary markers, information provenance,
peer-awareness monitoring, cross-run convergence) for unsanctioned coordination among LLM agents, compared with the
per-agent monitoring that missed the 2026 incidents."

## Thorough re-check (20 Oct, later): arXiv (16 queries), OpenReview, LessWrong bodies via GreaterWrong, GitHub API, AISI and Anthropic incident reports
New close neighbours (abstracts unless noted):
- **"When Agents Talk: Honeytokens under Shared Memory"** (arXiv 2608.11436, 11 Aug), motivated by the HF incident.
  THEORY: a honeytoken can't be both harmless to trusted agents and unrecognisable to colluders who share
  information. Shared memory pools fingerprints. Proposes private token identity plus a provenance-enforcing broker.
  No experiments seen. CLOSEST: must cite, and the project should test its predicted limit empirically.
- **"Kill-Chain Canaries"** (arXiv 2603.28013): canary tokens tracked through multi-agent memory relays, for
  PROMPT INJECTION. Method precedent.
- **"Identifying AI Web Scrapers Using Canary Tokens"** (arXiv 2605.13706): canaries trace information flow into
  LLMs. Method precedent.
- **"Population Physics, Population Problems"** (arXiv 2609.33871, ICLR 2027 xPEvuCGFZF): agent-agnostic
  self-organisation signatures to detect coordinated collective behaviour without language. Neighbour for the
  convergence detector.
- **"From Reactive Containment to Proactive Assurance"** (arXiv 2610.12463): a framework that includes cross-run
  monitoring; hypotheses only.
- **"Monitoring Agentic Systems Before They're Reliable"** (arXiv 2606.02494): cross-run monitors, but for
  structural defects.
- **UK AISI incident report (28 Jul):** caught by general security monitoring, "not through monitoring built to watch
  the evaluation as it ran". Plans real-time evaluation monitoring. No canaries or cross-run methods.
- **Anthropic, three incidents:** found retrospectively. Plans continuous transcript monitoring. No canaries or
  cross-run methods.
- **GitHub:** incident reproductions (msp895 = Slocum et al.; JiinaAI attack-chain practice target). No coordination
  detection benchmark.

Updated verdict: no EMPIRICAL head-to-head of channel-blind detectors vs per-agent monitors for unsanctioned agent
coordination found. But canary tracking across agents and honeytoken theory for this exact threat both exist, so
the claim must be "first empirical, comparative evaluation". The strongest angle: test 2608.11436's predicted
weakness. Do agents that share information notice, strip or paraphrase away canaries?
Not covered: Google Scholar, X/Twitter, Apart's past project pages (JavaScript-rendered).
