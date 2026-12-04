# 42 Auto test after edit: "Every edit is a checked edit"

[← 41 Second-opinion gate](../41-second-opinion-gate/) · [All demos](../README.md#demos) · [43 Big-read guard →](../43-big-read-guard/)

A test chip above the prompt, and a short red note to the model, after each edit.

## What you will see

You ask Claude to rename `total_price` to `order_total` in `pricing.py`. Two other files still use the old name. The moment the Edit lands, the mod runs the project's tests. Above the prompt a red chip appears: `autotest [!! 2 failed] test_checkout test_summary`. The model gets the same two names as a short note. It fixes `cart.py` and `report.py`. The chip turns green: `autotest [ok 4 passed]`. All of it happens in one turn, in seconds.

![recording](recording.svg)

## What to look at

- A yellow `[.. testing]` chip for a moment after the first Edit, then the red `[!! 2 failed]` with the two test names beside it.
- The model does not run the tests itself. It fixes the callers from the note.
- After the last fix the chip is green: `[ok 4 passed]`.
- The final answer says the pass result came from the autotest note.

## Plain Claude Code vs with this mod

- Plain: the model edits, then forgets or delays the test run. A wrong edit is found late, often in the next session.
- With the mod: every Edit and Write of a source file is followed by a test run. The wrong edit is found in seconds, while the model still has the file in mind.
- The person sees one chip, not a wall of test output.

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
        participant Tool as 🛠️ Edit and the test command
    end
    box rgba(0, 188, 212, 0.18) Screen
        participant Screen as 🖼️ Screen
    end
    You->>CC: 1. rename a function
    CC->>Mod: 2. the Edit is allowed and about to run - tool.run
    Mod->>Tool: 3. let the Edit run - next
    Tool-->>Mod: 4. edit done
    Mod->>CC: 5. show a testing chip - $.ui.invalidate
    Mod->>Tool: 6. run the test command - $.process.run
    Tool-->>Mod: 7. exit code and output
    Mod->>CC: 8. answer with the Edit result plus a note - context
    CC->>Mod: 9. the band needs drawing - ui.render
    Mod-->>Screen: 10. a red or green chip with the count
    Note over CC: The model reads the note on its next step and fixes the callers
    CC->>Mod: 11. the next Edit - tool.run
    Mod-->>Screen: 12. the chip turns green
```

<details>
<summary>Step by step</summary>

1. You ask the model to rename a function.
2. The model calls `Edit`. Claude Code allows it and, just before it runs, tells the mod. [`tool.run`](../docs/DOLLAR_REFERENCE.md#ref-tool-run) ([reference](../docs/DOLLAR_REFERENCE.md#event-group-tool))
3. The mod passes the call on with `next(e)`. The Edit runs as normal.
4. The Edit result comes back to the mod. If it failed, or the file is not a source file, the mod stops here.
5. The mod stores a `testing` verdict and asks Claude Code to redraw. [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-invalidate) ([reference](../docs/DOLLAR_REFERENCE.md#noun-ui))
6. The mod runs the test command and waits, at most 20 seconds. [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run) ([reference](../docs/DOLLAR_REFERENCE.md#noun-process))
7. The command answers with an exit code and its output. The mod reads the count and the names of the failed tests.
8. The mod returns the normal Edit result with one extra note, only when the tests are red (or green again). The model reads the note after the result.
9. Claude Code asks the mod what to draw above the prompt. [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) ([reference](../docs/DOLLAR_REFERENCE.md#event-group-ui), [AbovePrompt](../docs/DOLLAR_REFERENCE.md#render-site-aboveprompt))
10. The mod draws one chip: yellow while it tests, red with the count and names, green with the count.
11. The model fixes a caller with another Edit. Steps 2 to 10 run again.
12. After the last fix the chip is green and the mod adds the note "all tests pass again".

</details>

What the mod creates: a verdict (testing, red or green) kept in plugin state, one chip above the prompt, and one short note for the model.

The mod sits after the Edit and before the model's next step. It never changes the edit. It adds one fact the model did not have: whether the tests still pass.

## How it works

- Event [`tool.run`](../docs/DOLLAR_REFERENCE.md#event-group-tool) with matcher `Edit` and `Write`: runs the tool with `next(e)`, runs the tests, returns the same result plus `context`.
- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#event-group-ui) for [`AbovePrompt`](../docs/DOLLAR_REFERENCE.md#render-site-aboveprompt): draws the chip.
- Call [`$.process.run(argv, init)`](../docs/DOLLAR_REFERENCE.md#noun-process): runs the test command with a 20 second limit, no shell.
- Call [`$.ui.invalidate('ui.render')`](../docs/DOLLAR_REFERENCE.md#noun-ui): redraws the chip when the verdict changes.
- Call [`$.ui.resolve(e)`](../docs/DOLLAR_REFERENCE.md#noun-ui): gives [`Box`](../docs/DOLLAR_REFERENCE.md#ref-box) and [`Text`](../docs/DOLLAR_REFERENCE.md#ref-text) for this surface.

The whole core, in `mod/hooks/register.tsx`:

```tsx
on('tool.run', { tool: ['Edit', 'Write'] }, async ($, e, next) => {
  const out = await next(e)
  if (out.isError || !SOURCE.test(String(e.file_path))) return out
  await setVerdict($, { state: 'running', text: 'testing', names: [] })
  const v = await runTests($)
  await setVerdict($, v)
  if (v.state === 'red') return { ...out, context: [`autotest: ${v.text} after your edit: ${v.names.join(' | ')}.`] }
  return out
})
```

`setVerdict` and `runTests` take `$`. The API needs such helpers at the top level of the module, outside the hooks.

## Try it

```
claude --plugin-dir ./42-auto-test-after-edit/mod
```

Use the files in `seed/`. Ask Claude to rename `total_price` in `pricing.py`. For your own project, change `TEST_CMD` and `SOURCE` at the top of `register.tsx`.

## Limits

- The test command is a constant in the mod. The demo uses `python3 -m unittest` on a four-test project.
- The Edit call returns when the tests finish, up to 20 seconds. A slow suite slows every edit. Point the mod at a fast subset.
- It runs project commands on every edit. They cost time and CPU and run with your rights. Use a command you trust.
- The test names come from `unittest` output (`ERROR: name` and `FAIL: name`). Another runner needs another parser.
- Only `Edit` and `Write` trigger it. A change made by a Bash command is not tested.

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x44. To record again: `python3 runner/record.py 42-auto-test-after-edit --rows 44`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`tool.run`](../docs/DOLLAR_REFERENCE.md#ref-tool-run) · [`mod/hooks/register.tsx` line 28](mod/hooks/register.tsx#L28)
- [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) · [`mod/hooks/register.tsx` line 13](mod/hooks/register.tsx#L13)
- [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-invalidate) · [`mod/hooks/register.tsx` line 13](mod/hooks/register.tsx#L13)
- [`$.ui.resolve`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-resolve) · [`mod/hooks/register.tsx` line 44](mod/hooks/register.tsx#L44)
- [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run) · [`mod/hooks/register.tsx` line 18](mod/hooks/register.tsx#L18)
- [`AbovePrompt`](../docs/DOLLAR_REFERENCE.md#ref-aboveprompt) · [`mod/hooks/register.tsx` line 41](mod/hooks/register.tsx#L41)
- [`Box`](../docs/DOLLAR_REFERENCE.md#ref-box) · [`mod/hooks/register.tsx` line 47](mod/hooks/register.tsx#L47)
- [`Text`](../docs/DOLLAR_REFERENCE.md#ref-text) · [`mod/hooks/register.tsx` line 48](mod/hooks/register.tsx#L48)

[← 41 Second-opinion gate](../41-second-opinion-gate/) · [All demos](../README.md#demos) · [43 Big-read guard →](../43-big-read-guard/)
