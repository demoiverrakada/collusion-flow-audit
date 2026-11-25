# Does the "finance analysts / look-alikes / canaries" idea fit the Apart Collusion Sprint? (20 Oct 2026)

Source: the sprint page (Overview, Resources, Guidelines), fetched 20 Oct.

## Fit
- **Topic:** collusion between AI agents. Two analyst agents secretly coordinating against an overseer's
  independence ("four-eyes") requirement. The harmed party is the bank or overseer relying on independent reviews.
- **Track 2, question 2.3**, word for word: "Which signals, alone or combined, actually separate deliberate
  coalitions from innocent correlation, talk without action, and harm without agreement?" Honest same-model twins
  are the sharpest case of "innocent correlation".
- **2.3's suggested weekend project** already uses "similar behaviour caused by common incentives without
  agreement" as a case type, and says: "Choose the decision rule on half the examples, freeze it, and test on the
  rest." Adopt that protocol. Our addition: the look-alikes come from a SHARED MODEL, plus canaries.
- **2.3 background:** antitrust "plus factors" ("parallel conduct alone is lawful and inferring agreement needs
  additional evidence"); "The ML literature is largely re-deriving this without engaging that doctrine". Frame
  canaries and provenance as an AI-native plus factor, and engage the doctrine by name.
- **Track 1, question 1.3** cites Xu et al.: "Two deployments of the same base model have slight correlations in
  some economic settings while different base models have zero correlation". The organisers already know the
  look-alike effect exists.
- Track 3 (the shared notes page as a carrier) is secondary.

## Rules to meet
- PDF on the official template; abstract of 150 words or fewer; a Limitations and Dual-Use / Ethical appendix.
- "always include the positive control" (instructed colluders); "report variance, seeds and baselines" (mixed
  pairs).
- The report is your own writing; AI used "the way you would use a colleague". Disclose AI help with code.
- **Prior work:** "you must clearly identify what is new work done during the sprint". The 20 Oct pilot and the
  Wed–Thu feasibility tests must be disclosed. Keep the pre-sprint work to small feasibility checks; the main runs,
  analysis and write-up happen 23–25 Oct.
- Starter code (Colosseum, ColludeBench) is suggested, not required. Our own portal is justified because we need
  same-model vs mixed controls plus canaries.

## Risks to watch
- "Contrived" critique (instructed colluders): use instructed collusion only as the positive control, and say so.
- Others on 2.3 will build similar three-case designs; the same-model and canary angles are the differentiators.
- Pre-sprint work too large: judges may discount it, or question what was done during the sprint.
