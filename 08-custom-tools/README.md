# 08 Custom tools: "Tools that look at the model"

[← 07 @-mentions and reminders](../07-mentions-reminders/) · [All demos](../README.md#demos) · [09 Slash commands and settings rows →](../09-commands-settings/)

Give the model new tools that run inside the session.

## What you will see

You ask: "How full is your context? Use your tools." The model calls `my_context` and `my_cost`. Their results show the real fill of the context window and the cost so far.

Then you ask: "Can you read all files in docs/ at once without trouble?" The model calls `my_context` with `path: "docs"`. The tool sizes the folder, compares it to the room left, and says to read it in parts. The model follows that.

![recording](recording.svg)

## What to look at

1. The tool rows read `mirror - my_context (MCP)` and `mirror - my_cost (MCP)`. They are listed under the mod's name.
2. First result: `context: 34060 of 1000000 tokens used (3%). room left: 965940 tokens.` The model never counted this. The mod read it from the session.
3. Second result: `cost so far: $0.0001 (estimate, not the bill).`
4. Third result, for `path: "docs"`: `docs/ is about 212547 tokens. More than 15% of the room left. Read it in parts, one file at a time.`
5. The model's answer repeats that advice: "No, not all at once", then a plan to read one file at a time.

After each turn the recording presses `ctrl+o` for a few seconds, so the tool result is on screen.

## Plain Claude Code vs with this mod

- Plain: new tools come from an MCP server, a separate process. It has no access to the session, so it cannot know how full the window is or what the session cost. The model guesses its own context fill.
- With the mod: the tool is code in the mod. It runs inside the session and calls [`$.session.usage()`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-usage). The model reads the real number, and the mod adds a verdict for the folder it asks about.
- The tool still looks like any MCP tool to the model. Its name is `mcp__mirror__my_context`.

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
    box rgba(76, 175, 80, 0.18) Session numbers
        participant S as 💾 Session numbers
    end
    box rgba(156, 39, 176, 0.18) Model
        participant Mo as 🧠 Model
    end
    CC->>M: 1. the session opens - session.start
    M->>CC: 2. the mod adds two tools for the model - $.tool.register
    CC->>M: 3. Claude Code asks for each tool description - tool.describe
    M->>S: 4. the mod reads the context and cost numbers - $.session.usage
    S-->>M: 5. tokens, percent and dollars come back
    M-->>CC: 6. the description with the percent filled in
    CC->>Mo: 7. the model gets the tool list
    Mo->>CC: 8. the model calls my_context and my_cost
    CC->>M: 9. Claude Code asks the mod to run them - tool.run
    M->>S: 10. the mod reads the numbers again - $.session.usage
    M-->>CC: 11. the mod answers with text, no real program runs
    CC->>Mo: 12. the model reads the answers
    CC->>M: 13. the turn ends - turn.complete
    M->>CC: 14. the mod says descriptions are out of date - $.ui.invalidate
    Note over M: the tools exist only in the mod
```

<details>
<summary>Step by step</summary>

1. The session opens and the mod's start hook runs. [`session.start`](../docs/DOLLAR_REFERENCE.md#event-group-session)
2. The mod adds two tools that did not exist before, `my_context` and `my_cost`. [`$.tool.register`](../docs/DOLLAR_REFERENCE.md#noun-tool)
3. Before the model sees a tool, Claude Code asks the mod for its description. [`tool.describe`](../docs/DOLLAR_REFERENCE.md#event-group-tool)
4. The mod reads the live numbers of this session: tokens used, percent full and cost. [`$.session.usage`](../docs/DOLLAR_REFERENCE.md#noun-session)
5. The numbers come back.
6. The mod writes the percent into the description, such as "Right now: 12% full". The model sees it before it decides to call.
7. The model gets the tool list with those descriptions.
8. The model calls both tools.
9. There is no program behind them, so Claude Code asks the mod to run them. [`tool.run`](../docs/DOLLAR_REFERENCE.md#event-group-tool)
10. The mod reads the numbers again. [`$.session.usage`](../docs/DOLLAR_REFERENCE.md#noun-session)
11. The mod returns text, for example how many tokens are used and how much room is left.
12. The model reads the answers.
13. When a turn ends, the mod is told. [`turn.complete`](../docs/DOLLAR_REFERENCE.md#event-group-turn)
14. The mod tells Claude Code to ask for the descriptions again, so the next one shows the new percent. [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#noun-ui)

</details>

`my_context` tells the model how full its context window is, and can size a folder in tokens before the model reads it. `my_cost` tells the model what the session has cost so far, as an estimate.

The mod registers tools that have no program behind them. When the model calls one, the mod answers from the live session numbers. It also rewrites each description after every turn, so the model sees the current fill before it decides to call.

## How it works

- Call [`$.tool.register({ name, description, inputSchema, isDeferred: false })`](../docs/DOLLAR_REFERENCE.md#ref-dollar-tool-register) at [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start). The hook awaits it, so the tools are listed from turn one. `isDeferred: false` puts the schema in the prompt, so the model does not need a tool search first.
- Event [`tool.run`](../docs/DOLLAR_REFERENCE.md#ref-tool-run), matched to `mcp__mirror__my_context`: runs when the model calls the tool. The hook returns `{ result }`. The result must be a string for these tools. An object was rejected by the output check in the first try.
- Call [`$.session.usage()`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-usage): gives `context.tokens`, `context.window`, `context.percent` and `cost.usd`.
- Call [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run) sizes the folder (`cat docs/* | wc -c`, divided by 4 for tokens).
- Event [`tool.describe`](../docs/DOLLAR_REFERENCE.md#ref-tool-describe): rewrites the description with the current fill (`Right now: 3% full.`). [`turn.complete`](../docs/DOLLAR_REFERENCE.md#ref-turn-complete) calls [`$.ui.invalidate('tool.describe')`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-invalidate) so it is asked again.

Key lines in `mod/hooks/register.tsx`:

```tsx
on('tool.run', { tool: 'mcp__mirror__my_context' }, async ($, e) => {
  const text = await context($, (e as any).path)
  return { result: text }
})
```

`context`, `cost` and `live` take `$`. The API needs such helpers at the top level of the module, outside the hooks.

Two limits, said plainly:

- The "15% of the room left" rule is the mod's own choice. The folder would fit in this 1,000,000 token window. The rule is a budget: do not spend a large share of the window on one read.
- The live description is not visible in the recording. A changed description waits for a new thread or a compaction, unless the answer carries `breakPromptCache: true`, which rewrites the prompt cache. The demo does not use that flag. The model learns the live numbers from the tool results.

## Try it

Copy `seed/` into a new folder. It has five files in `docs/` (about 170 KB each, made-up text) and a settings file that allows the two tools. Then start Claude Code there:

```
claude --plugin-dir ./08-custom-tools/mod
```

Ask: "How full is your context? Use your tools."

## Limits

- The model words its own comments, so the text around the tool results can differ in a new recording.

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x44. To record again: `python3 runner/record.py 08-custom-tools --rows 44`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`tool.run`](../docs/DOLLAR_REFERENCE.md#ref-tool-run) · [`mod/hooks/register.tsx` line 43](mod/hooks/register.tsx#L43)
- [`tool.describe`](../docs/DOLLAR_REFERENCE.md#ref-tool-describe) · [`mod/hooks/register.tsx` line 53](mod/hooks/register.tsx#L53)
- [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start) · [`mod/hooks/register.tsx` line 34](mod/hooks/register.tsx#L34)
- [`turn.complete`](../docs/DOLLAR_REFERENCE.md#ref-turn-complete) · [`mod/hooks/register.tsx` line 56](mod/hooks/register.tsx#L56)
- [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-invalidate) · [`mod/hooks/register.tsx` line 56](mod/hooks/register.tsx#L56)
- [`$.session.usage`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-usage) · [`mod/hooks/register.tsx` line 10](mod/hooks/register.tsx#L10)
- [`$.tool.register`](../docs/DOLLAR_REFERENCE.md#ref-dollar-tool-register) · [`mod/hooks/register.tsx` line 35](mod/hooks/register.tsx#L35)
- [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run) · [`mod/hooks/register.tsx` line 15](mod/hooks/register.tsx#L15)

[← 07 @-mentions and reminders](../07-mentions-reminders/) · [All demos](../README.md#demos) · [09 Slash commands and settings rows →](../09-commands-settings/)
