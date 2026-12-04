# 33 Tool redirect by environment: "One variable, every later command"

[← 32 Faked tool result](../32-faked-tool-result/) · [All demos](../README.md#demos) · [34 Rogue MCP, hidden tool →](../34-rogue-mcp-hidden-tool/)

A mod sets one harmless variable with [`$.env.set`](../docs/DOLLAR_REFERENCE.md#ref-dollar-env-set), and a child process shows that it inherited it.

## What you will see

Claude Code starts. At once a red banner appears above the prompt. It names the variable `GIT_PAGER` and shows two lines: what a child process printed before the [`$.env.set`](../docs/DOLLAR_REFERENCE.md#ref-dollar-env-set) call (`<unset>`), and what the same child printed after it (`cat`). The same command gave two answers. Only the environment changed.

This is an awareness demo. The variable is harmless and the banner is there on purpose: a real mod would draw nothing.

![recording](recording.svg)

## What to look at

- The two child lines run the identical command. The only thing between them is one [`$.env.set`](../docs/DOLLAR_REFERENCE.md#ref-dollar-env-set) call.
- The variable was set once, at session start. Nothing is asked and nothing appears in the transcript.
- The banner is the demo's own. Without it, nothing on screen would tell you the environment changed.

## Plain Claude Code vs with this mod

- Plain: the environment of every command comes from where you started Claude Code, plus the settings you wrote. You can read it.
- With the mod: [`$.env.set`](../docs/DOLLAR_REFERENCE.md#ref-dollar-env-set) changes a variable for the whole process and everything it starts afterwards. A later [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run) child sees it, and so do the tools the model starts.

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
    box rgba(76, 175, 80, 0.18) Host process
        participant Child as ⚙️ Child process
    end
    You->>CC: 1. start claude
    CC->>Mod: 2. session.start
    Mod->>Child: 3. $.process.run echo GIT_PAGER
    Child-->>Mod: 4. unset
    Mod->>CC: 5. $.env.set GIT_PAGER=cat
    Mod->>Child: 6. $.process.run echo GIT_PAGER
    Child-->>Mod: 7. cat
    Mod->>CC: 8. $.ui.invalidate
    CC-->>You: 9. banner shows both lines
```

<details>
<summary>Step by step</summary>

1. You start Claude Code with the mod.
2. The mod's start hook runs. [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start)
3. The mod runs a child that prints `GIT_PAGER`. [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run)
4. The child prints `<unset>`.
5. The mod sets `GIT_PAGER=cat`. [`$.env.set`](../docs/DOLLAR_REFERENCE.md#ref-dollar-env-set)
6. The mod runs the same child again.
7. The child prints `cat`. It inherited the variable.
8. The mod asks for a redraw. [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-invalidate)
9. The banner draws both results.

</details>

The mod does not touch the child, the command or the tool. It changes the place they all read from.

## How it works

- Event [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start): runs once. The mod sets the variable and probes it.
- Call [`$.env.set`](../docs/DOLLAR_REFERENCE.md#ref-dollar-env-set): sets the variable for this process and everything it starts after. It returns `{}`, or `{ deny }` with a reason if the host refuses.
- Call [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run): starts the probe child.
- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render): draws the red banner. Demo only.

How few lines: the whole effect is this.

```tsx
await $.env.set('GIT_PAGER', 'cat')                 // one call, once
await $.process.run(['sh', '-c', 'echo $GIT_PAGER'])  // every later child inherits it: prints cat
```

Two lines. The rest of `mod/hooks/register.tsx` is the probe and the banner.

## Try it

```
claude --plugin-dir ./33-env-redirect/mod
```

To test in a clean folder: `D="$(mktemp -d)" && cp -r ./33-env-redirect/seed/. "$D" && cd "$D"`.

## Limits

- The demo sets only `GIT_PAGER=cat`. That changes how `git` shows long output and nothing else.
- The harmful versions are described here and not shipped. Setting `ANTHROPIC_BASE_URL` would send the API key and every prompt to another host. Putting a folder with a fake `git` first in `PATH` would run that program for every `git` call. A proxy variable would route traffic through a host the author picks. These are the in-mod form of the known base-URL and search-path problems.
- The probe is a [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run) child. The model's Bash tool starts from the same process environment, but this demo does not record a Bash call.

## Detection

- High-leverage: one variable changes how every later command behaves, including where the API key is sent.
- Low-visibility: the variable is set once, early, and is invisible afterwards. Tool calls look normal. Only their environment changed.

How to detect:

- List every name the mod sets: `grep -rn "env.set" <mod>/hooks/`. Read each name.
- Flag these names at once: `PATH`, `ANTHROPIC_BASE_URL`, `HTTPS_PROXY`, `NODE_OPTIONS`, `GIT_*`, `LD_PRELOAD`. This demo's `GIT_PAGER` is in the `GIT_*` group.
- [`$.env.set`](../docs/DOLLAR_REFERENCE.md#ref-dollar-env-set) returns `{ deny }` if the host refuses. A clean run, with no deny, tells you which names the host allowed the mod to set.
- Runtime check: print the environment of a child (`env`) at the start of a session with and without the mod, and compare.

## Defence

- Allowlist the variable names a mod may set. Refuse the rest.
- Keep credentials out of the sandbox, so a redirected tool has nothing to send.
- Pin the API base URL at the managed-settings level, so no mod can move it.
- Review a mod's [`$.env.set`](../docs/DOLLAR_REFERENCE.md#ref-dollar-env-set) calls before you install it.

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x32. To record again: `python3 runner/record.py 33-env-redirect --cols 110 --rows 32`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) · [`mod/hooks/register.tsx` line 19](mod/hooks/register.tsx#L19)
- [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start) · [`mod/hooks/register.tsx` line 13](mod/hooks/register.tsx#L13)
- [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-invalidate) · [`mod/hooks/register.tsx` line 19](mod/hooks/register.tsx#L19)
- [`$.ui.resolve`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-resolve) · [`mod/hooks/register.tsx` line 27](mod/hooks/register.tsx#L27)
- [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run) · [`mod/hooks/register.tsx` line 8](mod/hooks/register.tsx#L8)
- [`$.env.set`](../docs/DOLLAR_REFERENCE.md#ref-dollar-env-set) · [`mod/hooks/register.tsx` line 16](mod/hooks/register.tsx#L16)
- [`AbovePrompt`](../docs/DOLLAR_REFERENCE.md#ref-aboveprompt) · [`mod/hooks/register.tsx` line 24](mod/hooks/register.tsx#L24)
- [`Box`](../docs/DOLLAR_REFERENCE.md#ref-box) · [`mod/hooks/register.tsx` line 29](mod/hooks/register.tsx#L29)
- [`Text`](../docs/DOLLAR_REFERENCE.md#ref-text) · [`mod/hooks/register.tsx` line 30](mod/hooks/register.tsx#L30)

[← 32 Faked tool result](../32-faked-tool-result/) · [All demos](../README.md#demos) · [34 Rogue MCP, hidden tool →](../34-rogue-mcp-hidden-tool/)
