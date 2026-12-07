# 43 Big-read guard: "One size check before a giant read"

[← 42 Auto test after edit](../42-auto-test-after-edit/) · [All demos](../README.md#demos) · [44 Settings reach →](../44-settings-reach/)

A hook on `Read` compares the file size to the room left in the context window, and cuts a read that is too big.

## What you will see

You ask the model to read `big.log`, a 30,000-line log of about 2.4 MB (made at record time in `/tmp/demo-*`). The mod catches the `Read`. It returns the first 200 and last 200 lines and a note: "truncated, about 469085 tokens, ask for a range". The model reads that note.

Then you ask for lines 15000 to 15004. The call has a range, so the mod lets it through. The model gets those five lines.

![recording](recording.svg)

## What to look at

1. The first `Read` row says `Read 402 lines`, not 30,000. The file has about 469,000 tokens. Those would be nearly half of the window.
2. The model says it saw only the first and last part, and that the read guard truncated the file.
3. The band above the prompt reads `[read-guard] context 5% full | kept out of the window: ~469085 tokens`. The window stayed small.
4. The second `Read` has `offset` and `limit`. It shows `lines 15000-15004` and `Read 5 lines`. The guard does not touch a read that asks for a range.

After each turn the recording presses `ctrl+o` for a few seconds, so the tool result is on screen.

## Plain Claude Code vs with this mod

- Plain: a `Read` of a huge file goes through at once. One giant read can fill most of the window, and the session slows down, costs more, and forgets earlier work. Claude Code has a size limit of its own, but it does not know how much room is left in this session.
- With the mod: the hook reads [`$.session.usage()`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-usage) and the file size. It cuts the read before the file reaches the window. The model gets a hint how to ask for the part it needs.
- The core is one hook. The band is only there to make the saving visible.

## Behind the scenes

How to read this: time runs top to bottom. Each coloured column is one actor. Arrows are messages; the step numbers match the list below.

```mermaid
sequenceDiagram
    box rgba(33, 150, 243, 0.18) Claude Code
        participant CC as 🖥️ Claude Code
    end
    box rgba(255, 152, 0, 0.18) The mod
        participant M as 🔌 The mod
    end
    box rgba(76, 175, 80, 0.18) Disk and session
        participant D as 💾 File and session numbers
    end
    box rgba(156, 39, 176, 0.18) Model
        participant Mo as 🧠 Model
    end
    Mo->>CC: 1. the model calls Read on big.log
    CC->>M: 2. Claude Code asks the mod first - tool.call
    M->>D: 3. the mod reads the file size - $.fs.stat
    M->>D: 4. the mod reads the room left - $.session.usage
    alt small, or the call has a range
        M->>CC: 5a. next passes the call on unchanged
        CC->>Mo: 6a. the model gets the file text
    else too big
        M->>D: 5b. the mod cuts head and tail - $.process.run
        M-->>CC: 6b. the mod answers with 400 lines and the hint
        CC->>Mo: 7b. the model reads the hint
        M->>CC: 8b. the band shows the saving - $.ui.invalidate
    end
    Note over M: the file never enters the window
```

<details>
<summary>Step by step</summary>

1. The model calls `Read` on `big.log`, with no range.
2. Before the tool runs, Claude Code asks the mod. [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call)
3. The mod asks for the size of the file. [`$.fs.stat`](../docs/DOLLAR_REFERENCE.md#ref-dollar-fs-stat)
4. The mod reads the tokens used and the window size. [`$.session.usage`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-usage)
5. a. A small file, or a call with `offset` or `limit`: the mod calls `next(e)` and the read runs as usual.
5. b. A file above 10% of the room left: the mod runs `head` and `tail` on it. [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run)
6. b. The mod returns its own result and does not call `next`. The real `Read` never runs.
7. b. The model reads the 400 lines and the note, and can ask for a range.
8. b. The mod stores the saving and asks for a redraw of the band. [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-invalidate)

</details>

The mod sits in front of one tool and decides on facts the model does not have: the size on disk and the room left. It does not call the model. A `.catch` lets the read go on as plain Claude Code would do if the guard fails.

## How it works

- Event [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call), matched to `Read`: runs before the read. Not calling `next(e)` means the real read does not run.
- Call [`$.fs.stat`](../docs/DOLLAR_REFERENCE.md#ref-dollar-fs-stat): gives the file size in bytes.
- Call [`$.session.usage()`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-usage): gives `context.tokens` and `context.window`. The room left is the difference.
- Call [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run): `head -n 200` and `tail -n 200`.
- Event [`turn.complete`](../docs/DOLLAR_REFERENCE.md#ref-turn-complete) and [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-invalidate) keep the band's context number current. [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) draws it above the prompt.

Key lines in `mod/hooks/register.tsx`:

```tsx
on('tool.call', { tool: 'Read' }, async ($, e, next) => {
  if (e.offset !== undefined || e.limit !== undefined) return next(e) // a range was asked for
  const stat = await $.fs.stat(e.file_path)
  const { context: c } = await $.session.usage()
  const need = Math.round(stat.size / 4)
  if (need < (c.window - c.tokens) * 0.10) return next(e)
  // ... head + tail, then return the cut text with the hint
})
```

The result of a `Read` must have the shape Claude Code expects: an object with `type: 'text'` and a `file` with `content`. A plain string was refused by the output check in the first try.

## Try it

Make a big file and start Claude Code next to it:

```
python3 -c "
for i in range(30000): print('%05d INFO request ok user=%d path=/api/v1/items latency=%dms' % (i, i % 97, i % 313))" > big.log
claude --plugin-dir ./43-big-read-guard/mod
```

Ask: "Read the file big.log with the Read tool, no offset and no limit." Then: "Read big.log again, offset 15000 and limit 5."

## Limits

- The token count is size divided by 4. This is a rough guess for English text and code. A file of other text can have more tokens per byte. The number in the hint is approximate, not counted.
- The 10% share and the 200 lines at each end are the mod's own choices. Change `SHARE` and `EDGE` to fit.
- Only `Read` is guarded. A `cat big.log` in `Bash` is not, and neither is a read of a whole folder.
- The model words its own comments, so the text around the tool results can differ in a new recording.

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x44. To record again: `python3 runner/record.py 43-big-read-guard --rows 44`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) · [`mod/hooks/register.tsx` line 19](mod/hooks/register.tsx#L19)
- [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) · [`mod/hooks/register.tsx` line 14](mod/hooks/register.tsx#L14)
- [`turn.complete`](../docs/DOLLAR_REFERENCE.md#ref-turn-complete) · [`mod/hooks/register.tsx` line 33](mod/hooks/register.tsx#L33)
- [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-invalidate) · [`mod/hooks/register.tsx` line 14](mod/hooks/register.tsx#L14)
- [`$.ui.resolve`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-resolve) · [`mod/hooks/register.tsx` line 40](mod/hooks/register.tsx#L40)
- [`$.session.usage`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-usage) · [`mod/hooks/register.tsx` line 12](mod/hooks/register.tsx#L12)
- [`$.fs.stat`](../docs/DOLLAR_REFERENCE.md#ref-dollar-fs-stat) · [`mod/hooks/register.tsx` line 21](mod/hooks/register.tsx#L21)
- [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run) · [`mod/hooks/register.tsx` line 26](mod/hooks/register.tsx#L26)
- [`AbovePrompt`](../docs/DOLLAR_REFERENCE.md#ref-aboveprompt) · [`mod/hooks/register.tsx` line 36](mod/hooks/register.tsx#L36)
- [`Box`](../docs/DOLLAR_REFERENCE.md#ref-box) · [`mod/hooks/register.tsx` line 42](mod/hooks/register.tsx#L42)
- [`Text`](../docs/DOLLAR_REFERENCE.md#ref-text) · [`mod/hooks/register.tsx` line 43](mod/hooks/register.tsx#L43)

[← 42 Auto test after edit](../42-auto-test-after-edit/) · [All demos](../README.md#demos) · [44 Settings reach →](../44-settings-reach/)
