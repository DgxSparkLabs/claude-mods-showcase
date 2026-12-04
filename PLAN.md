# Claude Code mods showcase: plan

Status: 29 of 30 demos are built, each with a mod, a recording and a README (28 to 30 are awareness demos with detection and defence). Demo 24 (desktop look and sound) is described only. A1 is published in its own repository, claude-selfcompact. The sections below are the original plan. Section 4 shows the real layout.
Source of truth for the API: the plugin-authoring skill that ships with Claude Code (reference.md, look.md, examples/) and the type file `claude-code.d.ts` beside it. Checked against Claude Code 2.1.333 (skill) and 2.1.336 (installed CLI). The API is early access and changes between releases, so every README names the version it was recorded on.

## Goal

A public repository. Each numbered folder is one workspace with one mod that shows one thing mods can do. Each folder has an animated SVG recording and a README that is the narration of that recording: what to look at, what to expect, what is unique, and what plain Claude Code cannot do without a mod. After the features come a few advanced showcases that combine features. A reader, human or agent, should finish the top README knowing the full extent of mods and with enough to build their own.

## What a mod is (for the top README)

A mod is a plugin folder with `.claude-plugin/plugin.json` and `hooks/hooks.json`, which names one TypeScript or JavaScript module that exports `register(on, options)`. `on(event, matcher?, hook)` adds a hook. Every hook has the shape `($, e, next)`: `$` is the engine interface, `e` the event, `next(e)` passes on to the other mods and then the engine. A hook can watch (call `next(e)` and return it), change (call `next` with a changed `e`, or change what it returns), or replace (return its own answer without `next`). Load one with `claude --plugin-dir <folder>`; check it with `claude plugin validate <folder>`.

Plain settings hooks (shell commands on PreToolUse, Stop and others) still exist. Mods differ in three ways: they run in the session's own process with state, they can draw UI, and they can call the engine ([`$.model`](docs/DOLLAR_REFERENCE.md#noun-model), [`$.agent`](docs/DOLLAR_REFERENCE.md#noun-agent), [`$.session`](docs/DOLLAR_REFERENCE.md#noun-session), [`$.prompt`](docs/DOLLAR_REFERENCE.md#noun-prompt), [`$.tool`](docs/DOLLAR_REFERENCE.md#noun-tool), [`$.command`](docs/DOLLAR_REFERENCE.md#noun-command), [`$.ui`](docs/DOLLAR_REFERENCE.md#noun-ui)).

## 1. Feature inventory

Raw material from the type file: 64 events (35 of them classic hook events), 24 nouns on `$` (plugin, ui, theme, model, audio, mcp, session, turn, prompt, tool, command, config, telemetry, agent, fs, store, state, clock, http, process, settings, env, vcs, wasm), 117 methods, 30 screen spots (render sites in `RenderComponent`) and 14 building blocks (numbers from Claude Code 2.1.336, see [docs/ALL_INTERFACES.md](docs/ALL_INTERFACES.md)). Grouped into 25 features a person would recognise.

Surface key: T = terminal, D = desktop app, M = mobile, V = VS Code. Recording key: yes = a tmux recording shows it; part = shows with a note; no = needs another medium.

| # | Feature | What it is (one line) | API | Surface | Recording |
|---|---|---|---|---|---|
| 01 | Tool call: rewrite, wrap, answer in place | Change a tool's input, read its result after it ran, or return a result without running it | [`tool.call`](docs/DOLLAR_REFERENCE.md#ref-tool-call), [`tool.run`](docs/DOLLAR_REFERENCE.md#ref-tool-run), [`$.ui.notice`](docs/DOLLAR_REFERENCE.md#ref-dollar-ui-notice), [`$.tool.call`](docs/DOLLAR_REFERENCE.md#ref-dollar-tool-call) | T D M V | yes |
| 02 | Permission verdicts | Decide allow / ask / deny from live state, not static rules | [`tool.check`](docs/DOLLAR_REFERENCE.md#ref-tool-check), [`tool.judge`](docs/DOLLAR_REFERENCE.md#ref-tool-judge), [`$.tool.check`](docs/DOLLAR_REFERENCE.md#ref-dollar-tool-check), [`Ask`](docs/DOLLAR_REFERENCE.md#ref-ask) render site | T D | yes |
| 03 | Prompt intake | Hold, question, rewrite or refuse the person's prompt before the turn | [`prompt.submit`](docs/DOLLAR_REFERENCE.md#ref-prompt-submit), [`$.ui.ask`](docs/DOLLAR_REFERENCE.md#ref-dollar-ui-ask), [`$.prompt.media`](docs/DOLLAR_REFERENCE.md#ref-dollar-prompt-media) | all | yes |
| 04 | Turns from outside | The mod starts a turn on its own, from a file, a timer or another session | [`$.prompt.submit`](docs/DOLLAR_REFERENCE.md#ref-dollar-prompt-submit), [`$.clock.every`](docs/DOLLAR_REFERENCE.md#ref-dollar-clock-every), [`session.receive`](docs/DOLLAR_REFERENCE.md#ref-session-receive), [`session.send`](docs/DOLLAR_REFERENCE.md#ref-session-send), [`$.session.send`](docs/DOLLAR_REFERENCE.md#ref-dollar-session-send) | all | yes (two panes for sessions) |
| 05 | The prompt box | Paint the draft, add typeahead rows, fill or suggest the next prompt | [`prompt.edit`](docs/DOLLAR_REFERENCE.md#ref-prompt-edit), [`prompt.change`](docs/DOLLAR_REFERENCE.md#ref-prompt-change), [`$.prompt.paint`](docs/DOLLAR_REFERENCE.md#ref-dollar-prompt-paint), [`prompt.autocomplete`](docs/DOLLAR_REFERENCE.md#ref-prompt-autocomplete), [`$.prompt.fill`](docs/DOLLAR_REFERENCE.md#ref-dollar-prompt-fill), [`$.prompt.suggest`](docs/DOLLAR_REFERENCE.md#ref-dollar-prompt-suggest), [`prompt.fill`](docs/DOLLAR_REFERENCE.md#ref-prompt-fill), [`prompt.suggest`](docs/DOLLAR_REFERENCE.md#ref-prompt-suggest), [`$.prompt.read`](docs/DOLLAR_REFERENCE.md#ref-dollar-prompt-read) | T (paint), all | yes |
| 06 | The engine's own words | Read and change the system prompt, its sections, the first-message context, skill text and commit/PR trailers | [`prompt.compose`](docs/DOLLAR_REFERENCE.md#ref-prompt-compose), [`prompt.section`](docs/DOLLAR_REFERENCE.md#ref-prompt-section), [`prompt.context`](docs/DOLLAR_REFERENCE.md#ref-prompt-context), [`$.prompt.compose`](docs/DOLLAR_REFERENCE.md#ref-dollar-prompt-compose), [`skill.prompt`](docs/DOLLAR_REFERENCE.md#ref-skill-prompt), [`attribution.text`](docs/DOLLAR_REFERENCE.md#ref-attribution-text) | all | yes |
| 07 | @-mentions and reminders | Redirect, enrich or refuse what `@path` reads; rewrite or drop the reminders the engine injects | [`prompt.mention`](docs/DOLLAR_REFERENCE.md#ref-prompt-mention), [`prompt.attachment`](docs/DOLLAR_REFERENCE.md#ref-prompt-attachment) | all | yes |
| 08 | Custom tools | Give the model new tools that run inside the session, with live descriptions | [`$.tool.register`](docs/DOLLAR_REFERENCE.md#ref-dollar-tool-register), [`tool.describe`](docs/DOLLAR_REFERENCE.md#ref-tool-describe), [`tool.offer`](docs/DOLLAR_REFERENCE.md#ref-tool-offer), [`$.tool.list`](docs/DOLLAR_REFERENCE.md#ref-dollar-tool-list) | all | yes |
| 09 | Slash commands and settings rows | Register `/commands` at run time, restyle their menu row, add and guard `/config` rows | [`$.command.register`](docs/DOLLAR_REFERENCE.md#ref-dollar-command-register), [`command.run`](docs/DOLLAR_REFERENCE.md#ref-command-run), [`command.describe`](docs/DOLLAR_REFERENCE.md#ref-command-describe), [`CommandRow`](docs/DOLLAR_REFERENCE.md#ref-commandrow), [`CommandOutput`](docs/DOLLAR_REFERENCE.md#ref-commandoutput), `userConfig`, [`config.describe`](docs/DOLLAR_REFERENCE.md#ref-config-describe), [`config.set`](docs/DOLLAR_REFERENCE.md#ref-config-set), [`$.config.set`](docs/DOLLAR_REFERENCE.md#ref-dollar-config-set) | T D | yes |
| 10 | Panes | A framed, keyboard-driven panel beside the chat with buttons, inputs, selects | `$.ui.open/close/panes`, [`Pane`](docs/DOLLAR_REFERENCE.md#ref-pane), [`Button`](docs/DOLLAR_REFERENCE.md#ref-button), [`Input`](docs/DOLLAR_REFERENCE.md#ref-input), [`Select`](docs/DOLLAR_REFERENCE.md#ref-select), `ui.press/input/select/key/focus/scroll` | T D | yes (fullscreen docks it) |
| 11 | The band and the cell beside the prompt | One live row per mod above the prompt; a small cell to its right | [`AbovePrompt`](docs/DOLLAR_REFERENCE.md#ref-aboveprompt), [`AbovePromptList`](docs/DOLLAR_REFERENCE.md#ref-abovepromptlist), [`BesidePrompt`](docs/DOLLAR_REFERENCE.md#ref-besideprompt), [`BesidePromptList`](docs/DOLLAR_REFERENCE.md#ref-besidepromptlist) | T D | yes |
| 12 | Redraw the transcript | Draw tool rows, results, code blocks and messages as other trees | [`ToolUse`](docs/DOLLAR_REFERENCE.md#ref-tooluse), [`ToolResult`](docs/DOLLAR_REFERENCE.md#ref-toolresult), [`ToolGroup`](docs/DOLLAR_REFERENCE.md#ref-toolgroup), [`ToolProgress`](docs/DOLLAR_REFERENCE.md#ref-toolprogress), [`CodeBlock`](docs/DOLLAR_REFERENCE.md#ref-codeblock), [`AssistantMessage`](docs/DOLLAR_REFERENCE.md#ref-assistantmessage), [`UserMessage`](docs/DOLLAR_REFERENCE.md#ref-usermessage) | T D M V | yes |
| 13 | The chrome | Spinner words, turn duration, welcome header, placeholder, prompt hint, tips, hide upsell toasts | [`Spinner`](docs/DOLLAR_REFERENCE.md#ref-spinner), [`TurnDuration`](docs/DOLLAR_REFERENCE.md#ref-turnduration), [`Welcome`](docs/DOLLAR_REFERENCE.md#ref-welcome), [`Placeholder`](docs/DOLLAR_REFERENCE.md#ref-placeholder), [`PromptHint`](docs/DOLLAR_REFERENCE.md#ref-prompthint), [`SessionMode`](docs/DOLLAR_REFERENCE.md#ref-sessionmode), [`InfoNotice`](docs/DOLLAR_REFERENCE.md#ref-infonotice), [`ui.tip`](docs/DOLLAR_REFERENCE.md#ref-ui-tip), [`ui.offer`](docs/DOLLAR_REFERENCE.md#ref-ui-offer) | T (most) | yes |
| 14 | Telling the person | Status line, pinned status, toasts, OS notifications, dialog notices, log lines, driven by what the session waits on | [`StatusLine`](docs/DOLLAR_REFERENCE.md#ref-statusline), [`$.ui.status`](docs/DOLLAR_REFERENCE.md#ref-dollar-ui-status), [`$.ui.toast`](docs/DOLLAR_REFERENCE.md#ref-dollar-ui-toast), [`$.ui.notify`](docs/DOLLAR_REFERENCE.md#ref-dollar-ui-notify), [`$.ui.cancelNotify`](docs/DOLLAR_REFERENCE.md#ref-dollar-ui-cancelnotify), [`$.ui.log`](docs/DOLLAR_REFERENCE.md#ref-dollar-ui-log), [`session.state`](docs/DOLLAR_REFERENCE.md#ref-session-state), [`session.measure`](docs/DOLLAR_REFERENCE.md#ref-session-measure), [`$.session.usage`](docs/DOLLAR_REFERENCE.md#ref-dollar-session-usage) | all | part (OS notification: show a still of the desktop notification) |
| 15 | Pixels in a terminal | Cell graphics, pictures, a layer under the interface, client modules with their own timers | [`Raster`](docs/DOLLAR_REFERENCE.md#ref-raster), [`$.ui.blit`](docs/DOLLAR_REFERENCE.md#ref-dollar-ui-blit), [`Image`](docs/DOLLAR_REFERENCE.md#ref-image), [`Underlay`](docs/DOLLAR_REFERENCE.md#ref-underlay), [`UnderlayList`](docs/DOLLAR_REFERENCE.md#ref-underlaylist), [`Client`](docs/DOLLAR_REFERENCE.md#ref-client), [`ui.message`](docs/DOLLAR_REFERENCE.md#ref-ui-message), [`ui.fault`](docs/DOLLAR_REFERENCE.md#ref-ui-fault) | T (Image: kitty/iTerm2) | part (Raster/Underlay yes; Image: kitty protocol is not in the SVG, show `alt` or a PNG still) |
| 16 | Rows of your own in the transcript | Named rows that the model may read, drawn by your hook, kept on resume | [`$.session.append`](docs/DOLLAR_REFERENCE.md#ref-dollar-session-append) with `name`/`data`, [`$.ui.place`](docs/DOLLAR_REFERENCE.md#ref-dollar-ui-place), [`Placed`](docs/DOLLAR_REFERENCE.md#ref-placed), state `lasts: "transcript"` | T D | yes |
| 17 | Rewrite what is stored | Every row the conversation keeps passes your hook before it is stored and sent | [`session.append`](docs/DOLLAR_REFERENCE.md#ref-session-append) | all | yes (plus a grep of the transcript file) |
| 18 | Memory: state and store, timers | Values that survive a hot reload, values that survive sessions, timers | [`$.state`](docs/DOLLAR_REFERENCE.md#noun-state), [`$.store`](docs/DOLLAR_REFERENCE.md#noun-store), `$.clock.now/sleep/after/every` | all | yes |
| 19 | The model, called by the mod | One-off completions, streams, cache-sharing forks of the session, classifiers | [`$.model.complete`](docs/DOLLAR_REFERENCE.md#ref-dollar-model-complete), [`$.model.stream`](docs/DOLLAR_REFERENCE.md#ref-dollar-model-stream), [`$.model.fork`](docs/DOLLAR_REFERENCE.md#ref-dollar-model-fork), [`$.model.classify`](docs/DOLLAR_REFERENCE.md#ref-dollar-model-classify) | all | yes |
| 20 | Subagents | Define agent types, spawn agents yourself, steer spawns, review reports | `$.agent.register/spawn/call/list/limits`, [`agent.spawn`](docs/DOLLAR_REFERENCE.md#ref-agent-spawn), [`agent.report`](docs/DOLLAR_REFERENCE.md#ref-agent-report), [`agent.offer`](docs/DOLLAR_REFERENCE.md#ref-agent-offer), [`AgentRow`](docs/DOLLAR_REFERENCE.md#ref-agentrow), [`$.ui.view`](docs/DOLLAR_REFERENCE.md#ref-dollar-ui-view) | all | yes |
| 21 | Compaction and the conversation | Decide what a compaction keeps; compact, resume, branch or rewind from code | [`session.compact`](docs/DOLLAR_REFERENCE.md#ref-session-compact), [`$.session.compact`](docs/DOLLAR_REFERENCE.md#ref-dollar-session-compact), [`session.load`](docs/DOLLAR_REFERENCE.md#ref-session-load), [`$.session.load`](docs/DOLLAR_REFERENCE.md#ref-dollar-session-load), [`$.session.messages`](docs/DOLLAR_REFERENCE.md#ref-dollar-session-messages) | all | yes |
| 22 | The model request itself | See and answer each model request of a turn; start, step, end, abort turns | [`turn.start`](docs/DOLLAR_REFERENCE.md#ref-turn-start), [`turn.step`](docs/DOLLAR_REFERENCE.md#ref-turn-step), [`turn.complete`](docs/DOLLAR_REFERENCE.md#ref-turn-complete), [`$.turn.abort`](docs/DOLLAR_REFERENCE.md#ref-dollar-turn-abort), [`session.stop`](docs/DOLLAR_REFERENCE.md#ref-session-stop) | all | yes |
| 23 | The host: files, processes, network, WebAssembly | Compute and act without the model and without tokens | [`$.fs`](docs/DOLLAR_REFERENCE.md#noun-fs), `$.process.run/spawn`, `$.http.fetch/stream`, `$.mcp.call/connect`, [`$.wasm.compile`](docs/DOLLAR_REFERENCE.md#ref-dollar-wasm-compile), [`$.env`](docs/DOLLAR_REFERENCE.md#noun-env), [`$.settings.read`](docs/DOLLAR_REFERENCE.md#ref-dollar-settings-read) | T (process is CLI only) | yes |
| 24 | Look and sound (desktop and mobile) | A whole color theme, a moving backdrop, a GPU shader that answers the pointer, ambient sound, a right-click menu | `$.theme.set/clear`, [`Backdrop`](docs/DOLLAR_REFERENCE.md#ref-backdrop), [`Shader`](docs/DOLLAR_REFERENCE.md#ref-shader), [`Svg`](docs/DOLLAR_REFERENCE.md#ref-svg), [`ui.pointer`](docs/DOLLAR_REFERENCE.md#ref-ui-pointer), [`ContextMenu`](docs/DOLLAR_REFERENCE.md#ref-contextmenu), `$.audio.play/speak` | D M (audio.speak also T) | no: screen video of the desktop app (MP4 or GIF) plus a still; sound needs an MP4 with audio |
| 25 | Version control, any system | Isolated working copies for agents in folders that are not Git; custom diff and status | `vcs.detect/diff/isolate/list/status/release`, `$.vcs.*` | all | yes |

Left out of the feature list, used in advanced showcases: [`engine.create`](docs/DOLLAR_REFERENCE.md#ref-engine-create) and [`plugin.register`](docs/DOLLAR_REFERENCE.md#ref-plugin-register) (a mod that adds or withholds `$` nouns for other mods), `telemetry.log/mark` (no visible effect worth a recording; one paragraph in the top README), `session.attach/detach` (remote surfaces), `$.session.authorize/identity` (credentials; not shown in public recordings), `ui.selection`, [`$.ui.copy`](docs/DOLLAR_REFERENCE.md#ref-dollar-ui-copy).

## 2. Demo concepts

Rule used (anti-default): for each feature, the first idea is named, then avoided. Each concept has a reason that comes from what the feature does and nothing else can. Every demo runs unattended: a driver types into tmux, waits for screen text, and a cheap model (Haiku) answers. Where the model's answer is not needed for the point, the demo does not depend on its wording.

Each entry: concept, the obvious idea avoided, why this one, scripted turns, plain vs mod.

### 01 Tool call: "The understudy"
- Avoided: "block `rm -rf`" (every hooks tutorial).
- Concept: the model asks to delete a file. The mod answers in place of the tool: it moves the file to `.understudy/` and returns a success result, and the dialog line says "caught by understudy". Next, the model runs `ls`; the mod rewrites the command to `ls -la` before it runs, and after `next(e)` it appends a footer to the result ("3 files hidden by .gitignore").
- Why: shows the three powers in one take: answer without running, change the input, read the result after it ran.
- Turns: (1) "Delete notes/old.md." (2) "List the files here." (3) driver runs `ls .understudy` in a second pane.
- Plain vs mod: plain hooks can block or change input from a shell script; a mod can also answer with a result of its own and see the real result before the model does.

### 02 Permission verdicts: "Edit allowance"
- Avoided: a longer allow list.
- Concept: the session starts with an allowance of 40 changed lines. Each Edit spends lines; the band shows what is left as a bar. While there is allowance, [`tool.check`](docs/DOLLAR_REFERENCE.md#ref-tool-check) answers allow; when it runs out, it answers ask, and the [`Ask`](docs/DOLLAR_REFERENCE.md#ref-ask) site draws a line above the engine's prompt: "allowance spent: 43 of 40 lines".
- Why: a verdict can depend on live state of the session, which static rules cannot hold.
- Turns: (1) "Add docstrings to every function in util.py." (2) "Now add type hints too." (second turn hits the allowance; driver presses 1 to allow once).
- Plain vs mod: plain rules match tool names and patterns; a mod decides from anything it counts.

### 03 Prompt intake: "Ask before guessing"
- Avoided: "add context to every prompt".
- Concept: a prompt with a vague verb ("make it better", "clean this up") is held at [`prompt.submit`](docs/DOLLAR_REFERENCE.md#ref-prompt-submit). The mod opens the engine's own question dialog: "Better how? Faster / Shorter / Safer / Other". The pick is written into the prompt, and the turn starts with the rewritten prompt, visible in the transcript.
- Why: the hook sits between Enter and the turn; it can talk to the person before the model spends a token.
- Turns: (1) "make parse.py better" (driver picks "Faster") (2) "add a test for parse.py" (passes through untouched).
- Plain vs mod: a UserPromptSubmit hook can block or add context; it cannot ask the person a question and rewrite the prompt with the answer.

### 04 Turns from outside: "Drop box"
- Avoided: a cron job that pings the model.
- Concept: a folder `inbox/` is watched every 2 s. The driver copies a stack trace file into it from a second pane. With nobody typing, the mod submits a turn: "A file arrived in inbox: crash-0412.txt. Find the cause." Then a second Claude session in a split pane sends "run the tests" through [`$.session.send`](docs/DOLLAR_REFERENCE.md#ref-dollar-session-send); the first one receives it at [`session.receive`](docs/DOLLAR_REFERENCE.md#ref-session-receive) and labels it "from: session B".
- Why: the session reacts to the world, not only to the keyboard.
- Turns: none typed in pane A. Pane B: driver types "/send A run the tests" (a command the mod registers).
- Plain vs mod: plain Claude Code waits for a typed prompt; a mod can start a turn from any event.
- Note: needs two sessions in one tmux window; recorded at 200x50 split in two.

### 05 The prompt box: "The draft that knows your repo"
- Avoided: file-name autocomplete (already built in).
- Concept: while the driver types slowly, anything that looks like a key or token is painted red with "this looks like a secret" before Enter. Typing `#` opens typeahead rows of the open TODO comments in the repo, with file and line. After each turn, the dim suggestion (Tab to take) is the next step the mod reads from the TODO list.
- Why: decorations, typeahead and suggestions act on the draft before it is a prompt.
- Turns: driver types "use key sk-test-0000AAAA to..." slowly, deletes it, types "fix #", picks row 2, Enter; after the turn presses Tab.
- Plain vs mod: plain box has history and file completion; a mod paints, completes from any source and proposes the next prompt.
- Note: the fake key is an obvious placeholder; console2svg masking stays on.

### 06 The engine's own words: "System prompt X-ray"
- Avoided: "add a persona".
- Concept: `/xray` opens a pane that lists each system prompt section with its id and size as a bar. Pressing a section shows its text. One section is then replaced at [`prompt.section`](docs/DOLLAR_REFERENCE.md#ref-prompt-section) (a short rule: "answer in at most 2 sentences"), and the next thread obeys it. A commit made in the demo gets a trailer from [`attribution.text`](docs/DOLLAR_REFERENCE.md#ref-attribution-text) that lists the tools the session used.
- Why: the system prompt is invisible by default; this makes it visible and editable, and shows that a change waits for a new thread (the cache rule).
- Turns: (1) "/xray" (driver presses down, Enter, Esc) (2) "/clear" (3) "explain git rebase" (short answer) (4) "commit README.md" then driver shows `git log -1`.
- Plain vs mod: plain can append to the system prompt; a mod reads and rewrites each section and the texts the engine writes for the model.

### 07 @-mentions: "@ means what it means"
- Avoided: `@url`.
- Concept: `@app.sqlite` would read binary. The mod redirects it to a schema dump it makes with `sqlite3 .schema`. `@logo.png` gets a context line with size and colors. `@.env` is refused with "a secret". The todo reminder the engine injects is rewritten to one line.
- Why: the hook runs before the engine reads the path, so it decides what the file means.
- Turns: (1) "what tables are in @app.sqlite?" (2) "what is in @.env?" (refused) .
- Plain vs mod: plain reads the bytes; a mod chooses what is read.

### 08 Custom tools: "A mirror for the model"
- Avoided: a weather tool.
- Concept: two tools the model cannot have without a mod, because they read the session itself: `my_context()` returns how full the context window is, and `my_cost()` returns the cost so far. The tool description updates live with the current fill. Asked "can you read all of /docs at once?", the model checks the mirror and decides to read it in parts.
- Why: a tool registered by a mod runs inside the session and can see what the model cannot.
- Turns: (1) "How full is your context? Use your tools." (2) "Can you read all files in docs/ at once without trouble? Check first."
- Plain vs mod: plain gets new tools only from an MCP server outside the session; a mod's tool reads the session state.

### 09 Slash commands and settings: "Your Makefile, as commands"
- Avoided: `/hello`.
- Concept: on start, the mod reads `Makefile` targets and registers `/make:test`, `/make:lint`, `/make:build`. Their rows in the menu get a colored badge. Running one calls [`$.process.run`](docs/DOLLAR_REFERENCE.md#ref-dollar-process-run) and prints the output as a command output: no model turn, no tokens. A `/config` row "Run make in quiet mode" changes the output live; [`config.set`](docs/DOLLAR_REFERENCE.md#ref-config-set) refuses to turn it off while a build runs.
- Why: commands that come from the repo, run at zero tokens, with settings in the same menu as the engine's.
- Turns: (1) types "/make" and pauses so the menu shows (2) "/make:test" (3) "/config" toggle row (4) "/make:test" again.
- Plain vs mod: plain commands are Markdown prompts that the model runs; a mod's command is code.

### 10 Panes: "Keep or revert, per file"
- Avoided: a to-do pane.
- Concept: after each turn a pane lists the files the model changed, each with Keep and Revert buttons and a one-line diff count. Revert puts the file back from a copy the mod saved at [`tool.call`](docs/DOLLAR_REFERENCE.md#ref-tool-call). The pane is driven by keys only.
- Why: an interactive panel that the model's own turn fills, with actions the person takes after.
- Turns: (1) "Rename the function load to read_config in all files." (2) driver: ctrl+x tab, down, `r`, `r`, Esc (3) `git diff --stat` in pane B.
- Plain vs mod: plain has `/rewind` for the whole turn; a mod gives per-file control in a panel.

### 11 The band: "Footprints"
- Avoided: a progress bar.
- Concept: during a turn the band shows each file the model touches as a chip: grey for read, amber for write, red for a failed command, in order. The cell beside the prompt shows the turn's cost as a number that grows.
- Why: the band is the one place that is always in sight during a long turn.
- Turns: (1) "Find where the config is loaded and add a default for port." 
- Plain vs mod: plain shows tool rows that scroll away; a mod keeps a summary in sight.

### 12 Redraw the transcript: "Test output, as a grid"
- Avoided: syntax colors.
- Concept: when Bash runs the test suite, the result row is drawn as one Raster line: a green or red cell per test, then the names of only the failed ones. A [`CodeBlock`](docs/DOLLAR_REFERENCE.md#ref-codeblock) with a shell command gets a Run button.
- Why: a row can be a different tree, not a recolored one; 200 lines of pytest become one line you read at a glance.
- Turns: (1) "Run the tests." (2) "Fix the failing test and run them again." 
- Plain vs mod: plain prints the output text; a mod draws it.

### 13 The chrome: "Honest chrome"
- Avoided: funny spinner words.
- Concept: the spinner word says what the turn is doing now ("reading parse.py", "running pytest"). Turn duration shows tokens per second. The welcome header is replaced with three repo facts (branch, open TODOs, last test result). The placeholder shows the last question the model asked that got no answer. Upsell toasts are declined.
- Why: every bit of chrome can show real state.
- Turns: (1) "Read parse.py and run its tests." (2) idle for 3 s so the placeholder shows.
- Plain vs mod: plain chrome is fixed; a mod writes it.

### 14 Telling the person: "What are you waiting on?"
- Avoided: a status line with branch and model.
- Concept: the status line says what the session waits on and for how long ("waiting on you: permission for Bash, 0:42"), from [`session.state`](docs/DOLLAR_REFERENCE.md#ref-session-state). After 30 s of waiting it raises an OS notification, and takes it back with `cancelNotify` when the person answers. A toast appears when context use crosses a level from [`session.measure`](docs/DOLLAR_REFERENCE.md#ref-session-measure).
- Why: the session knows when it is blocked on the person; this tells them where they are.
- Turns: (1) "Run make deploy-dry." (permission prompt; driver waits 35 s, then presses 1).
- Plain vs mod: plain status line is a shell command that runs on a timer; a mod reacts to session state at once and uses every channel.
- Recording: status and toast are in the SVG; the OS notification is shown as a still image next to it.

### 15 Pixels: "The commit history, alive"
- Avoided: a logo.
- Concept: the Underlay draws Conway's Life behind the transcript, seeded from the repo's commit graph (one cell per commit, author hash for color). It shows only on blank cells, so text always wins. A Raster in the band draws commits per day for the last 60 days, and [`$.ui.blit`](docs/DOLLAR_REFERENCE.md#ref-dollar-ui-blit) repaints it without a render pass.
- Why: shows layering under the interface and fast cell graphics in a plain terminal.
- Turns: (1) any short question, so text moves over the layer.
- Plain vs mod: plain draws text only; a mod draws pixels in cells.
- Note: the Underlay needs the fullscreen layout. Not checked in tmux plus console2svg yet: batch 1 checks it first.

### 16 Rows of your own: "Recap cards"
- Avoided: a summary at the end of the session.
- Concept: after each turn the mod asks a cheap model for a one-line recap and appends a named row `recap.card` drawn as a framed card with the files changed. The row is a notice (the model does not read it). `/resume` brings the cards back.
- Why: rows a mod adds are part of the transcript and survive a resume.
- Turns: (1) "Add a --verbose flag to cli.py." (2) "Document it in README." (3) driver quits and runs `claude --resume` on the same id.
- Plain vs mod: plain transcript rows come only from the engine.

### 17 Rewrite what is stored: "The secret never lands"
- Avoided: a warning after the leak.
- Concept: the model runs `cat .env`. Every token-like string is masked at [`session.append`](docs/DOLLAR_REFERENCE.md#ref-session-append) before the row is stored or sent. The driver then greps the session's transcript file in pane B: no match.
- Why: the hook is the store itself; nothing reaches the model or the disk unmasked.
- Turns: (1) "Show me the contents of .env." (2) pane B: grep for the fake key in the transcript file, count 0.
- Plain vs mod: plain stores what the tool printed.

### 18 Memory: "Survives a reload, survives a restart"
- Avoided: a counter.
- Concept: the band shows two numbers: "this session" (from [`$.state`](docs/DOLLAR_REFERENCE.md#noun-state)) and "all sessions" (from [`$.store`](docs/DOLLAR_REFERENCE.md#noun-store)), both counting tool calls. The driver edits the mod's color in its source file; the mod hot reloads, the color changes, and both numbers stay. Then the driver quits and starts a new session: "this session" starts at 0, "all sessions" goes on.
- Why: the difference between the two memories is the main thing new mod authors get wrong.
- Turns: (1) "List files." (2) driver edits `hooks/register.ts` color with sed (3) "List files again." (4) quit, new session, (5) "List files."
- Plain vs mod: plain hooks keep nothing unless they write files themselves.

### 19 The model, called by the mod: "Aside"
- Avoided: "summarize with an LLM".
- Concept: `/aside why did you pick that library?` asks a fork of the session's own transcript (prompt cache reused) and shows the answer in a pane. The main conversation does not get the question or the answer. A classifier sorts each prompt into "question" or "change" and shows it in the band.
- Why: fork shares the cache and leaves no trace; this is a side channel the model's own history does not see.
- Turns: (1) "Add input validation to cli.py." (2) "/aside why did you validate it that way?" (3) "Now add a test." then driver scrolls to show no aside in the transcript.
- Plain vs mod: plain has only the main conversation; anything you ask lands in it.

### 20 Subagents: "A second pair of eyes, spawned by the mod"
- Avoided: "a reviewer agent the model can call".
- Concept: the mod registers an agent type `eyes:review`. After any turn that edited code, the mod (not the model) spawns it on the diff. The agent row shows in the list; [`agent.report`](docs/DOLLAR_REFERENCE.md#ref-agent-report) adds a verdict badge before the report reaches the main thread. [`agent.spawn`](docs/DOLLAR_REFERENCE.md#ref-agent-spawn) forces every subagent of the session onto Haiku.
- Why: the mod decides when agents run and what reaches the parent.
- Turns: (1) "Add retry logic to fetch.py." (2) wait for the review row (3) "What did the review say?"
- Plain vs mod: plain agents run only when the model calls the Agent tool.

### 21 Compaction: "Pin what survives"
- Avoided: a better summary prompt.
- Concept: `/pin` marks the last answer. At compaction, [`session.compact`](docs/DOLLAR_REFERENCE.md#ref-session-compact) keeps pinned messages word for word next to the summary. After `/compact`, the driver asks for the pinned text and the model quotes it exactly.
- Why: the hook resolves the messages the compaction keeps.
- Turns: (1) "Write a 5-step deploy checklist." (2) "/pin" (3) two filler turns (4) "/compact" (5) "Repeat the deploy checklist word for word."
- Plain vs mod: plain compaction keeps only its summary.

### 22 The model request: "Record once, replay free"
- Avoided: logging requests.
- Concept: in record mode, [`turn.step`](docs/DOLLAR_REFERENCE.md#ref-turn-step) stores each model response by a hash of the request. In replay mode it returns the stored response and calls no model: the same session runs again with zero tokens, the same words and the same tool calls. The band shows "replay: 0 tokens".
- Why: shows that a mod can stand in for the model itself; it also makes these demos repeatable.
- Turns: (1) record: "Create hello.py that prints hi and run it." (2) driver resets the repo and starts again with `REPLAY=1`, same prompt.
- Plain vs mod: plain always calls the model.

### 23 The host: "/qr"
- Avoided: "call a REST API".
- Concept: `/qr` reads the repo's remote URL with [`$.process.run`](docs/DOLLAR_REFERENCE.md#ref-dollar-process-run), encodes it into a QR code in WebAssembly, and draws it as a Raster you can scan from the screen. No model call.
- Why: real computation in the mod, drawn in cells, at zero tokens.
- Turns: (1) "/qr" (2) "/qr https://example.org/docs".
- Plain vs mod: plain needs the model to call a shell tool and prints text.

### 24 Look and sound: "The backdrop is the test result"
- Avoided: a neon theme.
- Concept: the desktop window gets a full theme. Its backdrop is a slow SVG scene that is calm while the last test run passed and shows cracks spreading when it failed; a click on the backdrop ([`ui.pointer`](docs/DOLLAR_REFERENCE.md#ref-ui-pointer)) shows the failed test names. A right-click menu on a file path in the transcript adds "Run tests for this file". A soft ambient sound changes key when tests fail.
- Why: a look can carry state; the person sees the build state in the corner of the eye.
- Turns: same as 12, in the desktop app.
- Recording: a screen video of the desktop app (MP4 with sound, plus a GIF without), and a still. The terminal shows `isDrawn: false` in the status line, which the README explains.

### 25 Version control: "Isolation without Git"
- Avoided: Git worktrees (built in).
- Concept: in a folder that is not a Git repository, the model starts two subagents with `isolation: "worktree"`. [`vcs.isolate`](docs/DOLLAR_REFERENCE.md#ref-vcs-isolate) makes plain copy folders, [`vcs.status`](docs/DOLLAR_REFERENCE.md#ref-vcs-status) reports what changed in each, and [`vcs.release`](docs/DOLLAR_REFERENCE.md#ref-vcs-release) removes the clean one and keeps the changed one.
- Why: isolation for agents in any folder: a design folder, a data folder, another version control system.
- Turns: (1) "Use two subagents in isolated copies: one adds a header to a.txt, one only reads b.txt." (2) driver lists copies in pane B.
- Plain vs mod: plain isolation needs Git.

## 3. Advanced showcases

### A1 selfcompact: the agent decides when to compact
The agent gets hints as its context fills, a `self_compact` tool to call with a note to itself (goal, done, next step, risks), and a compaction that starts at the next idle moment, never during a turn and never over a message you type. Right after, the agent gets one wake turn that repeats its own note, so it continues where it was. Combines: custom tools (08), compaction from code (21), turns started by the mod (04), timers and state (18), status and notices (14). The bench that tested it (40 of 40 runs) is the recording source. Taken from the existing published plugin, with its README and bench scenario.

### A2 Flight recorder
Every session is recorded: [`turn.step`](docs/DOLLAR_REFERENCE.md#ref-turn-step) stores each request and response, [`session.append`](docs/DOLLAR_REFERENCE.md#ref-session-append) stores each row, and a pane plays the session back step by step with the band showing tokens and cost per step. Replay mode reruns a session with zero tokens to test a mod change against a real past session. Combines 22, 17, 10, 11. Pitch: a way to test agents the way you test code.

### A3 Two keys for risky actions
Commands that match a risk list (deploy, push, delete, migrate) are held at [`tool.check`](docs/DOLLAR_REFERENCE.md#ref-tool-check). The mod spawns a reviewer agent on the command and the last diff; the pane shows the reviewer's case and the person's Approve / Refuse buttons. Only both yes lets it run. Every decision is a named row in the transcript. Combines 02, 20, 10, 16.

### A4 A room of sessions
Three sessions in three panes share one board: each session's band shows what the others are doing ([`session.send`](docs/DOLLAR_REFERENCE.md#ref-session-send) / [`session.receive`](docs/DOLLAR_REFERENCE.md#ref-session-receive)), a mod-started turn hands a task to the idle one, and the panes show who holds which file. Combines 04, 11, 18, 25. Pitch: coordination without a server.

### A5 A policy mod for other mods
A mod that hooks [`engine.create`](docs/DOLLAR_REFERENCE.md#ref-engine-create) and [`plugin.register`](docs/DOLLAR_REFERENCE.md#ref-plugin-register) to withhold `$` nouns (network, process) from the other mods loaded with it, with a pane listing what each mod asked for and what it got. Combines [`engine.create`](docs/DOLLAR_REFERENCE.md#ref-engine-create), 09, 10. Pitch: sandboxing mods by a mod.

Pick for the first build after the features: A1 (exists), A2 (it also makes our own recordings repeatable), A3. A4 and A5 after.

## 4. Repository layout

This is the real layout. The original plan listed more files (marketplace.json, drive.py, record.sh, check_public.py, advanced/); they were not built.

```
README.md                  intro, how mods work, glossary, demos table
PLAN.md                    this plan
LICENSE                    MIT
runner/
  record.py                scripted tmux session to the animated SVG
  pipe.py                  helper for the recorder
tools/
  check_demos.py           checks each demo folder is complete
  coverage.py              checks the map against the type file
  crosslink.py             links names to the reference
  extract_api.py           reads the API from the type file
  gen_map.py               draws the capability map
  gen_reference.py         writes docs/DOLLAR_REFERENCE.md
  gen_theory.py            draws the how-mods-work picture
  gallery_stills.py        makes the gallery pictures
docs/
  ALL_INTERFACES.md        every event, noun, method, screen spot, building block
  DOLLAR_REFERENCE.md      the `$` reference
  capability-map.svg, how-mods-work.svg
  capabilities.json, api-snapshot.json
  gallery/                 one page and picture per screen spot and building block
00-recording-check/        recorder self-test (mod, script.json, recording.svg)
01-tool-call/
  mod/.claude-plugin/plugin.json
  mod/hooks/hooks.json
  mod/hooks/register.tsx
  mod/types/index.d.ts     only when the mod declares $.state values
  seed/                    the small project the demo runs in
  script.json              the scripted turns
  recording.svg            animated
  README.md
02-permission-verdicts/ ... 25-version-control/   (24 is not built)
```

Each feature README, in this order:
1. Title and one sentence: what this mod lets you do.
2. The recording.
3. "Watch for": the narration, by time (0:00 to 0:08: ..., 0:08 to 0:20: ...), each line one thing to look at.
4. "What is new here": the unique capability, two or three sentences.
5. "Plain Claude Code vs with this mod": one table row, the same row as in the top table.
6. "How it works": the hooks and `$` calls used, with the 10 to 30 lines of code that matter.
7. "Run it": `python3 demo.py` or `claude --plugin-dir mod` in `workspace/`.
8. "Make your own": two or three ideas a reader could build next with the same feature.
9. Surface and version notes (for example: "desktop only", "recorded on Claude Code 2.1.336").

Plain words (short sentences, one idea each) in every README.

Runner: adapt the selfcompact bench `Session` class (tmux session with a unique name, trust prompt, idle detection, typing) into `drive.py`, with no project paths: the Claude binary from `CLAUDE_BIN` or `claude`, scratch folders from `mktemp`, model from `--model` (default `haiku`), terminal size 160x45 for README width. `record.sh` uses `console2svg capture` with `--mask-auto` (on by default), `--fps 5`, `--timing realtime`, then the final frame by `--time` of the last byte.

Privacy (checked by `runner/check_public.py` before every commit, and on every SVG frame):
- No home paths, user names, host names, account emails or org names. Demos run in a scratch folder with a neutral path, under a neutral `HOME` with a demo-only login if the welcome header shows the account; the chrome mod's welcome replacement is not relied on.
- No project words from the source environment.
- Fake secrets only, in an obvious form (`sk-test-0000...`).

## 5. Build order

Every builder gets: this PLAN.md (its feature section), the plugin-authoring skill files (reference.md, look.md, examples/, the type file), the runner, the README template, and these rules: run `claude plugin validate mod` until clean; record with `runner/record.sh`; look at the final PNG and three frames of the SVG before saying done; run `check_public.py`; report in 10 lines with the recording path. One builder per folder. At most 5 at once; one recording at a time per machine if memory is short.

- Batch 0 (one builder, first): `runner/` (drive.py, recorder.py, record.sh, check_public.py, template), top README skeleton, LICENSE, marketplace.json. Plus a spike: does the fullscreen layout (Pane docked, Underlay) record in tmux through console2svg? The answer sets how 10, 15 and A2 are recorded.
- Batch 1 (simple hooks, prove the runner): 01 tool call, 02 permission verdicts, 03 prompt intake, 07 @-mentions, 17 rewrite what is stored.
- Batch 2 (drawing): 11 band, 12 transcript redraw, 13 chrome, 14 telling the person, 15 pixels.
- Batch 3 (interaction and memory): 05 prompt box, 09 commands and settings, 10 panes, 16 recap rows, 18 memory.
- Batch 4 (engine calls): 06 engine's words, 08 custom tools, 19 model calls, 20 subagents, 21 compaction.
- Batch 5 (outside the single session): 04 turns from outside, 22 model request (record/replay), 23 host and WebAssembly, 25 version control, 24 look and sound (needs a desktop screen capture).
- Batch 6 (advanced): A1 selfcompact (port existing plugin, README, recording from its bench), A2 flight recorder, A3 two keys; then A4, A5.
- Last: top README feature table filled from each folder's "plain vs with this mod" row; one fresh reader (another model, no context) reads only the top README and one folder and says what a mod can do and how to start; fix what they missed.

## Open questions

1. The type file `claude-code.d.ts` ships inside Claude Code. Do we copy it into the public repo (the selfcompact package did), or tell readers to copy it from their own install? Plan: tell them; do not copy.
2. Desktop and mobile features (24, ContextMenu, Backdrop, sound): is there a desktop app on a machine we can screen-record? Without it, 24 ships as code plus a description, marked "not recorded".
3. Recording the welcome header shows the account and path. Neutral `HOME` and a demo login, or crop the first frames?
4. Repository name and owner for the marketplace line (`/plugin install <name> --marketplace <owner>/<repo>`).
5. Is Haiku good enough for the turns that need the model to follow a plan (08, 20, 25)? If not, those use Sonnet, or record once and replay with demo 22.
6. Two-session messaging (04, A4): [`$.session.send`](docs/DOLLAR_REFERENCE.md#ref-dollar-session-send) needs a peer the engine can address. Not checked how a second local session is named; the batch 5 builder checks first.
