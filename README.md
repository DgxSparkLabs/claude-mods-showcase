# Claude Code mods showcase

![What a Claude Code mod can do](docs/capability-map.svg)

Every event, `$` call and screen spot of Claude Code 2.1.336 is on this map; the full list is in [docs/ALL_INTERFACES.md](docs/ALL_INTERFACES.md), checked by `python3 tools/coverage.py`.

To see `$` as an indented reference, each noun, method, option and event with its signature and the demo that uses it, read [docs/DOLLAR_REFERENCE.md](docs/DOLLAR_REFERENCE.md). A daily workflow, `api-watch`, warns when a new Claude Code changes it.

Numbers point to the demo folders.

## How a mod works

![How a Claude Code mod works](docs/how-mods-work.svg)

A mod is a function that runs inside the Claude Code session. It talks to the engine in two directions. Claude Code calls the mod through hooks, written `on(event, matcher?, hook)`, and the mod calls Claude Code through `$`.

A hook has the shape `($, e, next)`. Several mods are stacked, and the chain order decides which one runs first. `next(e)` passes the event to the next mod, and at the end to the engine's own behaviour.

A hook can watch (call `next` and return its result), change (call `next` with a changed `e`, or change the result), or replace (return without calling `next`).

To draw, a [`ui.render`](docs/DOLLAR_REFERENCE.md#ref-ui-render) hook returns a tree of building blocks such as Box, Text and Button, taken from [`$.ui.resolve(e)`](docs/DOLLAR_REFERENCE.md#ref-dollar-ui-resolve), for one spot on the screen.

A mod has three places to keep data. Module variables are lost on reload. [`$.state`](docs/DOLLAR_REFERENCE.md#noun-state) survives a hot reload and lasts for the session. [`$.store`](docs/DOLLAR_REFERENCE.md#noun-store) survives across sessions.

A mod is a plugin folder: `plugin.json`, `hooks/hooks.json` and `hooks/register.tsx`, plus `types/index.d.ts` for [`$.state`](docs/DOLLAR_REFERENCE.md#noun-state). Load it with `claude --plugin-dir`; saving a file reloads it.

A mod runs inside the session process and can see and rewrite your prompts, tool calls, results and the screen. Installing one is full trust.

This is early access, and names change between Claude Code versions.

Status: work in progress. The plan is in [PLAN.md](PLAN.md). The demos come in batches of five.

## What this is

A mod changes how Claude Code itself behaves and looks. It is a plugin folder with one TypeScript module. The module adds hooks on engine events and calls the engine through `$`.

Each numbered folder here shows one thing a mod can do:

- `mod/`: the mod, ready for `claude --plugin-dir`.
- `recording.svg`: an animated terminal recording of a scripted session.
- `README.md`: the narration of that recording. It says what to look at, and what plain Claude Code cannot do without the mod.

After the 25 features come advanced showcases that combine them. The first one is a mod that lets the agent compact its own context and wake itself with a note.

## Who it is for

- People: read the map and the demos table, watch the recordings, then copy a mod folder and change it.
- Agents: read this file and PLAN.md. Each folder README names the events and `$` calls it uses, so you can find them in the type file that ships with Claude Code.

## Try one

```sh
claude --plugin-dir ./01-tool-call/mod
claude plugin validate ./01-tool-call/mod
```

## Version

Mods are an early-access API and change between releases. Each folder README names the Claude Code version it was recorded on.

## Demos

| # | Recording | Feature | What it does |
|---|---|---|---|
| [01](01-tool-call/) | <a href="01-tool-call/"><img src="01-tool-call/recording.svg" width="260" alt="Recording of demo 01"></a> | **[Tool call](01-tool-call/)**<br>Delete that never deletes | Change a tool's input, read its result, or answer in its place. |
| [02](02-permission-verdicts/) | <a href="02-permission-verdicts/"><img src="02-permission-verdicts/recording.svg" width="260" alt="Recording of demo 02"></a> | **[Permission verdicts](02-permission-verdicts/)**<br>An allowance for edits | Allow, ask or deny from live session state, not fixed rules. |
| [03](03-prompt-intake/) | <a href="03-prompt-intake/"><img src="03-prompt-intake/recording.svg" width="260" alt="Recording of demo 03"></a> | **[Prompt intake](03-prompt-intake/)**<br>A question before the guess | Hold, question, rewrite or refuse a prompt before the turn starts. |
| [04](04-turns-from-outside/) | <a href="04-turns-from-outside/"><img src="04-turns-from-outside/recording.svg" width="260" alt="Recording of demo 04"></a> | **[Turns from outside](04-turns-from-outside/)**<br>Files that start turns | Start a turn from a file, a timer or another session. |
| [05](05-prompt-box/) | <a href="05-prompt-box/"><img src="05-prompt-box/recording.svg" width="260" alt="Recording of demo 05"></a> | **[The prompt box](05-prompt-box/)**<br>A draft that knows your repo | Paint the draft, add typeahead rows, fill or suggest the next prompt. |
| [06](06-engine-words/) | <a href="06-engine-words/"><img src="06-engine-words/recording.svg" width="260" alt="Recording of demo 06"></a> | **[The engine's own words](06-engine-words/)**<br>System prompt X-ray | Read and change the system prompt, its sections and commit trailers. |
| [07](07-mentions-reminders/) | <a href="07-mentions-reminders/"><img src="07-mentions-reminders/recording.svg" width="260" alt="Recording of demo 07"></a> | **[@-mentions and reminders](07-mentions-reminders/)**<br>@ means what it means | Redirect or refuse what `@path` reads; rewrite injected reminders. |
| [08](08-custom-tools/) | <a href="08-custom-tools/"><img src="08-custom-tools/recording.svg" width="260" alt="Recording of demo 08"></a> | **[Custom tools](08-custom-tools/)**<br>Tools that look at the model | Give the model new tools that run inside the session. |
| [09](09-commands-settings/) | <a href="09-commands-settings/"><img src="09-commands-settings/recording.svg" width="260" alt="Recording of demo 09"></a> | **[Slash commands and settings rows](09-commands-settings/)**<br>Your Makefile, zero-token commands | Add `/commands` at run time and guard `/config` rows. |
| [10](10-panes/) | <a href="10-panes/"><img src="10-panes/recording.svg" width="260" alt="Recording of demo 10"></a> | **[Panes](10-panes/)**<br>Keep or revert, per file | A framed panel beside the chat with buttons, inputs and selects. |
| [11](11-band-cell/) | <a href="11-band-cell/"><img src="11-band-cell/recording.svg" width="260" alt="Recording of demo 11"></a> | **[Band and cell beside the prompt](11-band-cell/)**<br>The turn's trail, always visible | A live row above the prompt and a small cell next to it. |
| [12](12-redraw-transcript/) | <a href="12-redraw-transcript/"><img src="12-redraw-transcript/recording.svg" width="260" alt="Recording of demo 12"></a> | **[Redraw the transcript](12-redraw-transcript/)**<br>200 test lines, one row | Draw tool rows, results, code blocks and messages your way. |
| [13](13-chrome/) | <a href="13-chrome/"><img src="13-chrome/recording.svg" width="260" alt="Recording of demo 13"></a> | **[The chrome](13-chrome/)**<br>Chrome that tells the truth | Spinner words, turn duration, welcome header, placeholder, tips. |
| [14](14-telling-the-person/) | <a href="14-telling-the-person/"><img src="14-telling-the-person/recording.svg" width="260" alt="Recording of demo 14"></a> | **[Telling the person](14-telling-the-person/)**<br>It tells you when it waits | Status line, toasts, OS notifications and dialog notices. |
| [15](15-pixels/) | <a href="15-pixels/"><img src="15-pixels/recording.svg" width="260" alt="Recording of demo 15"></a> | **[Pixels in a terminal](15-pixels/)**<br>Commit history plays Life | Cell graphics, pictures and a layer under the interface. |
| [16](16-own-rows/) | <a href="16-own-rows/"><img src="16-own-rows/recording.svg" width="260" alt="Recording of demo 16"></a> | **[Rows of your own](16-own-rows/)**<br>Cards that survive a resume | Named transcript rows that the model can read and that survive resume. |
| [17](17-rewrite-stored/) | <a href="17-rewrite-stored/"><img src="17-rewrite-stored/recording.svg" width="260" alt="Recording of demo 17"></a> | **[Rewrite what is stored](17-rewrite-stored/)**<br>The key never lands | Every stored row passes your hook before it is saved and sent. |
| [18](18-memory-timers/) | <a href="18-memory-timers/"><img src="18-memory-timers/recording.svg" width="260" alt="Recording of demo 18"></a> | **[Memory and timers](18-memory-timers/)**<br>Reload forgets, state remembers | State that survives reload, a store that survives sessions, clocks. |
| [19](19-model-calls/) | <a href="19-model-calls/"><img src="19-model-calls/recording.svg" width="260" alt="Recording of demo 19"></a> | **[The model, called by the mod](19-model-calls/)**<br>Side question, off the record | One-off completions, streams, session forks and classifiers. |
| [20](20-subagents/) | <a href="20-subagents/"><img src="20-subagents/recording.svg" width="260" alt="Recording of demo 20"></a> | **[Subagents](20-subagents/)**<br>The mod hires its own reviewer | Define agent types, spawn agents and review their reports. |
| [21](21-compaction/) | <a href="21-compaction/"><img src="21-compaction/recording.svg" width="260" alt="Recording of demo 21"></a> | **[Compaction and the conversation](21-compaction/)**<br>Pin it, compact, still verbatim | Decide what a compaction keeps; compact, resume or branch from code. |
| [22](22-model-request/) | <a href="22-model-request/"><img src="22-model-request/recording.svg" width="260" alt="Recording of demo 22"></a> | **[The model request itself](22-model-request/)**<br>Record once, replay free | See and answer each request of a turn; start, step, end, abort. |
| [23](23-host/) | <a href="23-host/"><img src="23-host/recording.svg" width="260" alt="Recording of demo 23"></a> | **[The host](23-host/)**<br>A QR code, computed in WebAssembly | Files, processes, network and WebAssembly, with no model and no tokens. |
| 24 | planned | **Look and sound** | A color theme, a moving backdrop, a shader, ambient sound (desktop, mobile). |
| [25](25-version-control/) | <a href="25-version-control/"><img src="25-version-control/recording.svg" width="260" alt="Recording of demo 25"></a> | **[Version control, any system](25-version-control/)**<br>Isolation without Git | Isolated working copies for agents outside Git; custom diff and status. |
| A1 | built, published separately | **Self-compaction with a note to self** | The agent compacts its own context and wakes itself with a note. |

## License

MIT. See [LICENSE](LICENSE).
