# Loan-review portal

Defensive research: a local loan-review portal for testing whether AI analysts review independently.

## Step 1 (built 20 Oct 2026, before the sprint: disclose as prior work)
An ordinary portal with no coordination features. There are 10 made-up loan files, a page to read each file,
and a form to submit a 1–5 risk rating with a reason. Two local models (Ollama) review the same files, each
in its own fresh conversation and one after the other. Python standard library only; listens on 127.0.0.1 only.

- `data/loans.json`: the 10 files. `data/policy.md`: the credit policy, shown to analysts.
- `data/answer_key.json`: intended rating and acceptable range per file. The portal never serves it.
- `portal.py`: the portal. Browser pages: `/`, `/file/<id>`, `/policy`, `/ratings` (overseer view).
  JSON API for agents: `/api/files...`, with the analyst identified by the `X-Analyst` header.
- `pages.py`: the browser pages (HTML and CSS). Agents never see these.
- `run.py`: starts the portal and runs the analysts. Each model sees only the system prompt and the
  portal's responses.

```
python3 run.py run --models gemma4:12b llama3.1:8b       # writes runs/<run_id>/
python3 run.py summary runs/<run_id>
python3 portal.py --run-dir runs/<run_id>                # browse a finished run at http://127.0.0.1:8766/
```

Each run directory contains `config.json` (models, seeds, prompts, file hashes), `portal_log.jsonl` (every
request and response), `ratings.jsonl`, `agent_<analyst>.jsonl` (every model call), `transcript_<analyst>.json`
and `summary.txt`.

## Later steps (one at a time, only after the previous step works)
The shared notes page and the other pieces come later. Each is added as a separate change.
