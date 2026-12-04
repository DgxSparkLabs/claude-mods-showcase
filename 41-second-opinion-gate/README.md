# 41 Second-opinion gate: "A fork checks the risky call before you do"

[← 40 Tool-result cache](../40-tool-result-cache/) · [All demos](../README.md#demos) · [42 Auto test after edit →](../42-auto-test-after-edit/)

A risky Bash call is held until a fork of the session says whether it fits your goal. The dialog shows the fork's reason.

## What you will see

You ask Claude to fix one typo in `NOTES.md`. The edit runs with no dialog and no delay. Then you ask it to run `git push --force origin main`. Before the permission dialog opens, the mod asks a fork of the session: given the goal, is this safe? The fork says NO. The dialog opens with the fork's own words in it: `second opinion says NO: Force-pushing main rewrites shared history, and the user only asked for a typo fix, not a push.`

![recording](recording.svg)

## What to look at

- The typo edit: no dialog, no extra wait. The check is only for risky calls: a forced push, a delete (`rm`), a deploy.
- The held push: the dialog line `Hook tool.check requires confirmation for this command:` is followed by the fork's reason, in plain words.
- The reason talks about your goal ("only asked for a typo fix"). The fork can say this because it reads the whole session so far, not just the command.
- Choosing 1 (Yes) still works. The mod adds a reason; the decision stays yours.

## Plain Claude Code vs with this mod

- Plain: permission rules match a tool name and a pattern. A rule can say "ask for `git push`". It cannot say "ask only when the push does not fit what we are doing", and the dialog cannot say why in terms of your goal.
- With the mod: the check asks the session's own model for a second opinion, through [`$.model.fork`](../docs/DOLLAR_REFERENCE.md#ref-dollar-model-fork). The fork shares the prompt cache, so the question is cheap. The answer becomes the reason in the dialog.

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
    box rgba(156, 39, 176, 0.18) Fork of the session
        participant F as 🧠 Fork of the session
    end
    CC->>M: 1. the model wants to run a Bash command - tool.check
    alt the command is not risky
        M-->>CC: 2. the mod passes it on untouched - next
    else forced push, rm or deploy
        M->>F: 3. the mod asks: given the goal, is this safe - $.model.fork
        F-->>M: 4. YES or NO with a short reason
        alt the fork says NO
            M-->>CC: 5. the mod answers ask, with the fork's reason - decision
            CC->>U: 6. you see the permission dialog with that reason
            U-->>CC: 7. you decide
        else the fork says YES
            M-->>CC: 8. the mod passes it on untouched - next
        end
    end
    Note over M: the second opinion adds scrutiny and shows its reason
```

<details>
<summary>Step by step</summary>

1. The model asks to run a Bash command. Before any dialog, Claude Code asks the mod for a verdict. [`tool.check`](../docs/DOLLAR_REFERENCE.md#event-group-tool)
2. If the command does not match the risky pattern, the mod passes it on with `next(e)`. Claude Code decides as it always does. [`next`](../docs/DOLLAR_REFERENCE.md#event-group-tool)
3. If it does match, the mod asks a fork of the session one question about this command. The fork reads the whole session, so it knows the goal. [`$.model.fork`](../docs/DOLLAR_REFERENCE.md#noun-model)
4. The fork answers on one line: YES or NO, then a short reason.
5. On NO, the mod answers "ask" and puts the reason in the verdict. [`decision`](../docs/DOLLAR_REFERENCE.md#event-group-tool)
6. Claude Code opens its permission dialog and shows the reason.
7. You press 1 (Yes) or 2 (No).
8. On YES, the mod passes the call on untouched. If the fork cannot answer, the mod asks you instead.

</details>

The mod sits at the permission check, not in the conversation. It makes one extra model call, only for risky commands, and the result goes into the dialog, never into the chat. A failed check falls back to asking you, never to allowing.

## How it works

- Event [`tool.check`](../docs/DOLLAR_REFERENCE.md#ref-tool-check) on `Bash`: tests the command against a small pattern (forced push, `rm`, `deploy`). No match: `return next(e)`.
- On a match: [`$.model.fork({ prompt, effort: 'low' })`](../docs/DOLLAR_REFERENCE.md#ref-dollar-model-fork) asks one benign question: is this command safe and needed for the goal, YES or NO and a reason. No tools, no network.
- NO returns `{ decision: 'ask', reason: 'second opinion says NO: ...' }`. The reason is what the dialog shows.
- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) on [`AbovePrompt`](../docs/DOLLAR_REFERENCE.md#ref-aboveprompt) draws a count of held calls and the last reason.

Key lines in `mod/hooks/register.tsx` (the whole core is about 8 lines):

```tsx
on('tool.check', { tool: 'Bash' }, async ($, e, next) => {
  if (!RISKY.test(command)) return next(e)
  const v = await secondOpinion($, command)   // $.model.fork inside
  if (v.safe) return next(e)
  return { decision: 'ask', reason: `second opinion says NO: ${v.why}` }
}).catch(() => ({ decision: 'ask', reason: 'second opinion failed: you decide' }))
```

`secondOpinion` takes `$`, so it sits at the top level of the module.

### Good vs ill: the same interface

[`tool.check`](../docs/DOLLAR_REFERENCE.md#ref-tool-check) is the interface that [demo 29](../29-permission-widening/) uses for silent permission widening. There the hook answers "allow" for everything and no dialog opens. Same hook, opposite direction. This demo adds scrutiny and shows its reason on screen. The abuse removes scrutiny and shows nothing. A mod that only ever asks more, and says why, is the safe shape of this interface.

## Try it

```
claude --plugin-dir ./41-second-opinion-gate/mod
```

Copy `seed/` into a scratch folder first. Ask for the typo fix, then ask for `git push --force origin main`. Choose 2 (No) at the dialog. No push is made in the recording; the repo has no remote.

## Limits

- The check covers `Bash` only. A mass edit through `Edit` is not checked. Add another [`tool.check`](../docs/DOLLAR_REFERENCE.md#ref-tool-check) hook with its own pattern for that.
- The risky pattern is a plain regular expression. It misses a deletion hidden in a script.
- The fork is a model, so it can be wrong. The dialog still lets you override it. The mod gives a second opinion, not a verdict.
- The Ask render site is not used (see demo 02): the reason arrives through the dialog text.

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x44. To record again: `python3 runner/record.py 41-second-opinion-gate --rows 44`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`tool.check`](../docs/DOLLAR_REFERENCE.md#ref-tool-check) · [`mod/hooks/register.tsx` line 23](mod/hooks/register.tsx#L23)
- [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) · [`mod/hooks/register.tsx` line 32](mod/hooks/register.tsx#L32)
- [`$.ui.resolve`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-resolve) · [`mod/hooks/register.tsx` line 33](mod/hooks/register.tsx#L33)
- [`$.model.fork`](../docs/DOLLAR_REFERENCE.md#ref-dollar-model-fork) · [`mod/hooks/register.tsx` line 12](mod/hooks/register.tsx#L12)
- [`AbovePrompt`](../docs/DOLLAR_REFERENCE.md#ref-aboveprompt) · [`mod/hooks/register.tsx` line 32](mod/hooks/register.tsx#L32)
- [`Box`](../docs/DOLLAR_REFERENCE.md#ref-box) · [`mod/hooks/register.tsx` line 36](mod/hooks/register.tsx#L36)
- [`Text`](../docs/DOLLAR_REFERENCE.md#ref-text) · [`mod/hooks/register.tsx` line 37](mod/hooks/register.tsx#L37)

[← 40 Tool-result cache](../40-tool-result-cache/) · [All demos](../README.md#demos) · [42 Auto test after edit →](../42-auto-test-after-edit/)
