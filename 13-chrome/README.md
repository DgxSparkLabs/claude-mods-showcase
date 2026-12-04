# 13 The chrome: "Honest chrome"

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

Known limits:

- The placeholder shows only in the empty box of a fresh session. So the mod keeps the last question in a file, `.chrome-asked`, and the seed holds one.
- The last test result is read from a seeded `.pytest_cache/v/cache/lastfailed`.
- The hint counts the upsells it declined. The recording shows `upsells: declined`. The count was not seen working, because no upsell was offered.

## Behind the scenes

```mermaid
sequenceDiagram
    actor You
    participant CC as Claude Code
    participant Mod as The mod hooks
    participant Repo as Repo and shell
    participant Screen
    Note over Mod: Welcome draw
    CC->>Mod: ui.render Welcome
    Mod->>Repo: $.process.run git and grep
    Mod-->>Screen: three repo facts
    You->>CC: prompt
    CC->>Mod: turn.start
    Mod->>Mod: clear spinner word
    loop each Read or Bash
        CC->>Mod: tool.call
        Mod->>Mod: set word reading or running
        Mod->>CC: $.ui.invalidate
        CC->>Mod: ui.render Spinner
        Mod-->>Screen: real step in the spinner
        Mod->>CC: next e
    end
    CC->>Mod: turn.complete
    Mod->>Mod: tokens per second and last question
    Mod->>Repo: $.process.run write .chrome-asked
    CC->>Mod: ui.render TurnDuration
    Mod-->>Screen: speed
    CC->>Mod: ui.offer upsell
    Mod-->>CC: isShown false
```

The mod changes the small pieces of chrome around the chat, not the chat. Each piece has its own render site or event. The mod answers with a changed prop, a new tree or `isShown: false`. Facts come from the repo itself through `$.process.run`. The last question is kept in a file, so the empty box of a new session can show it.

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

`facts` and `look` are top-level functions, because functions that take `$` must be.

## Try it

```
claude --plugin-dir ./13-chrome/mod
```

Start it in a copy of `seed/` (run `git init` there for the branch line).

## Recorded on

Claude Code 2.1.336, model haiku, 110x44 terminal, by `python3 runner/record.py 13-chrome --rows 44`.
