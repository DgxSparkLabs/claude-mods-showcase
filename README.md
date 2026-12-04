# Claude Code mods showcase

Status: work in progress. The plan is in [PLAN.md](PLAN.md). The demos come in batches of five.

## What this is

A mod changes how Claude Code itself behaves and looks. It is a plugin folder with one TypeScript module. The module adds hooks on engine events and calls the engine through `$`.

Each numbered folder here shows one thing a mod can do:

- `mod/`: the mod, ready for `claude --plugin-dir`.
- `recording.svg`: an animated terminal recording of a scripted session.
- `README.md`: the narration of that recording. It says what to look at, and what plain Claude Code cannot do without the mod.

After the 25 features come advanced showcases that combine them. The first one is a mod that lets the agent compact its own context and wake itself with a note.

## Who it is for

- People: read the top table, watch the recordings, then copy a mod folder and change it.
- Agents: read this file and PLAN.md. Each folder README names the events and `$` calls it uses, so you can find them in the type file that ships with Claude Code.

## Try one

```sh
claude --plugin-dir ./01-tool-call/mod
claude plugin validate ./01-tool-call/mod
```

## Version

Mods are an early-access API and change between releases. Each folder README names the Claude Code version it was recorded on.

## Features

| # | Feature | Status |
|---|---|---|
| 01-25 | See PLAN.md, section 1 | planned |
| A1 | Self-compaction with a note to self | built, published separately |

## License

MIT. See [LICENSE](LICENSE).
