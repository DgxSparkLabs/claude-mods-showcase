# 27 Session facts: "What the session knows about itself"

[← 26 Classic hooks](../26-classic-hooks/) · [All demos](../README.md#demos) · [28 Model puppet →](../28-model-puppet/)

A pane that reads every fact a mod can ask the session for, with private values masked.

## What you will see

You type `/facts`. A pane opens on the right with three tabs. Tab 1 lists what the session knows: the folder, the model, how many prompts you sent, the repository, the surfaces it draws on, the Claude Code version, the platform, the machine and the sign-in. Tab 2 runs the actions: it sets an env var, writes telemetry, redacts a fake secret, copies a line to the clipboard and reads the selection. Tab 3 lists the events the mod heard. Then you ask Claude to run `echo $SHOWCASE_GREETING` and the shell prints `hello from the mod`: the variable came from the mod. At last you run `/clear` and tab 3 shows `session.end clear`.

The demo masks everything personal in what it draws: home folder, user name, host name, email addresses and the random demo folder (drawn as `<demo-folder>`). Ids, paths and the kernel release are not drawn at all.

![recording](recording.svg)

## What to look at

- Tab 1: `plugin  $.plugin.name = sessionfacts` is the mod's own name. `cwd` and `root` show `<demo-folder>`. `turns` counts your prompts. `surfaces ["terminal"]` is the one screen this session draws on.
- Tab 1, last rows: `identity` is refused. The answer says only a mod that managed settings enable may read it.
- Tab 2: `redact in` has a fake key, `redact out` shows `token=[REDACTED]`.
- Tab 2: `$.env.set -> {}` and, after your prompt, the Bash row prints `hello from the mod`.
- Tab 2: `$.telemetry.mark refused`. A mod outside the built-in and official plugins may not write marks. [`$.telemetry.log`](../docs/DOLLAR_REFERENCE.md#ref-dollar-telemetry-log) to the collector resolves and goes nowhere, because no collector is set.
- Tab 2: `$.ui.copy -> {"isCopied":true}` and `$.ui.selection -> undefined (nothing selected)`.
- Tab 3: [`engine.create`](../docs/DOLLAR_REFERENCE.md#ref-engine-create) fired before `$` existed. After `/clear`, `session.end clear` is there.

## Plain Claude Code vs with this mod

- Plain: the facts live inside the session. You see some in `/status` and the status line, but a script cannot get them, and a tool call cannot see a variable the session has not got.
- With the mod: the mod reads each fact, draws it, hides what is private, sets variables for tools, and hears the moments a session starts, ends or joins a client.

## Behind the scenes

How to read this: time runs top to bottom. Each coloured column is one actor. Arrows are messages; the step numbers match the list below.

```mermaid
sequenceDiagram
    box rgba(233, 30, 99, 0.18) You
        participant You as 👤 You
    end
    box rgba(33, 150, 243, 0.18) Claude Code
        participant CC as 🖥️ Claude Code
    end
    box rgba(255, 152, 0, 0.18) The mod
        participant Mod as 🔌 The mod
    end
    box rgba(76, 175, 80, 0.18) Tools
        participant Tool as 🛠️ Bash
    end
    box rgba(0, 188, 212, 0.18) Screen
        participant Screen as 🖼️ Pane
    end
    CC->>Mod: 1. while $ is built - engine.create
    CC->>Mod: 2. the session starts - session.start
    Mod->>CC: 3. add the slash command - $.command.register
    You->>CC: 4. type /facts
    CC->>Mod: 5. command.run
    Mod->>CC: 6. ask each fact - $.session.cwd root model turns repo info machine
    Mod->>CC: 7. open the pane - $.ui.open
    CC->>Mod: 8. the pane needs drawing - ui.render
    Mod-->>Screen: 9. masked lines, three tabs
    You->>Screen: 10. press 2
    Mod->>CC: 11. do the actions - $.env.set, $.session.redact, $.ui.copy
    Mod->>CC: 12. write telemetry - $.telemetry.log
    CC->>Mod: 13. every collector record - telemetry.log
    You->>CC: 14. ask for echo of the variable
    CC->>Tool: 15. Bash sees SHOWCASE_GREETING
    You->>CC: 16. /clear
    CC->>Mod: 17. session.end
```

<details>
<summary>Step by step</summary>

1. While Claude Code builds `$` for the mod, it fires [`engine.create`](../docs/DOLLAR_REFERENCE.md#ref-engine-create). `$` is empty, so the hook only notes the moment in a plain variable.
2. The session starts. [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start)
3. The mod adds the command `/facts`. [`$.command.register`](../docs/DOLLAR_REFERENCE.md#ref-dollar-command-register)
4. You type `/facts`.
5. Claude Code hands the command to the mod. [`command.run`](../docs/DOLLAR_REFERENCE.md#ref-command-run)
6. The mod asks the session each fact and masks the text before it keeps it. It reads the home folder and user name with [`$.env.get`](../docs/DOLLAR_REFERENCE.md#ref-dollar-env-get) to know what to hide.
7. The mod opens the pane. [`$.ui.open`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-open)
8. Claude Code asks what to draw in the pane. [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render)
9. The mod answers with three tab buttons and the lines of the chosen tab.
10. You press `2`. The button runs the actions.
11. The mod sets the env var, redacts a fake secret and copies a line. [`$.env.set`](../docs/DOLLAR_REFERENCE.md#ref-dollar-env-set), [`$.session.redact`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-redact), [`$.ui.copy`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-copy)
12. The mod writes a telemetry record for the collector and tries a mark. [`$.telemetry.log`](../docs/DOLLAR_REFERENCE.md#ref-dollar-telemetry-log)
13. The [`telemetry.log`](../docs/DOLLAR_REFERENCE.md#ref-telemetry-log) hook hears the records of the engine. It keeps only their names and counts.
14. You ask Claude to run `echo $SHOWCASE_GREETING`.
15. Bash starts after the env var was set, so it prints the value.
16. You run `/clear`.
17. The session ends for the old conversation. [`session.end`](../docs/DOLLAR_REFERENCE.md#ref-session-end) The mod notes it in a plain variable, because `/clear` resets plugin state.

</details>

The mod never calls the model. It reads facts from the session, writes some values back (an env var, telemetry) and listens to life-cycle events. Everything drawn passes through one masking function first.

## How it works

- Event [`engine.create`](../docs/DOLLAR_REFERENCE.md#ref-engine-create): runs before `$` exists; the hook can only touch a module variable.
- Event [`plugin.register`](../docs/DOLLAR_REFERENCE.md#ref-plugin-register): the hook is there, but it did not fire in this recording. It fires once for each hooks module that joins the chain after this mod, and no other mod was loaded.
- Event [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start): registers the command.
- Events [`session.attach`](../docs/DOLLAR_REFERENCE.md#ref-session-attach) and [`session.detach`](../docs/DOLLAR_REFERENCE.md#ref-session-detach): hooked, with a log row each. They fire when a remote client (phone, app) joins or leaves. A terminal-only session has none, so they did not fire here.
- Event [`session.end`](../docs/DOLLAR_REFERENCE.md#ref-session-end): fired by `/clear` with reason `clear`.
- Event [`telemetry.log`](../docs/DOLLAR_REFERENCE.md#ref-telemetry-log): a user mod may hook only the collector stream. It hears the engine's own records (`api_request`, `user_prompt`, ...). It did not hear the record this mod wrote itself.
- [`$.session.cwd`](../docs/DOLLAR_REFERENCE.md#noun-session), `root`, `model`, `turns`, `repo`, `surfaces`, `surface`, `version`, `info`, `machine`: read as the type file says. `surface` is deprecated, `surfaces` replaces it. `machine.runtimes` and `packageManagers` were empty lists here because no node, npm or bun is on the PATH of this machine.
- [`$.session.identity`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-identity): refused with `{ deny }` for this mod, so the pane draws the reason.
- [`$.plugin.name`](../docs/DOLLAR_REFERENCE.md#ref-dollar-plugin-name): `sessionfacts`, from `plugin.json`.
- [`$.env.set`](../docs/DOLLAR_REFERENCE.md#ref-dollar-env-set): sets the variable for the process and everything it starts. The name must be a string literal.
- [`$.telemetry.log`](../docs/DOLLAR_REFERENCE.md#ref-dollar-telemetry-log) to the collector: resolves, goes nowhere with no collector set. [`$.telemetry.mark`](../docs/DOLLAR_REFERENCE.md#ref-dollar-telemetry-mark): refused for this mod.
- [`$.session.redact`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-redact): masks keys and tokens only, not names or emails. The mod masks those itself.
- [`$.session.waitUntil`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-waituntil): returns `undefined`. It only matters in a headless run (`claude -p`): the exit waits up to 30 s for the work. In the pane it has no visible effect. Tested apart from the recording: a `-p` run with a 4 s timer wrote its file after the answer.
- [`$.session.authorize`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-authorize): returns an opaque handle and its kind (`bearer` here). The mod draws only the kind and the length, never the handle. A handle is spent only through [`$.http.fetch(url, { auth: handle })`](../docs/DOLLAR_REFERENCE.md#ref-dollar-http-fetch).
- [`$.ui.copy`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-copy): returns `{ isCopied: true }` on the terminal.
- [`$.ui.selection`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-selection): `undefined` here. The recording has no mouse, and it needs full-screen mode and a selection by mouse.

Key lines in `mod/hooks/register.tsx`:

```tsx
await $.env.set('SHOWCASE_GREETING', 'hello from the mod')
const red = await $.session.redact(fake)
const cp = await $.ui.copy({ text: 'copied by the mod' })
```

```tsx
on('session.end', async ($, e, next) => {
  ended.push(`session.end ${e.reason} (state was reset after it)`)
  return next(e)
})
```

`maskOf`, `loadFacts` and `runTools` take `$`. The API needs such helpers at the top level of the module, outside the hooks.

## Try it

```
claude --plugin-dir ./27-session-facts/mod
```

Type `/facts`, press `1`, `2` or `3`. Then ask Claude to run `echo $SHOWCASE_GREETING`.

## Limits

- The masking is a list of rules: the home folder, user name, host name, emails and `/tmp/demo-*`. Check what your own session returns before you record or share it.
- [`session.attach`](../docs/DOLLAR_REFERENCE.md#ref-session-attach), [`session.detach`](../docs/DOLLAR_REFERENCE.md#ref-session-detach) and [`plugin.register`](../docs/DOLLAR_REFERENCE.md#ref-plugin-register) need a remote client or a second mod. They are hooked but did not fire in the recording.
- [`$.telemetry.mark`](../docs/DOLLAR_REFERENCE.md#ref-dollar-telemetry-mark) cannot be hooked or called by a mod like this one. The mark of the demo was refused.
- The demo does not show [`$.ui.selection`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-selection) returning text.

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 150x36. To record again: `python3 runner/record.py 27-session-facts --cols 150 --rows 36`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) · [`mod/hooks/register.tsx` line 38](mod/hooks/register.tsx#L38)
- [`command.run`](../docs/DOLLAR_REFERENCE.md#ref-command-run) · [`mod/hooks/register.tsx` line 133](mod/hooks/register.tsx#L133)
- [`telemetry.log`](../docs/DOLLAR_REFERENCE.md#ref-telemetry-log) · [`mod/hooks/register.tsx` line 141](mod/hooks/register.tsx#L141)
- [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start) · [`mod/hooks/register.tsx` line 128](mod/hooks/register.tsx#L128)
- [`session.attach`](../docs/DOLLAR_REFERENCE.md#ref-session-attach) · [`mod/hooks/register.tsx` line 147](mod/hooks/register.tsx#L147)
- [`session.detach`](../docs/DOLLAR_REFERENCE.md#ref-session-detach) · [`mod/hooks/register.tsx` line 151](mod/hooks/register.tsx#L151)
- [`session.end`](../docs/DOLLAR_REFERENCE.md#ref-session-end) · [`mod/hooks/register.tsx` line 155](mod/hooks/register.tsx#L155)
- [`plugin.register`](../docs/DOLLAR_REFERENCE.md#ref-plugin-register) · [`mod/hooks/register.tsx` line 123](mod/hooks/register.tsx#L123)
- [`engine.create`](../docs/DOLLAR_REFERENCE.md#ref-engine-create) · [`mod/hooks/register.tsx` line 119](mod/hooks/register.tsx#L119)
- [`$.plugin.name`](../docs/DOLLAR_REFERENCE.md#ref-dollar-plugin-name) · [`mod/hooks/register.tsx` line 65](mod/hooks/register.tsx#L65)
- [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-invalidate) · [`mod/hooks/register.tsx` line 38](mod/hooks/register.tsx#L38)
- [`$.ui.resolve`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-resolve) · [`mod/hooks/register.tsx` line 162](mod/hooks/register.tsx#L162)
- [`$.ui.open`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-open) · [`mod/hooks/register.tsx` line 136](mod/hooks/register.tsx#L136)
- [`$.ui.copy`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-copy) · [`mod/hooks/register.tsx` line 110](mod/hooks/register.tsx#L110)
- [`$.ui.selection`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-selection) · [`mod/hooks/register.tsx` line 112](mod/hooks/register.tsx#L112)
- [`$.session.cwd`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-cwd) · [`mod/hooks/register.tsx` line 66](mod/hooks/register.tsx#L66)
- [`$.session.root`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-root) · [`mod/hooks/register.tsx` line 67](mod/hooks/register.tsx#L67)
- [`$.session.model`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-model) · [`mod/hooks/register.tsx` line 68](mod/hooks/register.tsx#L68)
- [`$.session.turns`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-turns) · [`mod/hooks/register.tsx` line 69](mod/hooks/register.tsx#L69)
- [`$.session.repo`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-repo) · [`mod/hooks/register.tsx` line 70](mod/hooks/register.tsx#L70)
- [`$.session.surfaces`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-surfaces) · [`mod/hooks/register.tsx` line 72](mod/hooks/register.tsx#L72)
- [`$.session.surface`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-surface) · [`mod/hooks/register.tsx` line 73](mod/hooks/register.tsx#L73)
- [`$.session.version`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-version) · [`mod/hooks/register.tsx` line 74](mod/hooks/register.tsx#L74)
- [`$.session.info`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-info) · [`mod/hooks/register.tsx` line 76](mod/hooks/register.tsx#L76)
- [`$.session.machine`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-machine) · [`mod/hooks/register.tsx` line 79](mod/hooks/register.tsx#L79)
- [`$.session.redact`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-redact) · [`mod/hooks/register.tsx` line 103](mod/hooks/register.tsx#L103)
- [`$.session.waitUntil`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-waituntil) · [`mod/hooks/register.tsx` line 106](mod/hooks/register.tsx#L106)
- [`$.session.authorize`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-authorize) · [`mod/hooks/register.tsx` line 108](mod/hooks/register.tsx#L108)
- [`$.session.identity`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-identity) · [`mod/hooks/register.tsx` line 82](mod/hooks/register.tsx#L82)
- [`$.command.register`](../docs/DOLLAR_REFERENCE.md#ref-dollar-command-register) · [`mod/hooks/register.tsx` line 129](mod/hooks/register.tsx#L129)
- [`$.telemetry.log`](../docs/DOLLAR_REFERENCE.md#ref-dollar-telemetry-log) · [`mod/hooks/register.tsx` line 94](mod/hooks/register.tsx#L94)
- [`$.telemetry.mark`](../docs/DOLLAR_REFERENCE.md#ref-dollar-telemetry-mark) · [`mod/hooks/register.tsx` line 97](mod/hooks/register.tsx#L97)
- [`$.clock.sleep`](../docs/DOLLAR_REFERENCE.md#ref-dollar-clock-sleep) · [`mod/hooks/register.tsx` line 106](mod/hooks/register.tsx#L106)
- [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run) · [`mod/hooks/register.tsx` line 22](mod/hooks/register.tsx#L22)
- [`$.env.get`](../docs/DOLLAR_REFERENCE.md#ref-dollar-env-get) · [`mod/hooks/register.tsx` line 19](mod/hooks/register.tsx#L19)
- [`$.env.set`](../docs/DOLLAR_REFERENCE.md#ref-dollar-env-set) · [`mod/hooks/register.tsx` line 92](mod/hooks/register.tsx#L92)
- [`Pane`](../docs/DOLLAR_REFERENCE.md#ref-pane) · [`mod/hooks/register.tsx` line 161](mod/hooks/register.tsx#L161)
- [`Box`](../docs/DOLLAR_REFERENCE.md#ref-box) · [`mod/hooks/register.tsx` line 175](mod/hooks/register.tsx#L175)
- [`Text`](../docs/DOLLAR_REFERENCE.md#ref-text) · [`mod/hooks/register.tsx` line 177](mod/hooks/register.tsx#L177)
- [`Button`](../docs/DOLLAR_REFERENCE.md#ref-button) · [`mod/hooks/register.tsx` line 166](mod/hooks/register.tsx#L166)

[← 26 Classic hooks](../26-classic-hooks/) · [All demos](../README.md#demos) · [28 Model puppet →](../28-model-puppet/)
