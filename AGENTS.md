# Working in this repo

Read this before you change anything.

The rules below that say "prefer" are defaults, not laws. If following one would show the reader less, break it, and say why in one line in your commit or on the page.

## What's here

This is a public showcase of Claude Code mods.

Each numbered folder (`XX-name`) is one demo: one mod that does one thing, a terminal recording of it, and a README that explains it.

`docs/tested-behavior/` is where we write down what we tested and what we found, with proof.

`PLAN.md` lists every feature and where it stands.

For the API itself, trust the plugin-authoring skill that ships with Claude Code and its types file, `claude-code.d.ts`. `docs/DOLLAR_REFERENCE.md` and `docs/ALL_INTERFACES.md` are generated from it.

## Making a demo

Start by opening two or three existing demos. Look at the mod, `script.json`, the README and the recording, and follow the same shape.

Match their style too, not only their sections: the previous/next navigation line, a link from every API name to its anchor in `docs/DOLLAR_REFERENCE.md`, the Behind-the-scenes diagram, and the same icons. The same goes for pages in `docs/tested-behavior/`: link each result to the demo that proves it.

A demo is done when it has all six:

1. **The mod**, in `XX-name/mod/`. `claude plugin validate XX-name/mod` passes.
2. **The script**, `XX-name/script.json`: what the recorded session types and waits for. Put any files it needs in `seed/`.
3. **The recording**, `XX-name/recording.svg`, from a real session:
   ```
   python3 runner/record.py XX-name --model haiku
   ```
   Record one demo at a time, since each run uses a lot of memory. Watch the result before you commit. Use `--env KEY=VAL` or `--claude-args "..."` if the session needs settings.
4. **The README**, with these sections in this order:
   - What you will see
   - What to look at
   - Plain Claude Code vs with this mod
   - Behind the scenes
   - How it works
   - Try it
   - Limits, Detection, Defence (only if they apply)
   - Recorded on
   - Interfaces used
5. **A row in the table** of the root `README.md`, like the rows around it.
6. **A passing check**: `python3 tools/check_demos.py`. Run it before every push.

Some demos are test harnesses that can't be recorded in full. Record the clearest single case anyway, and say in the README what the recording leaves out and where the full results are.

## Writing down what we tested

When a demo measures something, keep its results in `RESULTS.md` and a `run.sh` that reruns it.

For every result, show:
- the proof, copied word for word (a log line or a transcript quote);
- the exact code the mod ran, with `file:line`;
- the model, the Claude Code version and how many runs.

Mark each claim as **tested** (with proof) or **documented only** (from the types file, not run).

Before you write that something "doesn't work", run it at least three times. We once had a single failed run flip on the rerun.

When runs disagree, "inconsistent" is not a result. Find out why: compare the runs (code version, timing, inputs), try to make the odd result happen on purpose, and write down the cause. If you can't find it, say what you checked and what would settle it.

When a result is about a helper (a subagent), say how the mod reached it. Calls take the helper's `agentId`. Events inside a helper carry `e.agentId`; the main agent's events don't.

Pages in `docs/tested-behavior/` prefer this order: the question, what we expected, how we tested, what happened, the conclusion, surprises, and how to rerun. Add each new page to the folder's README.

## Tables and pictures

Prefer markdown tables and mermaid diagrams to picture files. Use a picture or an animation when markdown can't show the thing, like a terminal recording.

## Before you push: a stranger check

Have someone who did not build the change look at it cold: a fresh agent or a person, with only the result and two older demos.

They answer four questions:
- What does this show? (Without the README, from the recording or the page alone.)
- What do the older demos have that this lacks?
- What is unclear, too fast or missing?
- Is there anything private: names, internal notes, local paths?

Fix what they find and ask again. Push when they find nothing.

## Git

Work on a branch, not `master`, and commit only the files you changed: `git commit -m "..." -- <paths>`.

Scan for secrets before every push: `gitleaks git . --redact`.

## Writing style

Write plain English, one idea per sentence. Keep sentences short.

Leave out marketing words, people's names and company names.

If you didn't test something, say so.
