# How to work in this repository (for agents and people)

- Read this file before you change anything here.
- A rule here that says "prefer" is a default, not a law.
- Depart from it when following it would show the reader less.
- When you depart, say why in one line, in the commit or on the page.

## What this repository is

- A public showcase of Claude Code mods.
- Each numbered folder (`XX-name`) is one demo: one mod that shows one thing a mod can do.
- Each demo has a terminal recording and a README.
- `docs/tested-behavior/` holds what we tested and found, with proof.
- `PLAN.md` is the feature inventory and status.
- The API source of truth is the plugin-authoring skill that ships with Claude Code (`reference.md`, `examples/`) and its types file `claude-code.d.ts`.
- `docs/DOLLAR_REFERENCE.md` and `docs/ALL_INTERFACES.md` are generated from it (`tools/gen_reference.py`, `tools/extract_api.py`).

## A demo is done only when all of these exist

- Before you build a demo, look at two or three existing demos for inspiration: their mod, script.json, README and recording.
- Follow their shape.

1. `XX-name/mod/` with `.claude-plugin/plugin.json`, `hooks/hooks.json` and the hooks module.
   - `claude plugin validate XX-name/mod` passes.
2. `XX-name/script.json`, and `seed/` if the demo needs files.
   - The steps a recorded session types and waits for.
3. `XX-name/recording.svg`, made by a real session: `python3 runner/record.py XX-name --model haiku`.
   - Record one demo at a time (memory).
   - Look at the result before you commit.
   - `--env KEY=VAL` and `--claude-args "..."` pass settings to the recorded session.
4. `XX-name/README.md` with these sections, in this order:
   - `## What you will see`, `## What to look at`, `## Plain Claude Code vs with this mod`, `## Behind the scenes`, `## How it works`, `## Try it`
   - optional `## Limits`, `## Detection`, `## Defence`
   - `## Recorded on`, `## Interfaces used`
   - Copy the shape of an existing demo's README.
5. A row for the demo in the table of the root `README.md`, like the rows around it.
6. `python3 tools/check_demos.py` passes.
   - Run it before every push.
   - A demo with results but no recording or README is not done.

- A test harness that cannot be recorded (for example a headless check of many settings) still needs a recording of its clearest single case.
- Its README says what the recording does not show, and where the proof is.

## Tested results (RESULTS.md and docs/tested-behavior)

- A demo that measures something keeps `RESULTS.md` and a `run.sh` that reruns it.
- Each result has a verbatim proof line (a log line or a transcript quote).
- Each result names the model, the Claude Code version and the number of runs.
- Label every claim: **tested** (with its proof) or **documented only** (types file line, not run).
- A "does not work" or "does not reach" result needs at least 3 runs before a page states it.
  - A rerun once flipped such a result.
- Every result shows the exact code the mod executed, as a code block, with `file:line`.
  - Tables show it too, in a code column.
  - Saying where and how is not enough.
- `docs/tested-behavior/` pages prefer this layout: Question, What we expected, How we tested, What happened, Conclusion, Edge cases and surprises, How to rerun.
  - Text plus at least one table or diagram.
  - Update the folder's README index when you add a page.
- When a result is about a helper (subagent), say how the mod targeted it:
  - calls take the helper's `agentId`;
  - events inside a helper carry `e.agentId`;
  - main-agent events carry none.

## Tables and diagrams

- Prefer markdown tables and mermaid diagrams over picture files.
- Prefer a picture or an animation when markdown cannot show the thing, for example a terminal recording (`recording.svg`).

## Git

- Work on a branch, not `master`.
- Commit only your own paths: `git commit -m "..." -- <paths>`.
- Before any push, scan for secrets: `gitleaks git . --redact`.

## Writing

- Plain English.
- One idea per sentence, sentences of at most about 20 words.
- No marketing words.
- No personal names, company names or internal project words.
- Say what was not tested.
