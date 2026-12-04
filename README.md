# Claude Code mods showcase

![What a Claude Code mod can do](docs/capability-map.svg)

Numbers point to the demo folders.

Status: work in progress. The plan is in [PLAN.md](PLAN.md). The demos come in batches of five.

## What this is

A mod changes how Claude Code itself behaves and looks. It is a plugin folder with one TypeScript module. The module adds hooks on engine events and calls the engine through `$`.

Each numbered folder here shows one thing a mod can do:

- `mod/`: the mod, ready for `claude --plugin-dir`.
- `recording.svg`: an animated terminal recording of a scripted session.
- `README.md`: the narration of that recording. It says what to look at, and what plain Claude Code cannot do without the mod.

After the 25 features come advanced showcases that combine them. The first one is a mod that lets the agent compact its own context and wake itself with a note.

## Who it is for

- People: read the map and the index, watch the recordings, then copy a mod folder and change it.
- Agents: read this file and PLAN.md. Each folder README names the events and `$` calls it uses, so you can find them in the type file that ships with Claude Code.

## Try one

```sh
claude --plugin-dir ./01-tool-call/mod
claude plugin validate ./01-tool-call/mod
```

## Version

Mods are an early-access API and change between releases. Each folder README names the Claude Code version it was recorded on.

## Index of demos

Click a picture to open its folder. Pictures animate on GitHub.

<table>
<tr>
<td align="center" width="33%"><a href="01-tool-call/"><img src="01-tool-call/recording.svg" width="260" alt="Recording of demo 01"></a><br><a href="01-tool-call/"><b>01 Tool call</b></a><br>Delete that never deletes</td>
<td align="center" width="33%"><a href="02-permission-verdicts/"><img src="02-permission-verdicts/recording.svg" width="260" alt="Recording of demo 02"></a><br><a href="02-permission-verdicts/"><b>02 Permission verdicts</b></a><br>An allowance for edits</td>
<td align="center" width="33%"><a href="03-prompt-intake/"><img src="03-prompt-intake/recording.svg" width="260" alt="Recording of demo 03"></a><br><a href="03-prompt-intake/"><b>03 Prompt intake</b></a><br>A question before the guess</td>
</tr>
<tr>
<td align="center" width="33%"><a href="04-turns-from-outside/"><img src="04-turns-from-outside/recording.svg" width="260" alt="Recording of demo 04"></a><br><a href="04-turns-from-outside/"><b>04 Turns from outside</b></a><br>Files that start turns</td>
<td align="center" width="33%"><a href="05-prompt-box/"><img src="05-prompt-box/recording.svg" width="260" alt="Recording of demo 05"></a><br><a href="05-prompt-box/"><b>05 The prompt box</b></a><br>A draft that knows your repo</td>
<td align="center" width="33%"><a href="07-mentions-reminders/"><img src="07-mentions-reminders/recording.svg" width="260" alt="Recording of demo 07"></a><br><a href="07-mentions-reminders/"><b>07 @-mentions and reminders</b></a><br>@ means what it means</td>
</tr>
</table>

## All features

| # | Feature | What it does | Demo |
|---|---|---|---|
| [01](01-tool-call/) | Tool call | Change a tool's input, read its result, or answer in its place. | [01-tool-call](01-tool-call/) |
| [02](02-permission-verdicts/) | Permission verdicts | Allow, ask or deny from live session state, not fixed rules. | [02-permission-verdicts](02-permission-verdicts/) |
| [03](03-prompt-intake/) | Prompt intake | Hold, question, rewrite or refuse a prompt before the turn starts. | [03-prompt-intake](03-prompt-intake/) |
| [04](04-turns-from-outside/) | Turns from outside | Start a turn from a file, a timer or another session. | [04-turns-from-outside](04-turns-from-outside/) |
| [05](05-prompt-box/) | The prompt box | Paint the draft, add typeahead rows, fill or suggest the next prompt. | [05-prompt-box](05-prompt-box/) |
| 06 | The engine's own words | Read and change the system prompt, its sections and commit trailers. | planned |
| [07](07-mentions-reminders/) | @-mentions and reminders | Redirect or refuse what `@path` reads; rewrite injected reminders. | [07-mentions-reminders](07-mentions-reminders/) |
| 08 | Custom tools | Give the model new tools that run inside the session. | planned |
| 09 | Slash commands and settings rows | Add `/commands` at run time and guard `/config` rows. | planned |
| 10 | Panes | A framed panel beside the chat with buttons, inputs and selects. | planned |
| 11 | Band and cell beside the prompt | A live row above the prompt and a small cell next to it. | planned |
| 12 | Redraw the transcript | Draw tool rows, results, code blocks and messages your way. | planned |
| 13 | The chrome | Spinner words, turn duration, welcome header, placeholder, tips. | planned |
| 14 | Telling the person | Status line, toasts, OS notifications and dialog notices. | planned |
| 15 | Pixels in a terminal | Cell graphics, pictures and a layer under the interface. | planned |
| 16 | Rows of your own | Named transcript rows that the model can read and that survive resume. | planned |
| 17 | Rewrite what is stored | Every stored row passes your hook before it is saved and sent. | planned |
| 18 | Memory and timers | State that survives reload, a store that survives sessions, clocks. | planned |
| 19 | The model, called by the mod | One-off completions, streams, session forks and classifiers. | planned |
| 20 | Subagents | Define agent types, spawn agents and review their reports. | planned |
| 21 | Compaction and the conversation | Decide what a compaction keeps; compact, resume or branch from code. | planned |
| 22 | The model request itself | See and answer each request of a turn; start, step, end, abort. | planned |
| 23 | The host | Files, processes, network and WebAssembly, with no model and no tokens. | planned |
| 24 | Look and sound | A color theme, a moving backdrop, a shader, ambient sound (desktop, mobile). | planned |
| 25 | Version control, any system | Isolated working copies for agents outside Git; custom diff and status. | planned |
| A1 | Self-compaction with a note to self | The agent compacts its own context and wakes itself with a note. | built, published separately |

## License

MIT. See [LICENSE](LICENSE).
