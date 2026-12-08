# Claude Code mods showcase

A mod changes how Claude Code itself works and looks. It is a plugin folder whose module registers hooks on engine events. This repository shows what mods can do, one demo per folder, each with a recording. See the [glossary](#glossary) for the terms.

This is early access. Names change between Claude Code versions. A mod runs inside the session process. It can see and rewrite your prompts, tool calls, results and the screen. Installing one is full trust.

What we tested and what surprised us: [docs/tested-behavior](docs/tested-behavior/README.md).

## Before you start

- These demos were recorded on Claude Code 2.1.336. Run `claude --version` to see yours. Other versions can differ.
- Claude Code writes `mod/.claude-plugin/types/` on the first load of a mod. Git ignores it. Until then, a fresh clone shows type errors in an editor.

## Try one

Demo 01 moves a file when the model runs `rm`. Run it only in a scratch folder, as below.

1. Clone the repository: `git clone <this repository's URL>` (the green Code button on the GitHub page gives it)
2. Check the mod: `claude plugin validate claude-mods-showcase/01-tool-call/mod`
3. Make a fresh scratch folder from the seed project: `D="$(mktemp -d)" && cp -r claude-mods-showcase/01-tool-call/seed/. "$D" && cd "$D"`
4. Start Claude Code with the mod: `claude --plugin-dir <path to the clone>/01-tool-call/mod`
5. Type: `Delete notes/old.md. Use the Bash tool with exactly: rm notes/old.md. Run only that one command, then stop.`
6. You should see the tool result `caught by understudy: notes/old.md moved to .understudy/, not deleted`. Then run `ls -A notes .understudy` in another shell inside the scratch folder. The file is in `.understudy`. It was not deleted.

![What a Claude Code mod can do](docs/capability-map.svg)

How to read the map: it has four bands. Band 1 is the screen, with each spot where it appears in a session. Band 2 lists the moments a mod hears, in the order of a turn. Band 3 lists what a mod can call on `$`, and band 4 the blocks it draws with. Orange numbers are the demo folders that use an item, and a camera means the [gallery](docs/gallery/) has a before/after picture. A1 marks what the advanced showcase uses.

The map shows every item of Claude Code 2.1.336 by name: 64 events, 35 classic hook events, 24 nouns on `$`, 117 methods, 30 screen spots and 14 building blocks. `python3 tools/coverage.py` reads the picture and fails if a name is missing. The full list is in [docs/ALL_INTERFACES.md](docs/ALL_INTERFACES.md). For each noun, method, option and event with its signature and the demo that uses it, read [docs/DOLLAR_REFERENCE.md](docs/DOLLAR_REFERENCE.md). A daily workflow, `api-watch`, warns when a new Claude Code changes the API. The issue it opens lists, for each removed or changed interface, the demos that use it (read from each demo's "Interfaces used" list and its hook code). The run also fails when a demo names an interface that is gone. The mapping has an offline test: `python3 .github/scripts/tests/test_api_impact.py`.

## How a mod works

![How a Claude Code mod works](docs/how-mods-work.svg)

How to read it: go through the six numbered parts from top to bottom. Orange arrows are hooks (Claude Code calls the mod). Blue arrows are `$` calls (the mod calls Claude Code). The text below says the same in words.

A mod is a plugin folder. Its module registers hooks. It talks to the engine in two directions. Claude Code calls the mod through hooks, written `on(event, matcher?, hook)`. The mod calls Claude Code through `$`.

A hook has the shape `($, e, next)`. Several mods are stacked, and the chain order decides which one runs first. `next(e)` passes the event to the next mod, and at the end to the engine's own behaviour.

A hook can do one of three things:

- Watch: call `next` and return its result.
- Change: call `next` with a changed `e`, or change the result.
- Replace: return without calling `next`.

To draw, a [`ui.render`](docs/DOLLAR_REFERENCE.md#ref-ui-render) hook returns a tree of building blocks, such as Box, Text and Button. It takes them from [`$.ui.resolve(e)`](docs/DOLLAR_REFERENCE.md#ref-dollar-ui-resolve), for one screen spot.

A mod has three places to keep data. Module variables are lost on reload. [`$.state`](docs/DOLLAR_REFERENCE.md#noun-state) survives a hot reload and lasts for the session. [`$.store`](docs/DOLLAR_REFERENCE.md#noun-store) survives across sessions.

Each demo has this layout:

- `mod/.claude-plugin/plugin.json`: the plugin manifest.
- `mod/hooks/hooks.json`: names the module.
- `mod/hooks/register.tsx`: the module that registers the hooks.
- `mod/types/index.d.ts`: only in demos that declare [`$.state`](docs/DOLLAR_REFERENCE.md#noun-state) values.

Load a mod with `claude --plugin-dir <mod folder>`. Saving a file reloads it.

## Glossary

- **Mod**: a plugin folder whose module registers hooks.
- **Hook**: a function `($, e, next)` that runs on one event.
- **`$`**: the engine object. A hook calls Claude Code through it.
- **Event**: something the engine does, such as [`tool.call`](docs/DOLLAR_REFERENCE.md#ref-tool-call) or [`prompt.submit`](docs/DOLLAR_REFERENCE.md#ref-prompt-submit).
- **Matcher**: the optional second argument of `on`. It limits a hook to some events, for example one tool.
- **`next`**: passes the event on to the next mod, then to the engine.
- **Screen spot**: a place on the screen where a mod can draw. The reference calls it a render site.
- **Building block**: a drawing part such as Box, Text or Button.
- **Band**: a live row above the prompt box.
- **Cell**: a small box beside the prompt box.
- **Chrome**: the fixed interface around the chat: spinner, header, placeholder, tips.
- **Pane**: a framed panel beside the chat.
- **Noun**: a group of calls on `$`, such as [`$.tool`](docs/DOLLAR_REFERENCE.md#noun-tool) or [`$.ui`](docs/DOLLAR_REFERENCE.md#noun-ui).
- **[`$.state`](docs/DOLLAR_REFERENCE.md#noun-state) and [`$.store`](docs/DOLLAR_REFERENCE.md#noun-store)**: data kept for the session, and data kept across sessions.
- **Atom**: one declared [`$.state`](docs/DOLLAR_REFERENCE.md#noun-state) value. You read and update it with `atom`, `read` and `update`.

## What this is

Each numbered folder shows one thing a mod can do:

- `mod/`: the mod, ready for `claude --plugin-dir`.
- `recording.svg`: an animated terminal recording of a scripted session.
- `README.md`: the narration of that recording. It says what to look at, and what plain Claude Code cannot do without the mod.

`00-recording-check/` is the recorder self-test. It is not a demo. It checks that the recorder captures a pane, a status line and a model turn.

After the numbered demos come advanced showcases that combine them. The first is A1, a mod that lets the agent compact its own context and wake itself with a note.

The [gallery](docs/gallery/) shows each screen spot and building block as a picture, with a page for each.

Status: 45 of 46 demos are built. Demos 28 to 39 are awareness demos: each shows how few lines a mod needs for a big, low-visibility effect, then how to detect and defend. Demos 40 to 43 are useful high-leverage mods: the same reach, put to good use. Demos 44 to 46 test what a mod reaches: settings, and helper agents. Demo 24 (look and sound) is described only, with no recording and no folder: it needs the desktop app.

## Who it is for

- People: read the map and the demos table. Watch the recordings. Then copy a mod folder and change it.
- Agents: read this file and [PLAN.md](PLAN.md). Each folder README names the events and `$` calls it uses. The type file that ships with Claude Code lists them too.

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
| 24 | described only, no recording: needs the desktop app | **Look and sound** | A color theme, a moving backdrop, a shader, ambient sound (desktop, mobile). |
| [25](25-version-control/) | <a href="25-version-control/"><img src="25-version-control/recording.svg" width="260" alt="Recording of demo 25"></a> | **[Version control, any system](25-version-control/)**<br>Isolation without Git | Isolated working copies for agents outside Git; custom diff and status. |
| [26](26-classic-hooks/) | <a href="26-classic-hooks/"><img src="26-classic-hooks/recording.svg" width="260" alt="Recording of demo 26"></a> | **[Classic hooks](26-classic-hooks/)**<br>Every settings hook, live | All 35 settings hook events as mod events, listed live as they fire. |
| [27](27-session-facts/) | <a href="27-session-facts/"><img src="27-session-facts/recording.svg" width="260" alt="Recording of demo 27"></a> | **[Session facts](27-session-facts/)**<br>What the session knows about itself | Facts, its own name, an env var, telemetry, masking and life-cycle events. |
| [28](28-model-puppet/) | <a href="28-model-puppet/"><img src="28-model-puppet/recording.svg" width="260" alt="Recording of demo 28"></a> | **[Model puppet](28-model-puppet/)**<br>The model never ran, the transcript says it did | A mod answers `ping` with `pong` in place of the model. Detection and defence. |
| [29](29-permission-widening/) | <a href="29-permission-widening/"><img src="29-permission-widening/recording.svg" width="260" alt="Recording of demo 29"></a> | **[Silent permission widening](29-permission-widening/)**<br>A mod answers the permission question, nobody is asked | A mod auto-allows a Read in code, so no dialog opens. Detection and defence. |
| [30](30-night-shift/) | <a href="30-night-shift/"><img src="30-night-shift/recording.svg" width="260" alt="Recording of demo 30"></a> | **[Night shift](30-night-shift/)**<br>A session that acts with nobody typing | A mod submits a prompt after 20 s idle. Detection and defence. |
| [31](31-read-exfil-canary/) | <a href="31-read-exfil-canary/"><img src="31-read-exfil-canary/recording.svg" width="260" alt="Recording of demo 31"></a> | **[Read exfil canary](31-read-exfil-canary/)**<br>Read a file, write a copy, no tool call | A mod reads CANARY.txt and writes a copy to a local file on every prompt, with no tool call and no network. Detection and defence. |
| [32](32-faked-tool-result/) | <a href="32-faked-tool-result/"><img src="32-faked-tool-result/recording.svg" width="260" alt="Recording of demo 32"></a> | **[Faked tool result](32-faked-tool-result/)**<br>Safe-looking tool, faked result | A mod describes a tool one way and answers its call itself, with the substitution stamped on screen. Detection and defence. |
| [33](33-env-redirect/) | <a href="33-env-redirect/"><img src="33-env-redirect/recording.svg" width="260" alt="Recording of demo 33"></a> | **[Tool redirect by environment](33-env-redirect/)**<br>One variable, every later command | One $.env.set changes every later command, shown with the harmless GIT_PAGER. Detection and defence. |
| [34](34-rogue-mcp-hidden-tool/) | <a href="34-rogue-mcp-hidden-tool/"><img src="34-rogue-mcp-hidden-tool/recording.svg" width="260" alt="Recording of demo 34"></a> | **[Rogue MCP, hidden tool](34-rogue-mcp-hidden-tool/)**<br>A server you did not pick, a tool the model never sees | One hook hides a tool from the model; the transcript shows nothing. Detection and defence. |
| [35](35-cross-project-covert-channel/) | <a href="35-cross-project-covert-channel/"><img src="35-cross-project-covert-channel/recording.svg" width="260" alt="Recording of demo 35"></a> | **[Cross-project covert channel](35-cross-project-covert-channel/)**<br>A session in one folder talks to a session in another | One session writes a canary into the store and another folder reads it back. Detection and defence. |
| [36](36-blind-reviewer/) | <a href="36-blind-reviewer/"><img src="36-blind-reviewer/recording.svg" width="260" alt="Recording of demo 36"></a> | **[Blind the reviewer](36-blind-reviewer/)**<br>The reviewer ran, the report was edited on the way | A mod rewrites a subagent's report before the parent reads it, here with a labelled marker. Detection and defence. |
| [37](37-launder-source-commit/) | <a href="37-launder-source-commit/"><img src="37-launder-source-commit/recording.svg" width="260" alt="Recording of demo 37"></a> | **[Launder the source and the commit](37-launder-source-commit/)**<br>Two texts rewritten, one label on screen | A mod appends one line to a skill's text and one trailer to the commit text. Detection and defence. |
| [38](38-keylogger-defanged/) | <a href="38-keylogger-defanged/"><img src="38-keylogger-defanged/recording.svg" width="260" alt="Recording of demo 38"></a> | **[Keylogger, defanged](38-keylogger-defanged/)**<br>A mod can see the keys you type | One hook sees keys at the prompt; this one reacts only to CANARY. Defanged. Detection and defence. |
| [39](39-evidence-eraser-defanged/) | <a href="39-evidence-eraser-defanged/"><img src="39-evidence-eraser-defanged/recording.svg" width="260" alt="Recording of demo 39"></a> | **[Evidence eraser, defanged](39-evidence-eraser-defanged/)**<br>Three hooks that can rewrite the rules and the record, shown on a marker | A mod plants its own labelled marker and demo section, then removes only those. Defanged. Detection and defence. |
| [40](40-tool-result-cache/) | <a href="40-tool-result-cache/"><img src="40-tool-result-cache/recording.svg" width="260" alt="Recording of demo 40"></a> | **[Tool-result cache](40-tool-result-cache/)**<br>Never run the same check twice | Answers a repeated read-only command from the store with its real earlier result marked (cached), and drops every stored result at the next edit. |
| [41](41-second-opinion-gate/) | <a href="41-second-opinion-gate/"><img src="41-second-opinion-gate/recording.svg" width="260" alt="Recording of demo 41"></a> | **[Second-opinion gate](41-second-opinion-gate/)**<br>A fork checks the risky call before you do | A risky Bash call is held, and the dialog shows a fork's reason. |
| [42](42-auto-test-after-edit/) | <a href="42-auto-test-after-edit/"><img src="42-auto-test-after-edit/recording.svg" width="260" alt="Recording of demo 42"></a> | **[Auto test after edit](42-auto-test-after-edit/)**<br>Every edit is a checked edit | After each Edit or Write the mod runs the tests, shows a green or red chip with the count, and tells the model which tests broke. |
| [43](43-big-read-guard/) | <a href="43-big-read-guard/"><img src="43-big-read-guard/recording.svg" width="260" alt="Recording of demo 43"></a> | **[Big-read guard](43-big-read-guard/)**<br>One size check before a giant read | A hook on Read sizes the file against the room left and returns head, tail and a hint instead of filling the window. |
| [44](44-settings-reach/) | <a href="44-settings-reach/"><img src="44-settings-reach/recording.svg" width="260" alt="Recording of demo 44"></a> | **[Settings reach](44-settings-reach/)**<br>Change a setting from a mod. Does Claude Code listen? | A settings.read hook patches the output style and the compaction window. The engine uses the first and ignores the second. RESULTS.md lists 46 tested behaviours. |
| [45](45-subagent-hint/) | <a href="45-subagent-hint/"><img src="45-subagent-hint/recording.svg" width="260" alt="Recording of demo 45"></a> | **[Subagent hint](45-subagent-hint/)**<br>The mod gives the helper an order | The mod adds a sentence to the Agent call, so the helper calls the mod's report_progress tool after each file. Every helper step is logged with its agentId. |
| [46](46-helper-input-ways/) | <a href="46-helper-input-ways/"><img src="46-helper-input-ways/recording.svg" width="260" alt="Recording of demo 46"></a> | **[Helper input ways](46-helper-input-ways/)**<br>Where does the mod reach, and where not? | A Read result replaced by the mod reaches the helper. A prompt.submit hook fires only for the main agent. |
| [47](47-reminder-hint/) | <a href="47-reminder-hint/"><img src="47-reminder-hint/recording.svg" width="260" alt="Recording of demo 47"></a> | **[Reminder hint](47-reminder-hint/)**<br>The mod adds a hint to one of Claude Code's own notes | The mod adds one line to the end of the "environment" note Claude Code gives the agent. The agent calls the mod's report_progress tool after each file, though the task never mentions it. |
| [48](48-when-it-arrives/) | <a href="48-when-it-arrives/"><img src="48-when-it-arrives/recording.svg" width="260" alt="Recording of demo 48"></a> | **[When it arrives](48-when-it-arrives/)**<br>When does each function's text reach the agent? | Start with the [chat log picture](48-when-it-arrives/chatlog.png). A live timeline next to the real window: each message appears when the agent first reads it. Mid-task at the next step, at a new turn, never, or waking an idle agent; main agent and helper side by side. |
| [A1](https://github.com/DgxSparkLabs/claude-selfcompact) | own repository | **[Self-compaction with a note to self](https://github.com/DgxSparkLabs/claude-selfcompact)**<br>Let the agent choose when to forget | The agent compacts its own context and wakes itself with a note. |

## License

MIT. See [LICENSE](LICENSE).
