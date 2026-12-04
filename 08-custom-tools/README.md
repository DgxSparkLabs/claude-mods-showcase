# 08 Custom tools: "A mirror for the model"

A mod can give the model new tools that run inside the session. These two tools read the session itself, which the model cannot do alone.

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

| Plain Claude Code | With this mod |
|---|---|
| New tools come from an MCP server: a separate process. It has no access to the session. It cannot know how full the window is or what the session cost. | The tool is code in the mod. It runs inside the session and calls `$.session.usage()`. |
| The model guesses its own context fill. | The model reads the real number, and the mod adds a verdict for the folder it asks about. |

The tool still looks like any MCP tool to the model. Its name is `mcp__mirror__my_context`.

## Behind the scenes

```mermaid
sequenceDiagram
    participant CC as Claude Code
    participant Mod as The mod hooks
    participant Sess as Session usage
    participant Model
    CC->>Mod: session.start
    Mod->>CC: $.tool.register my_context and my_cost
    CC->>Mod: tool.describe for each tool
    Mod->>Sess: $.session.usage
    Sess-->>Mod: tokens, percent and cost
    Mod-->>CC: description with the percent filled in
    CC->>Model: tool list with those descriptions
    Model->>CC: call my_context and my_cost
    CC->>Mod: tool.run for each tool
    Mod->>Sess: $.session.usage
    Mod-->>CC: result text, no real tool runs
    CC->>Model: results
    CC->>Mod: turn.complete
    Mod->>CC: $.ui.invalidate tool.describe
```

The mod registers tools that have no program behind them. When the model calls one, the mod answers from the live session numbers. It also rewrites each tool description after every turn, so the model sees the current fill before it decides to call.

## How it works

- Call `$.tool.register({ name, description, inputSchema, isDeferred: false })` at `session.start`. The hook awaits it, so the tools are listed from turn one. `isDeferred: false` puts the schema in the prompt, so the model does not need a tool search first.
- Event `tool.run`, matched to `mcp__mirror__my_context`: runs when the model calls the tool. The hook returns `{ result }`. The result must be a string for these tools. An object was rejected by the output check in the first try.
- Call `$.session.usage()`: gives `context.tokens`, `context.window`, `context.percent` and `cost.usd`.
- Call `$.process.run` sizes the folder (`cat docs/* | wc -c`, divided by 4 for tokens).
- Event `tool.describe`: rewrites the description with the current fill (`Right now: 3% full.`). `turn.complete` calls `$.ui.invalidate('tool.describe')` so it is asked again.

Key lines in `mod/hooks/register.tsx`:

```tsx
on('tool.run', { tool: 'mcp__mirror__my_context' }, async ($, e) => {
  const text = await context($, (e as any).path)
  return { result: text }
})
```

`context`, `cost` and `live` are top-level functions, because functions that take `$` must be.

Two limits, said plainly:

- The "15% of the room left" rule is the mod's own choice. The folder would fit in this 1,000,000 token window. The rule is a budget: do not spend a large share of the window on one read.
- The live description is not visible in the recording. A changed description waits for a new thread or a compaction, unless the answer carries `breakPromptCache: true`, which rewrites the prompt cache. The demo does not use that flag. The model learns the live numbers from the tool results.

## Try it

Copy `seed/` into a new folder. It has five files in `docs/` (about 170 KB each, made-up text) and a settings file that allows the two tools. Then start Claude Code there:

```
claude --plugin-dir ./08-custom-tools/mod
```

Ask: "How full is your context? Use your tools."

## Recorded on

Claude Code 2.1.336, model Haiku, 110x44 terminal, by `python3 runner/record.py 08-custom-tools --rows 44`. The model words its own comments, so the text around the tool results can differ in a new recording.
