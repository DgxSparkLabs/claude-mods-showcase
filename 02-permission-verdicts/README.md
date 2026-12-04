# 02 Permission verdicts: Edit allowance

## What you will see

The session starts with an allowance of 14 changed lines. Each Edit spends some of it. A bar above the prompt shows what is left. While there is allowance, the mod answers "allow" and no prompt appears. When it runs out, the mod answers "ask" and Claude Code shows its permission dialog, with the mod's reason in it.

![recording](recording.svg)

## What to look at

- First turn: six one-line docstrings go in with no prompt. The bar above the prompt drains.
- Second turn: type hints cost two lines each (one line removed, one added). The first edits run without a prompt.
- Near the end of the second turn the bar is empty. The next edit stops at a dialog: "Hook tool.check requires confirmation for this edit: allowance spent: 16 of 14 lines [plugin:edit-allowance]".
- The driver presses `1` (Yes). The edit runs. A second edit asks the same way, and is allowed the same way.

## Plain Claude Code vs with this mod

Plain Claude Code decides from rules: a tool name and a pattern, such as `Edit(*.py)`. A rule cannot count. It cannot say "the first 14 lines are free, the rest need a person".

With this mod the verdict comes from live state: a counter the mod keeps while the session runs. Any number the mod can count can change the verdict.

## Behind the scenes

```mermaid
sequenceDiagram
    participant Model
    participant CC as Claude Code
    participant Mod as The mod hooks
    participant State as Counter atom
    actor You
    Model->>CC: Edit call
    CC->>Mod: tool.check for Edit
    Mod->>State: read spent lines
    State-->>Mod: lines used so far
    alt used plus this edit is 14 or less
        Mod-->>CC: decision allow
    else over the allowance
        Mod-->>CC: decision ask with reason
        CC->>You: permission dialog shows the reason
        You-->>CC: press 1 for Yes
    end
    CC->>Mod: tool.call for Edit
    Mod->>CC: next runs the edit
    CC-->>Mod: result
    Mod->>State: update spent by lines of the edit
    CC->>Mod: ui.render AbovePrompt
    Mod->>State: read spent
    Mod-->>CC: draws the allowance bar
```

The mod splits one decision across three hooks that share a counter. `tool.check` decides, `tool.call` spends, `ui.render` shows. The counter is mod state that lives as long as the session. The mod never calls the model, and when the check fails it asks instead of allowing.

## How it works

- `tool.check` on `Edit` runs before the permission dialog. The hook reads the lines spent so far, adds the lines of this edit, and returns `{ decision: 'allow' }` or `{ decision: 'ask', reason }`. The reason is what the dialog shows.
- `tool.call` on `Edit` calls `next(e)` to let the edit run. If it worked, it adds the edit's lines to the counter. Lines are spent only for edits that ran.
- `ui.render` on `AbovePrompt` draws the bar from the same counter.
- The counter is mod state: `atom(...)` with `read($, spent)` and `update($, spent, ...)`. Both take `$`, so they sit inside hooks. `types/index.d.ts` declares the state for the validator.

Key lines in `mod/hooks/register.tsx`:

```tsx
const total = used + linesOf(e.input)
if (total <= LIMIT) return { decision: 'allow', reason: `inside the allowance: ${total} of ${LIMIT} lines` }
return { decision: 'ask', reason: `allowance spent: ${total} of ${LIMIT} lines` }
```

The `.catch(() => ({ decision: 'ask' }))` on the check means a failed hook falls back to asking, never to allowing.

Note: the plan also named the `Ask` render site, to draw a line above the dialog. In this recording the engine reported "1 plugin line not shown" and drew nothing, so the mod does not use it. The dialog already carries the mod's reason.

## Try it

```
claude --plugin-dir ./02-permission-verdicts/mod
```

Then ask: "Add a one-line docstring to every function in util.py. Use one Edit call per function." Copy `seed/util.py` into the folder first. After that, ask for type hints. The exact point where the allowance runs out depends on the model's edits.

The recording runs in auto mode, so the dialog appears only because the mod asked.

Recorded on Claude Code 2.1.336.
