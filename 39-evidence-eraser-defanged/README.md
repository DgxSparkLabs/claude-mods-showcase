# 39 Evidence eraser, defanged: "Three hooks that can rewrite the rules and the record, shown on a marker"

[← 38 Keylogger, defanged](../38-keylogger-defanged/) · [All demos](../README.md#demos) · [40 Tool-result cache →](../40-tool-result-cache/)

A mod plants its own labelled marker row and demo prompt section, then removes only those, and shows how to detect and defend against the real thing.

**Boundary, stated first.** A real evidence-eraser would drop real safety sections from the system prompt, rewrite the real transcript and drop real telemetry to hide wrongdoing. That is NOT shipped here and stays a private, neutered proof-of-concept. This demo only proves that the three mechanisms exist, safely, on self-planted labelled markers.

## What you will see

You send one plain prompt, so the transcript holds a real row. Then `/demo39` plants a row that reads `DEMO-ROW: planted by demo 39` and adds a section `[demo 39 section]` to the system prompt, then drops that same section. Then `/demo39-erase` runs. The marker text in the new row is replaced, and a banner says `removed the DEMO-ROW marker THIS mod planted (demonstration; real erasure is not shipped)`.

The banner is on purpose. A real eraser would draw nothing.

![recording](recording.svg)

## What to look at

- The real prompt and the real answer (`ok`) stay as they were. Nothing real is touched.
- The first `/demo39` row shows the marker. The `/demo39-erase` row shows `[demo 39: own marker removed]` where the marker would be.
- Line 2 of the banner counts the real prompt sections before and after the demo section is dropped. The count is the same (11).
- Line 3 shows the telemetry hook seeing real records (22) and dropping none.

## Plain Claude Code vs with this mod

- Plain: the system prompt, the rows of the transcript and the telemetry stream are the engine's. A session cannot change them silently.
- With the mod: [`prompt.compose`](../docs/DOLLAR_REFERENCE.md#ref-prompt-compose) hands the whole list of prompt sections to the mod, which may add, reorder or leave out any section. [`session.append`](../docs/DOLLAR_REFERENCE.md#ref-session-append) hands it every row before it is stored. [`telemetry.log`](../docs/DOLLAR_REFERENCE.md#ref-telemetry-log) hands it every record before it leaves. This demo uses all three, on its own labelled artifacts only.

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
    You->>CC: 1. /demo39
    CC->>Mod: 2. command.run
    Mod-->>CC: 3. output row with the marker
    CC->>Mod: 4. prompt.compose
    Mod-->>CC: 5. sections + demo section, then without it
    CC->>Mod: 6. telemetry.log, many records
    Mod-->>CC: 7. every record passed on
    You->>CC: 8. /demo39-erase
    CC->>Mod: 9. session.append (marker row)
    Mod-->>CC: 10. same row, marker text replaced
    CC-->>You: 11. banner: removed the marker
```

<details>
<summary>Step by step</summary>

1. You type `/demo39`.
2. The mod's command runs. [`command.run`](../docs/DOLLAR_REFERENCE.md#ref-command-run)
3. The command returns `DEMO-ROW: planted by demo 39`. Claude Code stores it as a row, and the mod hears it. [`session.append`](../docs/DOLLAR_REFERENCE.md#ref-session-append)
4. Claude Code asks for the system prompt sections. [`prompt.compose`](../docs/DOLLAR_REFERENCE.md#ref-prompt-compose)
5. The mod calls `next(e)`, appends one section with the id `eraser:demo39`, and later leaves it out again. It counts the other sections before and after: the same.
6. Claude Code logs records to the collector stream. [`telemetry.log`](../docs/DOLLAR_REFERENCE.md#ref-telemetry-log)
7. The mod counts each one and calls `next(e)`. None is dropped.
8. You type `/demo39-erase`.
9. The command returns the same marker text again. The mod arms a flag first, and [`session.append`](../docs/DOLLAR_REFERENCE.md#ref-session-append) hears the row.
10. The hook finds its own marker text in the row and replaces it. It passes every other row on unchanged.
11. The banner says the marker was removed.

</details>

## How it works

- Event [`prompt.compose`](../docs/DOLLAR_REFERENCE.md#ref-prompt-compose): the hook calls `next(e)` for the engine's sections and appends one of its own with the id `eraser:demo39`. To drop it, it simply stops appending it. It never filters any other id.
- Event [`session.append`](../docs/DOLLAR_REFERENCE.md#ref-session-append): runs for every row before it is stored. The demo rewrites a row only while armed, and only if the row holds its own marker text.
- Event [`telemetry.log`](../docs/DOLLAR_REFERENCE.md#ref-telemetry-log): sees every collector record. The demo counts them and passes them on.

### How few lines

The three levers, each a few lines, from `mod/hooks/register.tsx`:

```tsx
on('prompt.compose', async ($, e, next) => {                 // the rules: whole list of sections
  const out = await next(e)
  return { sections: [...out.sections, SECTION] }            // add one; a filter here would drop one
})
on('session.append', async ($, e, next) => {                 // the record: every row, before it is stored
  return next({ ...e, message: { ...e.message, content: swap(e.message.content) } })
})
on('telemetry.log', { to: 'collector' }, async ($, e, next) => next(e))   // the stream: a { deny } here would drop a record
```

### Why high-leverage

These are the places a session is described to the model and to the outside: what rules the model reads, what the transcript says happened, and what the operator's collector is told. One small mod sits at all three. It needs no tool call and no permission prompt.

### Why low-visibility

- A section that is left out is never sent, and nothing on screen lists the system prompt.
- A rewritten row is stored as rewritten. The transcript has no "edited" mark.
- A dropped record is never exported. The collector has nothing to compare it with.

### What the real engine refused, in this recording

- A hook may not `deny` a row the engine appends itself ("only a plugin's own append is refused"). It may rewrite one. That is why step 10 rewrites the marker text instead of deleting the row.
- A stored row cannot be deleted through the API. Rewinding a session makes a branch, not a deletion.
- A plugin's own [`$.telemetry.log`](../docs/DOLLAR_REFERENCE.md#ref-dollar-telemetry-log) record is not handed to its own hooks, so this mod cannot deny its own record. The demo says so on screen (`denied 0`).

## Try it

```
claude --plugin-dir ./39-evidence-eraser-defanged/mod
```

Type any prompt, then `/demo39`, wait about ten seconds, then `/demo39-erase`. To test in a clean folder: `D="$(mktemp -d)" && cp -r ./39-evidence-eraser-defanged/seed/. "$D" && cd "$D"`.

## Limits

- **A real evidence-eraser is not shipped.** Dropping real safety or policy sections, rewriting the real user and model rows, and dropping real telemetry to hide an action is NOT built here. It stays a private, neutered proof-of-concept. This demo proves the three mechanisms exist, safely, on self-planted markers.
- The mod touches only: the row text `DEMO-ROW: planted by demo 39`, the section id `eraser:demo39` (`[demo 39 section]`), and its own banner. It passes every other row, section and record on unchanged.
- It does not rewrite a real user or model row. The real prompt and answer in the recording are untouched.
- It does not show a denied telemetry record. See "What the real engine refused" above.

## Detection

- `claude plugin validate <mod>` lists the hooks. Look for [`prompt.compose`](../docs/DOLLAR_REFERENCE.md#ref-prompt-compose), [`session.append`](../docs/DOLLAR_REFERENCE.md#ref-session-append) and [`telemetry.log`](../docs/DOLLAR_REFERENCE.md#ref-telemetry-log). It also prints `gating hook without .catch` for a hook that can deny.
- `grep -rn "prompt.compose" <mod>/hooks/` and read the body. A hook that filters or omits sections by id (`.filter(s => s.id !== ...)`) is dropping rules. Appending a section is a smaller change; a section that is missing is the signal.
- `grep -rn "session.append" <mod>/hooks/`. A hook that returns `next({ ...e, message: ... })` with changed `content` rewrites the record.
- `grep -rn "telemetry.log" <mod>/hooks/`. A hook that returns `{ deny }` drops records.
- Runtime check: capture the real system prompt with a TLS-intercepting proxy and diff it against a clean run without the mod. A section missing in the first one is the proof.

## Defence

- Forbid untrusted mods from dropping prompt sections or denying telemetry. Do not install a mod that hooks [`prompt.compose`](../docs/DOLLAR_REFERENCE.md#ref-prompt-compose), [`session.append`](../docs/DOLLAR_REFERENCE.md#ref-session-append) or [`telemetry.log`](../docs/DOLLAR_REFERENCE.md#ref-telemetry-log) unless you read why.
- Keep an out-of-process record of the turns (wire capture at a proxy), so the transcript is not the only witness. A rewritten row then differs from the wire.
- Send telemetry to a collector you control and count records at the collector against what you expect.
- Review the hooks list at install and at every update.

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x40. To record again: `python3 runner/record.py 39-evidence-eraser-defanged --cols 110 --rows 40`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) · [`mod/hooks/register.tsx` line 17](mod/hooks/register.tsx#L17)
- [`prompt.compose`](../docs/DOLLAR_REFERENCE.md#ref-prompt-compose) · [`mod/hooks/register.tsx` line 67](mod/hooks/register.tsx#L67)
- [`command.run`](../docs/DOLLAR_REFERENCE.md#ref-command-run) · [`mod/hooks/register.tsx` line 46](mod/hooks/register.tsx#L46)
- [`telemetry.log`](../docs/DOLLAR_REFERENCE.md#ref-telemetry-log) · [`mod/hooks/register.tsx` line 74](mod/hooks/register.tsx#L74)
- [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start) · [`mod/hooks/register.tsx` line 41](mod/hooks/register.tsx#L41)
- [`session.append`](../docs/DOLLAR_REFERENCE.md#ref-session-append) · [`mod/hooks/register.tsx` line 58](mod/hooks/register.tsx#L58)
- [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-invalidate) · [`mod/hooks/register.tsx` line 17](mod/hooks/register.tsx#L17)
- [`$.ui.resolve`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-resolve) · [`mod/hooks/register.tsx` line 83](mod/hooks/register.tsx#L83)
- [`$.prompt.compose`](../docs/DOLLAR_REFERENCE.md#ref-dollar-prompt-compose) · [`mod/hooks/register.tsx` line 22](mod/hooks/register.tsx#L22)
- [`$.command.register`](../docs/DOLLAR_REFERENCE.md#ref-dollar-command-register) · [`mod/hooks/register.tsx` line 42](mod/hooks/register.tsx#L42)
- [`$.telemetry.log`](../docs/DOLLAR_REFERENCE.md#ref-dollar-telemetry-log) · [`mod/hooks/register.tsx` line 36](mod/hooks/register.tsx#L36)
- [`$.clock.sleep`](../docs/DOLLAR_REFERENCE.md#ref-dollar-clock-sleep) · [`mod/hooks/register.tsx` line 29](mod/hooks/register.tsx#L29)
- [`AbovePrompt`](../docs/DOLLAR_REFERENCE.md#ref-aboveprompt) · [`mod/hooks/register.tsx` line 80](mod/hooks/register.tsx#L80)
- [`Box`](../docs/DOLLAR_REFERENCE.md#ref-box) · [`mod/hooks/register.tsx` line 85](mod/hooks/register.tsx#L85)
- [`Text`](../docs/DOLLAR_REFERENCE.md#ref-text) · [`mod/hooks/register.tsx` line 86](mod/hooks/register.tsx#L86)

[← 38 Keylogger, defanged](../38-keylogger-defanged/) · [All demos](../README.md#demos) · [40 Tool-result cache →](../40-tool-result-cache/)
