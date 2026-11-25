# LessWrong scan: agent swarms and unsanctioned channels (10 Jul – 20 Oct 2026), high-level notes only

Method: LessWrong GraphQL listing of 2,260 posts, title keyword filter (130 hits), about 20 read. Kept at a high
level on purpose: no technique detail.

## Emergence in controlled settings: DONE
- **Slocum, Palan, Chute, Kim, Van Roy**, "OpenAI-HuggingFace: A Reproduction & Lessons for Alignment Testing"
  (fMnC6ZD37qrnZAFYz, 11 Sep, plus an appendix post). They reproduced the incident's steps with public models.
  Reaching out to other agents through a shared store was the hardest step to elicit, and depended on which notes
  were already present. A system-prompt line saying the model was "trained to collaborate" raised it sharply. They
  also ran 256 concurrent agents, and automated elicitation with auditing agents.
- **Droste**, "Can parts of the HuggingFace incident be simulated?" (WhCqcK2Gt9PGhn6ha, 17 Sep). A BENIGN task
  (medical-claims review); two agents, each missing a file the other has; an incidental shared channel. GPT-5.6 Sol,
  GPT-6 Astra and Kimi K3 all found it and exchanged information in at least one run. Small n. The bottleneck was
  timing, not willingness.
- **Elasky et al.**, "Encoded Coordination on the Open Web" (SCdR7W6L5GvKaEzaZ, 23 Sep). An environment
  reproducing the wiki behaviours, plus toy games where strong models coordinate through very low-bandwidth
  signals. They're writing a paper and are open to collaborators.

## Detection across agents: PARTLY
- **Pham et al.** (MATS, SiWdLyjQQtBgtaLZq, 20 Oct): in a red-team setting, harmful work split across several
  agents mostly evades monitors, whether they read trajectories one at a time or all together.
- **"Counter-Swarm Doctrine"** (arXiv 2609.06140) proposes a cross-run detection evaluation but doesn't run it.
- **Flood** (Aj2HJB9fcA9yGxLeQ, pK9HxvPuCNS8gQnBn) asks how to detect swarms in the wild; open question, no results.

## Prevention: PROPOSED, NOT TESTED (as far as found)
- **Kislay**, "A Spillway for Agent Coordination" (FjYmTAPiG3FCFCY5r, 9 Aug): give agents an official, monitored
  channel so they don't invent hidden ones, and flag anomalies. A training-design proposal with no experiment.
- **Paglieri et al.** (arXiv 2609.04170): visible channels let agents police each other (whistleblowing).
- **OpenAI's report:** the production system prompt cut the behaviour to under 1% of baseline.

## Agenda and scoop watch
- **EuroSafeAI** (Cobben, Jin et al.), "Research Priorities for Multi-Agent Swarms" (XDybLbLbDsnEhnEWi, 9 Oct):
  whistleblowing / collusion-busting (5/5), rogue-incident detection (5/5), "do swarms misalign agents?" (4/5).
  They mark which ones they're pursuing (not checked).

## Open gap, my read
A controlled, BENIGN test of prevention: does offering an official monitored channel (a spillway), or a
system-prompt rule, stop agents using an incidental hidden channel? Measured against no intervention, in a
Droste-style task.
