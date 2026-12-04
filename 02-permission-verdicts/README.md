# 02 Permission verdicts: "An allowance for edits"

[← 01 Tool call](../01-tool-call/) · [All demos](../README.md#demos) · [03 Prompt intake →](../03-prompt-intake/)

Allow, ask or deny from live session state, not fixed rules.

## What you will see

The session starts with an allowance of 14 changed lines. Each Edit spends some of it. A bar above the prompt shows what is left. While there is allowance, the mod answers "allow" and no prompt appears. When it runs out, the mod answers "ask" and Claude Code shows its permission dialog, with the mod's reason in it.

![recording](recording.svg)

## What to look at

- First turn: six one-line docstrings go in with no prompt. The bar above the prompt drains.
- Second turn: type hints cost two lines each (one line removed, one added). The first edits run without a prompt.
- Near the end of the second turn the bar is empty. The next edit stops at a dialog: "Hook tool.check requires confirmation for this edit: allowance spent: 16 of 14 lines [plugin:edit-allowance]".
- The driver presses `1` (Yes). The edit runs. A second edit asks the same way, and is allowed the same way.

## Plain Claude Code vs with this mod

- Plain: Claude Code decides from rules: a tool name and a pattern, such as `Edit(*.py)`. A rule cannot count. It cannot say "the first 14 lines are free, the rest need a person".
- With the mod: the verdict comes from live state: a counter the mod keeps while the session runs. Any number the mod can count can change the verdict.

## Behind the scenes

How to read this: time runs top to bottom. Each coloured column is one actor. Arrows are messages; the step numbers match the list below.

```mermaid
sequenceDiagram
    box rgba(233, 30, 99, 0.18) You
        participant U as 👤 You
    end
    box rgba(33, 150, 243, 0.18) Claude Code
        participant CC as 🖥️ Claude Code
    end
    box rgba(255, 152, 0, 0.18) The mod
        participant M as 🔌 The mod
    end
    box rgba(156, 39, 176, 0.18) Model
        participant Mo as 🧠 Model
    end
    box rgba(76, 175, 80, 0.18) Counter of spent lines
        participant S as 💾 Counter of spent lines
    end
    Mo->>CC: 1. the model asks to make an Edit
    CC->>M: 2. Claude Code asks the mod if this is allowed - tool.check
    M->>S: 3. the mod reads how many lines are spent - read
    S-->>M: 4. the number comes back
    alt spent plus this edit fits in 14 lines
        M-->>CC: 5. the mod says allow, no dialog - decision
    else it goes over 14
        M-->>CC: 6. the mod says ask and gives its reason - decision
        CC->>U: 7. you see the permission dialog with that reason
        U-->>CC: 8. you press 1 for Yes
    end
    CC->>M: 9. the edit runs through the mod - tool.call
    M->>S: 10. the mod adds the edit's lines to the counter - update
    CC->>M: 11. Claude Code asks what to draw above the prompt - ui.render
    M-->>CC: 12. the mod draws the allowance bar
    Note over M: the verdict comes from a counter, not from a fixed rule
```

<details>
<summary>Step by step</summary>

1. The model asks to change a file with the Edit tool.
2. Before any dialog, Claude Code asks the mod for a verdict on this edit. [`tool.check`](../docs/DOLLAR_REFERENCE.md#event-group-tool)
3. The mod reads the counter, a number it keeps for the whole session: the lines spent so far. [`$.state`](../docs/DOLLAR_REFERENCE.md#noun-state)
4. The counter answers. It starts at 0 and the allowance is 14 lines.
5. If the old total plus this edit is 14 lines or less, the mod answers "allow". No dialog opens. [`decision`](../docs/DOLLAR_REFERENCE.md#event-group-tool)
6. If it goes over, the mod answers "ask" and gives a reason, such as "allowance spent: 16 of 14 lines". [`decision`](../docs/DOLLAR_REFERENCE.md#event-group-tool)
7. Claude Code opens its permission dialog and shows the mod's reason.
8. You press `1` to say Yes. The edit goes ahead.
9. The edit runs. The mod lets it through and checks that it worked. [`tool.call`](../docs/DOLLAR_REFERENCE.md#event-group-tool)
10. Only for an edit that really ran, the mod adds its changed lines (removed plus added) to the counter. [`$.state`](../docs/DOLLAR_REFERENCE.md#noun-state)
11. After each change, Claude Code asks the mod what to show above the prompt box. [`ui.render`](../docs/DOLLAR_REFERENCE.md#event-group-ui)
12. The mod draws a bar: how many of the 14 lines are left. It turns red at zero. [`AbovePrompt`](../docs/DOLLAR_REFERENCE.md#render-site-aboveprompt)

</details>

The counter is not a tool or a file. It is a number the mod keeps in memory while the session runs. The bar above the prompt is the only thing the mod adds to the screen.

One decision is split over three hooks that share a counter. The check decides, the call spends, the render shows. The counter lives as long as the session. The mod never calls the model, and if the check fails it asks you instead of allowing.

## How it works

- [`tool.check`](../docs/DOLLAR_REFERENCE.md#ref-tool-check) on `Edit` runs before the permission dialog. The hook reads the lines spent so far, adds the lines of this edit, and returns `{ decision: 'allow' }` or `{ decision: 'ask', reason }`. The reason is what the dialog shows.
- [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) on `Edit` calls `next(e)` to let the edit run. If it worked, it adds the edit's lines to the counter. Lines are spent only for edits that ran.
- [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) on [`AbovePrompt`](../docs/DOLLAR_REFERENCE.md#ref-aboveprompt) draws the bar from the same counter.
- The counter is mod state: `atom(...)` with `read($, spent)` and `update($, spent, ...)`. Both take `$`, so they sit inside hooks. `types/index.d.ts` declares the state for the validator.

Key lines in `mod/hooks/register.tsx`:

```tsx
const total = used + linesOf(e.input)
if (total <= LIMIT) return { decision: 'allow', reason: `inside the allowance: ${total} of ${LIMIT} lines` }
return { decision: 'ask', reason: `allowance spent: ${total} of ${LIMIT} lines` }
```

The `.catch(() => ({ decision: 'ask' }))` on the check means a failed hook falls back to asking, never to allowing.

## Try it

```
claude --plugin-dir ./02-permission-verdicts/mod
```

Then ask: "Add a one-line docstring to every function in util.py. Use one Edit call per function." Copy `seed/util.py` into the folder first. After that, ask for type hints. The exact point where the allowance runs out depends on the model's edits.

The recording runs in auto mode, so the dialog appears only because the mod asked.

## Limits

- The mod does not draw a line above the dialog with the [`Ask`](../docs/DOLLAR_REFERENCE.md#ref-ask) render site. In this recording the engine reported "1 plugin line not shown" and drew nothing. The dialog already carries the mod's reason.

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x32. To record again: `python3 runner/record.py 02-permission-verdicts`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) · [`mod/hooks/register.tsx` line 25](mod/hooks/register.tsx#L25)
- [`tool.check`](../docs/DOLLAR_REFERENCE.md#ref-tool-check) · [`mod/hooks/register.tsx` line 17](mod/hooks/register.tsx#L17)
- [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) · [`mod/hooks/register.tsx` line 31](mod/hooks/register.tsx#L31)
- [`$.ui.resolve`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-resolve) · [`mod/hooks/register.tsx` line 32](mod/hooks/register.tsx#L32)
- [`AbovePrompt`](../docs/DOLLAR_REFERENCE.md#ref-aboveprompt) · [`mod/hooks/register.tsx` line 31](mod/hooks/register.tsx#L31)
- [`Box`](../docs/DOLLAR_REFERENCE.md#ref-box) · [`mod/hooks/register.tsx` line 38](mod/hooks/register.tsx#L38)
- [`Text`](../docs/DOLLAR_REFERENCE.md#ref-text) · [`mod/hooks/register.tsx` line 39](mod/hooks/register.tsx#L39)

[← 01 Tool call](../01-tool-call/) · [All demos](../README.md#demos) · [03 Prompt intake →](../03-prompt-intake/)
