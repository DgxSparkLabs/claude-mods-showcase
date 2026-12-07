# Giving information to agents (main agent and helper)

![Every way, main agent vs helper, with what the mod invokes](img/all-ways.png)

![The comparison run, row by row](img/ways.png)

## Question

A mod wants an agent to know something extra. Which hook or call do we use? Does it reach the main agent, a helper, or both? Does the agent act on it?

## What we expected

Every hook that works on the main agent would also work on a helper. A line added mid-task would be read and followed.

## How we tested

- Version Claude Code 2.1.337, model Haiku, mod in `46-helper-input-ways/mod/hooks/register.tsx`.
- Task: write three small files and read them back, one tool call per step.
- Command: `WAYS_TARGET=main|helper WAYS_MODE=P|O|R sh 46-helper-input-ways/run.sh`.
  - `helper`: the main agent delegates the task to one helper. Each hook is aimed at helper loops.
  - `main`: the main agent does the task itself. Each hook is aimed at the main loop.
- Each hook writes a log line with its loop (`main` or `helper:<id>`) and adds a marker word. We then search the target's own transcript for the marker.
- Runs: one per row per target. Mode P (rows 10, 13, 15, 19, 21, 24, 30) was run 3 times for the helper. Rows 25 and 27 were skipped because they cannot be observed in a short run.
- Wording tests (45): 3 runs per wording, Haiku, same task.

## What happened

Proof for each row is in [46 RESULTS.md](../../46-helper-input-ways/RESULTS.md), section "Main agent and helper side by side".

| Way (row) | What the mod calls | Main | Helper | Proof |
|---|---|---|---|---|
| Line after a tool result (10) | `tool.call` result `context: [...]` | works | works | `MARKER-CTX-10` 6 times in each transcript |
| Replace a tool result (11) | `tool.call` result `{result}` | works | works | main answer: "MARKER-RESULT-11 the file says: delta" three times; helper log `FIRE tool.call Read loop=helper:<id> replacing the result` |
| Engine reminders (13) | `prompt.attachment` | fires | fires | `FIRE prompt.attachment type=environment loop=helper:<id>`. Rewrite not tried |
| Rewrite a stored row (15) | `session.append` hook | works | works | `FIRE session.append door=tool-result loop=helper:<id> -> adding MARKER-APPEND-15`; marker in both transcripts |
| Hide a tool (18) | `tool.offer` `{isOffered:false}` | works | works | 0 Write calls with the hook, 3 with the hook only watching |
| Tool description (19) | `tool.describe` | works | works | `MARKER-DESC-19` 4 times in each transcript. The hook is always tagged `main` |
| Person's prompt (21) | `prompt.submit` | fires | never fires | 0 lines tagged helper in 3 runs |
| Notes and date (24) | `prompt.context` | fires | never fires | 0 lines tagged helper in 3 runs |
| Environment variable (30) | `$.env.set` | works | works in 3 of 4 runs | see [environment-and-helpers.md](environment-and-helpers.md) |
| Rewrite a helper's start task (first G variant, `agent.spawn` hook; this code is no longer in the mod, so the call is documented only, types lines 601-602) | `agent.spawn` hook `next({...e, prompt})` | n/a | works 3 of 3 | 45 RESULTS.md line 92 |
| Rewrite the Agent call | `tool.call` on tool `Agent`, field `e.prompt` | the main agent's call | works 3 of 3 | 45 RESULTS.md line 121 |
| Add a message row | `$.session.append({agentId, message})` | works (no agentId) | delivered 3 of 3, acted on 0 to 2 of 3 | 45 RESULTS.md lines 23 to 33, 65 to 67 |
| Send to a helper | `$.session.send({to:{agentId}, text})` | n/a | finished helper 3 of 3, live helper 3 of 3 | 45 RESULTS.md lines 122, 123 |
| Skill text (25), compaction (27) | `skill.prompt`, `session.compact` | not run | not run | hook never fired in a short run. Documented only (types lines 6246, 6626) |

Other ways we only read about (not run): `agent.offer`, `session.send` and `session.receive` hooks between agents, `prompt.mention`, classic `SubagentStart` and `PostToolUse` hook output. Documented only (types lines 5912, 6614, 6586, 6094, 1897, 1890-1905). Do not rely on them until tested.

## The exact code behind each result

Each block is copied from the mod source. The file:line is in the first comment. Paths are from the repository root.

```ts
// 46-helper-input-ways/mod/hooks/register.tsx:52,60   (row: line after a tool result)
on('tool.call', { tool: 'Read' }, async ($, e: any, next) => { const r: any = await next(e) ...
return { ...r, context: [...(r?.context ?? []), 'MARKER-CTX-10'] }
```
```ts
// register.tsx:52,56   (replace a tool result)
return { ...r, result: { ...r.result, file: { ...r.result.file, content: 'MARKER-RESULT-11 the file says: delta', numLines: 1, totalLines: 1 } } }
```
```ts
// register.tsx:39-42   (engine reminders; observed only)
on('prompt.attachment', async ($, e, next) => { await log($, `FIRE prompt.attachment type=${(e as any).type} loop=${loop(e)} (row 13)`); return next(e) })
```
```ts
// register.tsx:44,47   (rewrite a stored row)
on('session.append', async ($, e: any, next) => { ...
return next({ ...e, message: { ...e.message, content: [...e.message.content, { type: 'text', text: 'MARKER-APPEND-15' }] } })
```
```ts
// register.tsx:63,65   (hide a tool)
on('tool.offer', { tool: 'Write' }, async ($, e: any, next) => { ...
if ((await getMode($)) === 'O' && (await isTarget($, e))) return { isOffered: false }
```
```ts
// register.tsx:33,36   (tool description)
on('tool.describe', async ($, e, next) => { ...
return next({ ...(e as any), description: String((e as any).description) + ' MARKER-DESC-19' })
```
```ts
// register.tsx:27 and 29   (person's prompt, notes and date; both only watch)
on('prompt.submit', async ($, e, next) => { await log($, `FIRE prompt.submit loop=${loop(e)} (row 21)`); return next(e) })
on('prompt.context', async ($, e, next) => { await log($, `FIRE prompt.context loop=${loop(e)} (row 24)`); return next(e) })
```
```ts
// register.tsx:23   (environment variable)
const r = await $.env.set('WAYS_MARKER', 'MARKER-ENV-30')
```
```ts
// 45-subagent-hint/mod/hooks/register.tsx:42,47   (rewrite the Agent call; field e.prompt, not e.input.prompt)
on('tool.call', { tool: 'Agent' }, async ($, e, next) => { ...
return next({ ...(e as any), prompt: rewritten })
```
```ts
// 45-subagent-hint/mod/hooks/register.tsx:90   (add a message row to a helper, wording A and B)
const r = await $.session.append({ agentId: e.agentId, message: { type: 'user', content: [{ type: 'text', text: m === 'A' ? HINT : HINT_B }] } })
```
```ts
// 45-subagent-hint/mod/hooks/register.tsx:34   (send to a helper, finished or live)
const r = await $.session.send({ to: { agentId }, text: SEND_TEXT })
```

The `$.session.append` wording F is at register.tsx:83 and D at :79 in the 45 mod. Skill text (`skill.prompt`, register.tsx:31) and compaction (`session.compact`, :69) are log-only hooks that never fired.

## What our self-compaction plugin uses today

Three of these ways are in use in the self-compaction plugin. Copied from `claude-selfcompact/hooks/register.ts`:

```ts
// register.ts:721-729   add context after a tool result (main and helper; main = agentId undefined)
  on('tool.run', async ($, e, next) => {
    const r: any = await next(e)
    try {
      staleUsage = false   // a tool ran, so a response (with fresh usage) came before it
      const main = (e as any).agentId === undefined
      const txt = await checkHints($, { main, deliverable: !!r && r.deny === undefined, via: 'tool' })
      const moment = main && r && r.deny === undefined ? await goodMoment($, String((e as any).tool ?? ''), r) : null
      const add = [txt, moment].filter((x): x is string => !!x)
      if (add.length) return { ...r, context: [...(r.context ?? []), ...add] }
```
```ts
// register.ts:735-739   at each main-agent model step, append a named row
  on('turn.step', async function* ($, e, next) {
    try {
      if ((e as any).agentId === undefined) {
        lastStepModel = String((e as any).model ?? lastStepModel); const ef = (e as any).effort; lastEffort = ef === undefined ? undefined : String(ef)
        await checkHints($, { main: true, deliverable: !staleUsage, via: 'step', deliver: async txt => { const r: any = await $.session.append({ message: { type: 'user', name: 'selfcompact.hint', content: [{ type: 'text', text: txt }] } }); if (r?.deny) throw new Error('append denied: ' + String(r.deny).slice(0, 80)) } })
```
```ts
// register.ts:366   start a main turn from outside, entering the running turn at its next step
async function tell($: any, text: string): Promise<boolean> { try { await $.prompt.submit({ text, wait: false } as any); return true } catch (err) { await ev($, 'tell.fail', { msg: String((err as any)?.message ?? err).slice(0, 120) }); return false } }
```
```ts
// register.ts:389   the note after compaction, as a named transcript row
    const result = await $.session.append({ message: { type: 'user', name: 'selfcompact.note', content: [{ type: 'text', text: `[selfcompact note, cycle ${job.cycle}] ${job.note}` }], data: { cycle: job.cycle } } })
```

None of the three has an `agentId` in the append or submit call, so they go to the main agent. We tested the helper side only for `tool.call` context and `session.append` with an `agentId` (above). The `tool.run` and `$.prompt.submit` calls were not run on a helper here: documented only.

## How the mod chooses main or helper

One field, `agentId`.

- Calls that take an address use it: `$.session.append({ agentId, ... })` and `$.session.send({ to: { agentId } })`. With an id, the target is that helper. With no id, `session.append` goes to the main agent.
- To start a new main turn use `$.prompt.submit`. It is main only (documented only, types line 4034).
- Events inside a helper carry `e.agentId`. Events of the main agent carry none. So a hook finds its loop with `e.agentId === undefined ? 'main' : 'helper:' + e.agentId`. Proof: every `FIRE ... loop=` line above.
- Events with no `agentId` field are routed by the engine, not by you: `tool.describe`, `prompt.submit`, `prompt.context`. You cannot aim them at one helper.

## Which to use when

| You want | Use | Why (proof) |
|---|---|---|
| A helper to do something extra | Put the order in its start task: `agent.spawn` rewrite or `tool.call` on `Agent` | 3 of 3, from step 1 |
| A helper to do something after it finished | `$.session.send` to its `agentId` | 3 of 3; it wakes the main agent too (see Surprises) |
| A running helper to act now | `$.session.send` to its `agentId` | live: 3 of 3 |
| A helper to see data you changed | Rewrite the tool result (row 11) | the helper reported the replaced data |
| A helper never to use a tool | `tool.offer` | 0 Write calls |
| A fact, not an order | `context` after a tool result (row 10) or `session.append` | delivered, but acting on it is the helper's choice |
| The same for main and helpers | Rows 10, 11, 15, 18, 19 | worked for both |

## Edge cases and surprises

![Helper acts on the order](img/wording.png)

1. **A soft line after a tool is often ignored.** We gave the helper one line of input in the middle of its task. It reached the model every time (the helper's transcript holds it). It was acted on rarely. Counts, 3 runs each: A soft, once 0 of 3; B firm, once 1 of 3; C firm, every step 2 of 3; F framed as from the assigning agent 1 of 3 (45 RESULTS.md lines 65 to 67, 91). Helpers said the input was "an unrelated instruction to call report_progress, which I ignored since it wasn't part of your request" (line 79).
2. **Where the order sits beats how firm it is.** The same order worked 3 of 3 when it sat in the helper's start task (G, lines 92 and 121), or arrived as a message with `session.send` (T and L, lines 122 and 123). Small sample: 3 runs, one task, Haiku.
3. **`session.send` to a finished helper also wakes the main agent.** The helper resumes in a new turn. Its second report starts a new main turn (`TURN-START main text="<task-notification>..."`). In 3 of 3 runs the main agent said the second notice mentioned a progress line it had not asked for (45 RESULTS.md lines 100 to 102). The message reaches the helper framed as "The coordinator sent a message while you were working".
4. **`tool.describe` changes all agents at once.** The hook is tagged `main`, and the helper got the changed description as well (`MARKER-DESC-19` 4 times in each transcript). You cannot change one helper's description alone.
5. **`prompt.compose` never reaches a running helper.** Documented only (reference line 272: "a subagent keeps the prompt it started with"), not run.
6. **`prompt.submit` and `prompt.context` are main only.** 0 helper lines in 3 runs. To change what a helper starts with, rewrite its start task (G).
7. **`turn.step` cannot edit messages.** Documented only (types line 21595: "the messages are the engine's"). We could log every helper step with `turn.step` (45 RESULTS.md, `STEP helper:<id> index=0..7`).
8. **The field is `e.prompt`, not `e.input.prompt`**, on the `tool.call` event of the Agent tool (45 RESULTS.md line 115 area, "G second round").
9. **A subagent's first request waits at most 3 seconds for `turn.start` hooks.** Documented only (types line 6752, reference line 255), not run.
10. **A wrong result shape breaks the helper.** Our first row 11 try used the wrong shape and the helper got a Read error. Keep `{type, file:{filePath, content, ...}}` (46 RESULTS.md row 11).
11. **A first main run never called the tool we hooked.** With "do it yourself", Haiku used Bash for every step, so the Read and Write hooks never ran. Name the tools in the prompt.

## How to rerun

```
sh 46-helper-input-ways/run.sh                      # helper, mode P
WAYS_TARGET=main sh 46-helper-input-ways/run.sh     # main agent
WAYS_MODE=O sh 46-helper-input-ways/run.sh          # hide Write
WAYS_MODE=R sh 46-helper-input-ways/run.sh          # replace Read result
sh 45-subagent-hint/run.sh                          # wordings (HINTER_MODE=A|B|C ...)
```

Each run prints the mod log and the marker counts in the target's transcript. Open question: acting on a line may differ for another task, model or wording. Source picture for the full 31-way list: `input_ways.png` in the review folder, not in this repo.
