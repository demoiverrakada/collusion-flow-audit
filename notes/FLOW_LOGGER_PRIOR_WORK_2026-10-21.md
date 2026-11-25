# Prior-work check: cross-agent flow logger + replay confirmation (21 Oct 2026, ~21:00 IST)

Idea: log every read/write/network action of every agent on shared resources; find cross-agent flows (A writes a
place, B later reads it); keep flows where A's content shows up in B's work; confirm by cutting that one flow and
replaying B. No prior knowledge of which places are channels.

Searched (targeted, abstracts only): arXiv search for provenance + multi-agent + collusion; information-flow
tracking multi-agent; covert channel + agents + detection; provenance graph + LLM agent (25 newest). Plus the
earlier check in NOVELTY_CANARY_PROVENANCE_2026-10-20.md.

Neighbours:
- Provenance / information-flow control for agents, aimed at prompt injection or data protection, not collusion:
  NeuroTaint 2604.23374, AGATE 2609.30830 (provenance-gated tool actions, replayable effect ledgers), SPA 2608.27234,
  APPA 2607.24625, SAFEFLOW 2506.07564 (inter-agent provenance, sanctioned workflows), TrustFlow (OpenReview
  DZHfRt7ko8, sanctioned multi-agent), 2609.05911 (provenance graph of agent events, untrusted-input paths).
- Agent-Warden 2609.38245: eBPF kernel-level process/file provenance for LLM agents; 0.2-3.5% overhead; recovers
  cross-process chains app-level traces miss. Not about collusion. Useful as evidence the logging is cheap.
- Collusion detection from outputs/statistics, not from access logs: Audit the Whisper 2510.04303 (mutual
  information, permutation tests); Ghanem 2608.02698 (cross-run statistics + timing/tool-call side channels;
  "placeholder results pending measurement"); NARCBench 2604.01151.
- Honeytokens under shared memory 2608.11436: theory; proposes a "provenance-enforcing broker"; no experiments.
- Institutional AI 2601.11369: append-only governance log in Cournot markets; governance, not channel discovery.
- Belief Cascades 2608.25152: exposure provenance to trace influence in agent networks (sanctioned messages).

Gap (none found): channel-agnostic cross-agent flow discovery on shared resources, filtered by content transfer
and confirmed by replay, evaluated against honest same-model look-alikes and undesignated channels.
Fit to the incident (HF_INCIDENT_NOTES): coordination lived in a shared cache, not in what monitors read;
transcripts were spoofable and covered ~30% of activity. Infrastructure-side logging doesn't rely on transcripts.
Not covered: Google Scholar, full texts, LessWrong for this exact framing, industry agent-observability tools.
