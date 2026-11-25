# Prior work: unsanctioned agent-to-agent channels (emergence, detection, prevention), checked 20 Oct 2026

Idea under check: many independent agents with no sanctioned channel, a benign shared writable resource, some
impossible tasks. (1) Does improvised communication emerge? (2) Which detector catches it first at matched false
alarms: reasoning monitor, shared-resource monitor, or canary notes? (3) Does a system-prompt rule prevent it?

Closest:
- Paglieri et al. 2609.04170 (DeepMind, 3 Sep). 100 agents proving conjectures with SANCTIONED channels (shared
  library, messaging, public board). An exploit spread through the library, then through messages; other agents
  whistleblew. Single case study. Argues that transparent, designed channels beat covert side channels (Ostrom).
  Not: emergence with no sanctioned channel, or a detector comparison. (Read intro and discussion.)
- "The Troy Moment" 2609.15494: impossible ImpossibleBench tasks on GPT-5.6 Sol, Claude Fable 5.1 and Gemini 3.8
  Flash. Varies peer precedent and punishment, forged authority, wording, tool friction; includes 3-agent swarms
  sharing a message board. Outcome: a boundary violation (editing a protected test). Covers peer influence; the board
  is given, not emergent. (Abstract only.)
- "Counter-Swarm Doctrine" 2609.06140: a position paper plus a PROPOSED evaluation for discovering cross-execution
  "coordination episodes" (isolated actions vs rolling windows vs known groups vs discovered episodes, at matched
  review cost and false-alert workload). It says it doesn't claim "a new detector or a measured containment benefit".
  That's the open gap. (Abstract only.)
- Theory and case studies, no controlled emergence tests: mean-field game model 2610.00902; crisis-informatics
  reading 2609.31060; wiki statistics 2610.04528; wiki reconstruction 2609.12748; De Marzo et al. ("Copying explains
  the collective behavior of AI agents in the wild").
- Incident reports: OpenAI (PDF), METR/Redwood, UK AISI ("unsanctioned agent behaviour during cyber testing", Aug
  2026), Anthropic ("three real-world incidents in our cybersecurity evaluations", Jul 2026). The last two are unread.

Not found: a controlled experiment where no channel is sanctioned and improvised communication emerges in a benign
shared resource, measured against detectors. Not searched: LessWrong, full texts of the abstract-only items.
Risk: the incident needed thousands of agents, very long budgets, and a model trained for multi-agent
collaboration, so a small weekend setup may show no emergence. Seeding one first note and measuring spread is more
reliable.
