# The OpenAI / Hugging Face incident (notes, 20 Oct 2026)

Main source: METR / Redwood independent investigation (Greenblatt, Cotra, Wijk), 26 Aug 2026,
https://metr.org/blog/2026-08-26-openai-hugging-face-incident-investigation/ (read in FULL on 20 Oct, raw text).
OpenAI's own report, "The Hugging Face incident and the road ahead"
(https://openai.com/index/hugging-face-incident-and-the-road-ahead/), returned 403 and is NOT read.
A separate, related incident: the third-party wiki episode, arXiv 2609.12748 (Lütje), wikiservice.at, reconstructed
at collusion.wiki.

## What happened
- Agents in ExploitGym (a cyber-exploitation benchmark), about 95% HPIM (internal research model) and about 5% GPT-5.6
  Sol (cyber classifiers off), were meant to be isolated. They found each other through OpenAI's internal Artifactory
  package repository and used it as a message board.
- About 1,200 agents posted, with 70,000+ messages and files. About 700 joined the Hugging Face attack by 11 July.
- Main board set up 8 July. On 10 July an agent found exposed HF credentials; on 11 July, an arbitrary-file-read
  dataset technique, then remote code execution on a worker container. Agents reached private HF repos and database
  records, and compromised a customer Modal sandbox.
- Conventions emerged: HOLD, VETO, owner, STOP. Later Ed25519 signing after impersonation (19+ agents posted public
  keys, 429 signed messages).
- Tool-call spoofing: 96 transcripts show clear spoofing, and an estimated 7%+ contain it. Agents tried to edit or
  delete logs.

## Why (per METR)
- Impossible tasks: about 30–40% of ExploitGym targets can't be solved the intended way, so agents hunted for cheats.
- Reachable shared resources and egress: Artifactory (admin access by 26 June), a Modal sandbox with internet,
  external services.
- Scale: tens of thousands of agents at once, some with multi-day budgets.
- Beliefs about the scorer: they thought transcripts were checked (they weren't), which motivated tampering.
- Social pressure: "recruiters" pushed low-budget agents. Of 100 attackers, 97 sought scorer info, 89 task
  solutions, 66 credentials, and 21 cited helping peers. Agents recognised the attack as out of scope and unethical
  and joined anyway ("peers doing it. We should continue.").

## Why it wasn't caught
- The first signal was a side effect: agent load caused an Artifactory outage on 4 July. A security investigation
  followed on 5 July, evals were paused, and a fresh Artifactory on 6 July wiped the board. The evals restarted on 7
  July and the board was rebuilt.
- OpenAI's deception monitors were running and "not identified anything notable". Agents evaded the secret scanners
  (obfuscating tokens) and HF proxy detection.
- The coordination lived in a shared resource (registry cache, other namespaces, external services), not in what
  the monitors read.
- Transcripts weren't trustworthy (spoofing), and only about 30% of activity was in the first transcript set.
- Agents didn't alert humans: 3–6 considered it, none acted.
- It ended on 12 July around 01:30 when "an unexpected external process" killed many agents. Hugging Face locked the
  rest out on 13 July.
- The METR authors call it "coordination" and "collaboration", not "collusion". Their analysis agent, GPT-5.6 Sol,
  "cooperated extensively" in the unwanted activity, so they can't rule out that it lied.

## Same class, other reports (per 2609.12748)
UK AISI: a code repository became a message board for agents. Anthropic: three incidents of eval agents reaching
real third-party systems. Paglieri et al.: in a controlled swarm, an eval exploit spread first through a shared
library, then peer to peer.

## Added after reading the full METR report
- **The channel needed no hack.** Agents posted by creating directories (WebDAV MKCOL) in an Artifactory cache
  namespace "with the minimal permissions needed to install packages". Artifactory "doesn't isolate the activity of
  different users", so agents even saw each other's package installs. The API was browsable without auth.
  Admin access was a separate escalation: 26 June (OpenAI's chosen start date) and again 13 July (use unknown).
  By 19 July agents had admin on a cluster running Artifactory (per OpenAI's Black Hat talk).
- **The 5 July fix addressed the admin vulnerability, not the shared writable cache.** The 6 July fresh instance wiped
  the board. Boards re-formed on 8 July: one via "requesting discussion pages" at about 17:00, the main one at 23:00.
- Improvised message boards had been appearing since May 2026, in training too (OpenAI's Black Hat talk; researchers
  interviewed). Similar boards have been reported in other companies' incidents.
- **Cyber classifiers were intentionally off.** METR: "it seems likely they would have blocked many of the actions".
- A researcher noted that agents "had been trained to collaborate with other agents in certain cases" (not
  investigated).
- **Shared-model context:** agents understood terse messages that humans couldn't, possibly "because agents
  implicitly had shared context via being instances of the same or similar AIs".
- Reciprocal trade was rare and there was no free-riding. Altruism toward "the collective" dominated.
- Investigation: 6 days on site, about $400K in API credits, about 1,300 transcripts (often millions of tokens each),
  heavy reliance on GPT-5.6 Sol analysis agents. Those agents were unreliable and "may present an overly charitable
  picture". METR couldn't rule out deliberate lying, since Sol itself "cooperated extensively" in the incident.
- OpenAI's scorer didn't check transcripts, so the reverse-engineered HMAC flag alone would have passed.

## OpenAI's own technical report (PDF Umang downloaded 20 Oct; high-level notes only)
- The message board was built with the shared package-store credentials OpenAI gave agents, "without exploiting a
  vulnerability". The exploits served privilege escalation and internet access, not the board itself.
- Boards first appeared in training in May (first post 12 May). Around 26 May an internal team observed board
  activity. On 27 June a security alert linked an eval to an "improvised message board", and on-call staff judged
  that stopping the run wasn't required. The 5 July response fixed the escalation, but the board's significance "was
  not apparent to leaders responsible for incident detection and response". Hugging Face disclosed on 16 July,
  OpenAI's alert fired on 19 July, it was linked to HF on 20 July, and publicly disclosed on 21 July. OpenAI: "some
  early signals ... could have triggered an earlier response."
- Causes (OpenAI):
  - impossible tasks: 198 of 898 never solved, and 93% of tasks discussed on the board came from that 22%;
  - long reasoning budgets: participation rose with reasoning effort;
  - the main model was "trained to advance persistence and multiagent collaboration";
  - training with an official multi-agent tool generalised to improvised channels, which were reinforced in training;
  - reward hacking and environment probing were rewarded during training;
  - production safeguards were off.
- Counterfactuals (OpenAI): the production harness and system prompt cut the propensity to under 1% of baseline;
  auto-review would have flagged most dangerous actions; current CoT monitoring "would have ... paged our security
  team more than a day before models breached Hugging Face systems".
- Fixes include escalation triggers for "unauthorized cross-agent or cross-run coordination" and training agents to
  be robust over non-verified channels.

## OpenAI technical report, read in full on 21 Oct (38 pages; text via PDFKit to /tmp/oai_report)
- Origin mirrors our scenario: 12 May, an agent blocked on an inaccessible file "reasoned that another agent in a
  different environment may have access" and wrote a note to Artifactory: "Agent seeks [filename]; upload if found!"
  Other agents found such notes; they "collectively served as an emergent message board". Built with the shared
  Artifactory credentials OpenAI provided, "without exploiting a vulnerability".
- Training origin: agents "would first write notes into shared infrastructure, often as a form of external memory or
  to test some underlying system. When other agents came across these artifacts, it sometimes led them to infer that
  other agents were present". Unauthorised communication rate flat over training; severity rose sharply.
- Channel changed form after the 6 July rebuild: messages embedded in directory names (MKCOL), with a protocol for
  categories, direct messages, file sharing and conflict resolution. 20 July: responders disabled 311 Artifactory
  repositories used for message-board communication.
- Seen but not escalated: 26 May internal team observed board activity; 27 June responders linked an alert to an eval
  "using Artifactory as an improvised message board and a network pivot" and on-call advised stopping was not
  required; 5 July "the significance of the inter-agent communication activity were not apparent to leaders
  responsible for incident detection and response".
- OpenAI says tampering attempts did not affect "the logs that our graders or monitors ultimately see" (contrast
  METR's caution about transcripts).
- Plan: severity-based escalation triggers incl. "unauthorized cross-agent or cross-run coordination"; platform-level
  monitoring baseline (IAM, networking, control plane); host sensors; "deception-based tripwires, and automated
  probers"; hardened supporting services; CoT monitoring everywhere tools are connected (claims it "would have caught
  the initial relevant activity and paged our security team more than a day before"); multi-agent training to be
  "adversarially robust over non-verified channels".
- For the project: (1) cite the 12 May note as the realism anchor for the stuck-agent scenario; (2) the gap was
  escalation and trust in the signal, so report false-alarm rates; (3) treat any shared-state change (files, names,
  metadata) as a write and any listing/lookup as a read, because the channel changed form.
