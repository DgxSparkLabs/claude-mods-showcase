# 13 The chrome: "Chrome that tells the truth"

[← 12 Redraw the transcript](../12-redraw-transcript/) · [All demos](../README.md#demos) · [14 Telling the person →](../14-telling-the-person/)

Spinner words, turn duration, welcome header, placeholder, tips.

## What you will see

Before you type, the logo is gone. A box named "This repo, right now" shows `branch: master`, `open TODOs: 2` and `tests: 1 failed in the last run`. The empty prompt box reads `Unanswered: Should I fix the TODO about quotes first?`. You ask Claude to read `parse.py`, run its tests and end with a question. While it works, the spinner word is the real step: `reading parse.py...`, then `running python3 test_parse.py...`. When the turn ends, the duration line reads `339 tokens, 60.5 tok/s | done for 5s`.

![recording](recording.svg)

## What to look at

- The "This repo, right now" box in place of the logo.
- The placeholder `Unanswered: ...` in the empty box.
- The hint line under the box: `upsells: declined`.
- The spinner words `reading parse.py...` and `running python3 test_parse.py...` in place of "Cooking...".
- The end of the turn: `339 tokens, 60.5 tok/s | done for 5s`.
- Claude's last line, `Should I fix the TODOs?`. That is the question the next session shows in its empty box.

## Plain Claude Code vs with this mod

- Plain: the spinner word, the welcome logo, the placeholder and the hint are fixed text.
- With the mod: each one shows a real fact, read from the repo or the turn.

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
    box rgba(76, 175, 80, 0.18) Repo and shell
        participant Repo as 🛠️ git and shell
    end
    box rgba(0, 188, 212, 0.18) Screen
        participant Screen as 🖼️ Screen
    end
    CC->>Mod: 1. the welcome box needs drawing - ui.render
    Mod->>Repo: 2. ask git and grep for three facts - $.process.run
    Mod-->>Screen: 3. branch, open TODOs, last test run
    You->>CC: 4. you send a prompt
    CC->>Mod: 5. a turn starts - turn.start
    CC->>Mod: 6. the model uses Read or Bash - tool.call
    Mod->>CC: 7. ask for a redraw - $.ui.invalidate
    CC->>Mod: 8. the spinner needs drawing - ui.render
    Mod-->>Screen: 9. the spinner names the real step
    Note over Mod: Steps 6 to 9 repeat for each tool call
    CC->>Mod: 10. the turn ends - turn.complete
    Mod->>Repo: 11. save the last question in a file - $.process.run
    CC->>Mod: 12. the duration line needs drawing - ui.render
    Mod-->>Screen: 13. tokens per second
    CC->>Mod: 14. Claude Code wants to show an upsell - ui.offer
    Mod-->>CC: 15. do not show it
```

<details>
<summary>Step by step</summary>

1. When the session opens, Claude Code asks the mod to draw the welcome box. [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) ([Welcome](../docs/DOLLAR_REFERENCE.md#render-site-welcome))
2. The mod runs `git` and `grep` in the folder. [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run) ([reference](../docs/DOLLAR_REFERENCE.md#noun-process))
3. The welcome box shows the branch, the number of TODOs, and the last test result. The logo is gone.
4. You send a prompt.
5. The mod clears the word it kept for the spinner. [`turn.start`](../docs/DOLLAR_REFERENCE.md#ref-turn-start) ([reference](../docs/DOLLAR_REFERENCE.md#event-group-turn))
6. The model reads a file or runs a command. The mod notes which one. [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) ([reference](../docs/DOLLAR_REFERENCE.md#event-group-tool))
7. The mod asks Claude Code to redraw. [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-invalidate) ([reference](../docs/DOLLAR_REFERENCE.md#noun-ui))
8. Claude Code asks the mod what to draw in the spinner. [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) ([Spinner](../docs/DOLLAR_REFERENCE.md#render-site-spinner))
9. The spinner says "reading parse.py" or "running python3 test_parse.py", instead of a made-up word.
10. The turn ends. The mod works out tokens per second and finds the last question in the answer. [`turn.complete`](../docs/DOLLAR_REFERENCE.md#ref-turn-complete) ([reference](../docs/DOLLAR_REFERENCE.md#event-group-turn))
11. The mod writes that question to the file `.chrome-asked`, so a new session can show it. [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run) ([reference](../docs/DOLLAR_REFERENCE.md#noun-process))
12. Claude Code asks the mod what to draw on the "done" line. [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) ([TurnDuration](../docs/DOLLAR_REFERENCE.md#render-site-turnduration))
13. The line shows the speed, for example "55 tokens, 8.2 tok/s".
14. Claude Code offers a paid upgrade message. [`ui.offer`](../docs/DOLLAR_REFERENCE.md#ref-ui-offer) ([reference](../docs/DOLLAR_REFERENCE.md#event-group-ui))
15. The mod answers `isShown: false`, so it never appears. It counts the refusals for the hint line.

</details>

What the mod creates: `.chrome-asked` is a small file in the repo that keeps the last unanswered question. The empty prompt box shows it as "Unanswered: ...".

The mod changes the small pieces around the chat, not the chat. Each piece has its own draw request or event. The mod answers with a changed value, a new picture or "do not show". The facts come from the repo itself.

## How it works

- Event [`turn.start`](../docs/DOLLAR_REFERENCE.md#event-group-turn): clears the spinner word.
- Event [`tool.call`](../docs/DOLLAR_REFERENCE.md#event-group-tool) with matchers `Read` and `Bash`: sets the word to the real step.
- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#event-group-ui) for [`Spinner`](../docs/DOLLAR_REFERENCE.md#render-site-spinner): puts that word in the spinner.
- Event [`turn.complete`](../docs/DOLLAR_REFERENCE.md#event-group-turn): computes tokens per second and keeps the last question.
- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#event-group-ui) for [`TurnDuration`](../docs/DOLLAR_REFERENCE.md#render-site-turnduration): shows the speed.
- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#event-group-ui) for [`Placeholder`](../docs/DOLLAR_REFERENCE.md#render-site-placeholder): shows the question.
- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#event-group-ui) for [`Welcome`](../docs/DOLLAR_REFERENCE.md#render-site-welcome): draws the three repo facts.
- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#event-group-ui) for [`PromptHint`](../docs/DOLLAR_REFERENCE.md#render-site-prompthint): shows the upsell count.
- Event [`ui.tip`](../docs/DOLLAR_REFERENCE.md#event-group-ui): adds our own tip. Event [`ui.offer`](../docs/DOLLAR_REFERENCE.md#event-group-ui) with `{ kind: 'upsell' }`: answers `isShown: false`.
- Call [`$.process.run`](../docs/DOLLAR_REFERENCE.md#noun-process): reads git, TODOs and the kept question.
- Call [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#noun-ui) and [`$.ui.resolve`](../docs/DOLLAR_REFERENCE.md#noun-ui).

Key lines in `mod/hooks/register.tsx`:

```tsx
await update($, doing, () => `running ${cmd}`)
$.ui.invalidate('ui.render')
```

```tsx
return next({ ...e, props: { ...e.props, message: d, suffix: '...' } })
```

```tsx
return next({ ...e, props: { ...e.props, text: q ? `Unanswered: ${q}` : 'Nothing is waiting on you.' } })
```

`facts` and `look` take `$`. The API needs such helpers at the top level of the module, outside the hooks.

## Try it

```
claude --plugin-dir ./13-chrome/mod
```

Start it in a copy of `seed/` (run `git init` there for the branch line).

## Limits

- The placeholder shows only in the empty box of a fresh session. So the mod keeps the last question in a file, `.chrome-asked`, and the seed holds one.
- The last test result is read from a seeded `.pytest_cache/v/cache/lastfailed`.
- The hint counts the upsells it declined. The recording shows `upsells: declined`. The count was not seen working, because no upsell was offered.

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x44. To record again: `python3 runner/record.py 13-chrome --rows 44`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) · [`mod/hooks/register.tsx` line 34](mod/hooks/register.tsx#L34)
- [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) · [`mod/hooks/register.tsx` line 36](mod/hooks/register.tsx#L36)
- [`ui.tip`](../docs/DOLLAR_REFERENCE.md#ref-ui-tip) · [`mod/hooks/register.tsx` line 96](mod/hooks/register.tsx#L96)
- [`ui.offer`](../docs/DOLLAR_REFERENCE.md#ref-ui-offer) · [`mod/hooks/register.tsx` line 99](mod/hooks/register.tsx#L99)
- [`turn.start`](../docs/DOLLAR_REFERENCE.md#ref-turn-start) · [`mod/hooks/register.tsx` line 28](mod/hooks/register.tsx#L28)
- [`turn.complete`](../docs/DOLLAR_REFERENCE.md#ref-turn-complete) · [`mod/hooks/register.tsx` line 53](mod/hooks/register.tsx#L53)
- [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-invalidate) · [`mod/hooks/register.tsx` line 36](mod/hooks/register.tsx#L36)
- [`$.ui.resolve`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-resolve) · [`mod/hooks/register.tsx` line 83](mod/hooks/register.tsx#L83)
- [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run) · [`mod/hooks/register.tsx` line 19](mod/hooks/register.tsx#L19)
- [`Spinner`](../docs/DOLLAR_REFERENCE.md#ref-spinner) · [`mod/hooks/register.tsx` line 46](mod/hooks/register.tsx#L46)
- [`TurnDuration`](../docs/DOLLAR_REFERENCE.md#ref-turnduration) · [`mod/hooks/register.tsx` line 69](mod/hooks/register.tsx#L69)
- [`Welcome`](../docs/DOLLAR_REFERENCE.md#ref-welcome) · [`mod/hooks/register.tsx` line 82](mod/hooks/register.tsx#L82)
- [`PromptHint`](../docs/DOLLAR_REFERENCE.md#ref-prompthint) · [`mod/hooks/register.tsx` line 104](mod/hooks/register.tsx#L104)
- [`Placeholder`](../docs/DOLLAR_REFERENCE.md#ref-placeholder) · [`mod/hooks/register.tsx` line 75](mod/hooks/register.tsx#L75)
- [`Box`](../docs/DOLLAR_REFERENCE.md#ref-box) · [`mod/hooks/register.tsx` line 86](mod/hooks/register.tsx#L86)
- [`Text`](../docs/DOLLAR_REFERENCE.md#ref-text) · [`mod/hooks/register.tsx` line 87](mod/hooks/register.tsx#L87)

[← 12 Redraw the transcript](../12-redraw-transcript/) · [All demos](../README.md#demos) · [14 Telling the person →](../14-telling-the-person/)
