# How to work in this repository (for agents and people)

Read this file before you change anything here.

## What this repository is

A public showcase of Claude Code mods. Each numbered folder (`01-...` to `46-...`) is one demo: one mod that shows one thing a mod can do, with a terminal recording and a README. `docs/tested-behavior/` holds what we tested and found, with proof. `PLAN.md` is the feature inventory and status.

The API source of truth is the plugin-authoring skill that ships with Claude Code (`reference.md`, `examples/`) and its types file `claude-code.d.ts`. `docs/DOLLAR_REFERENCE.md` and `docs/ALL_INTERFACES.md` are generated from it (`tools/gen_reference.py`, `tools/extract_api.py`).

## A demo is done only when all of these exist

1. `NN-name/mod/` with `.claude-plugin/plugin.json`, `hooks/hooks.json` and the hooks module. `claude plugin validate NN-name/mod` passes.
2. `NN-name/script.json` (and `seed/` if the demo needs files). The steps a recorded session types and waits for.
3. `NN-name/recording.svg`, made by a real session: `python3 runner/record.py NN-name --model haiku`. One recording at a time (memory). Look at the result before you commit.
4. `NN-name/README.md` with these sections, in this order: `## What you will see`, `## What to look at`, `## Plain Claude Code vs with this mod`, `## Behind the scenes`, `## How it works`, `## Try it`, optional `## Limits` / `## Detection` / `## Defence`, `## Recorded on`, `## Interfaces used`. Copy the shape of an existing demo, for example `20-subagents/README.md`.
5. A row for the demo in the table of the root `README.md`, like the rows around it.
6. `python3 tools/check_demos.py` passes. Run it before every push. A demo with results but no recording or README is not done.

A test harness that cannot be recorded (for example a headless check of many settings) still needs a recording of the clearest single case and a README that says what the recording does not show and where the proof is.

## Tested results (RESULTS.md and docs/tested-behavior)

- A demo that measures something keeps `RESULTS.md` and a `run.sh` that reruns it. Each result has a verbatim proof line (a log line or a transcript quote), the model, the Claude Code version and the number of runs.
- Label every claim: **tested** (with its proof) or **documented only** (types file line, not run). Do not show a documented claim as tested.
- A "does not work" or "does not reach" result needs at least 3 runs before a page states it. A rerun once flipped such a result (environment variables and helpers, 46).
- Every result shows the exact code the mod executed, as a code block, with `file:line`. Tables show it too, in a code column. Saying where and how is not enough.
- `docs/tested-behavior/` pages use this layout: Question, What we expected, How we tested, What happened, Conclusion, Edge cases and surprises, How to rerun. Text plus at least one table or diagram. Update the folder's README index when you add a page.
- When a result is about a helper (subagent), say how the mod targeted it: calls take the helper's `agentId`; events inside a helper carry `e.agentId`; main-agent events carry none.

## Tables and diagrams

Show tables and comparisons as markdown tables, and flows as mermaid diagrams. Do not commit picture files for them; markdown renders on its own. Demo recordings (recording.svg) are the exception.

## Git

- Work on a branch, not `master`. Commit only your own paths: `git commit -m "..." -- <paths>`.
- Before any push, scan for secrets: `gitleaks git . --redact`. Do not commit credentials, a copy of `.credentials.json`, tokens or keys. Shred temporary credential copies.
- Do not rewrite published history.

## Writing

Plain English. One idea per sentence, sentences of at most about 20 words. No marketing words. No personal names, company names or internal project words. Say what was not tested.
