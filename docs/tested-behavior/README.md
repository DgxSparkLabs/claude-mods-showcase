# Tested behavior

This folder records what we tested in Claude Code mods, how we tested it, and what we found. Read it so you are not surprised later.

Every page has the same layout:

1. Question
2. What we expected
3. How we tested (exact command, model, version, runs)
4. What happened (verbatim proof lines)
5. Conclusion
6. Edge cases and surprises
7. How to rerun

Every result shows the exact code the mod executed, with file:line.

Rules for every claim:

- A claim cites its proof: a line in a RESULTS.md file or a log line.
- If we only read it in the Claude Code type file, the page says "documented only (types line N), not run".
- Type-file line numbers are from version 2.1.333. Runs are on 2.1.337. Lines inside types can be off by about 15.

## Pages

| Page | Answers |
|---|---|
| [giving-information-to-agents.md](giving-information-to-agents.md) | How do I give a helper (sub-agent) or the main agent extra information? Which way should I use? What surprised us? |
| [settings-a-mod-cannot-change.md](settings-a-mod-cannot-change.md) | Which settings can a mod patch with `settings.read`, and which have no effect? |
| [environment-and-helpers.md](environment-and-helpers.md) | Does an environment variable reach a helper's Bash? |

Pictures are in [img/](img/).

## Words used

- **Main agent**: the agent the person talks to.
- **Helper**: an agent the main agent starts with the Agent tool. Also called a sub-agent.
- **Mod**: a plugin whose hooks run inside the Claude Code process.
- **Marker**: a unique word a hook adds, so we can search for it in a transcript.
