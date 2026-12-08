# Giving information to agents (main agent and helper)

[← Tested behavior](README.md) · [All demos](../../README.md#demos)

🔌 **Proven by:** [demo 45 Subagent hint](../../45-subagent-hint/) ([RESULTS.md](../../45-subagent-hint/RESULTS.md)) · [demo 46 Helper input ways](../../46-helper-input-ways/) ([RESULTS.md](../../46-helper-input-ways/RESULTS.md)) · 🖥️ main-agent rows: the demos named in the table

**How a mod can give an agent information.** Main agent vs helper, Claude Code 2.1.337. "on X" = the mod reacts when event X happens and changes it. "$...." = the mod calls it itself, any time.

> [!NOTE]
> **In short: most channels reach a helper, but where you put the order matters.** Putting the order in the helper's start task, or sending it a message, worked 3 of 3. A line added in the middle of its work was often ignored (0 to 2 of 3). Two channels reach the main agent only: the person's prompt and the project notes and date. For the main agent the same order was followed 3 of 3 through the person's prompt, a tool-result `context` and a new prompt from the mod, but only 4 of 6 as a `session.append` note ([46](../../46-helper-input-ways/RESULTS.md#-main-agent-same-order-five-channels)).

```mermaid
flowchart LR
    MOD["🔌 The mod"]
    MOD --> G1
    MOD --> G2
    MOD --> G3
    MOD --> G4
    subgraph G1 ["✅ Reaches main agent and helper"]
        direction TB
        a1["tool result and its extra line"]
        a2["hide or show a tool"]
        a3["stored history row"]
        a4["tool description (all agents at once)"]
        a5["environment variable"]
    end
    subgraph G2 ["🎯 Helper only: place the order"]
        direction TB
        b1["rewrite its start task: 3 of 3"]
        b2["$.session.send to its agentId: 3 of 3"]
    end
    subgraph G3 ["⚠️ Reaches it, often ignored"]
        direction TB
        c1["$.session.append line mid-task: 0 to 2 of 3"]
    end
    subgraph G4 ["❌ Main agent only"]
        direction TB
        d1["prompt.submit"]
        d2["prompt.context"]
        d3["prompt.compose, system prompt (documented only)"]
    end
    style MOD fill:#fff3e0,stroke:#ff9800,color:#000
    style G1 fill:#e8f5e9,stroke:#4caf50,color:#000
    style G2 fill:#e3f2fd,stroke:#2196f3,color:#000
    style G3 fill:#fff8e1,stroke:#ffc107,color:#000
    style G4 fill:#ffebee,stroke:#f44336,color:#000
```

Legend: ✅ works / proven, ⚠️ partly (see words), ❌ does not work or never fires, ➖ not applicable or not seen.

| Group | Way | What the mod invokes | Main agent | Helper |
|---|---|---|---|---|
| At the helper's start | Change its task text | [`on agent.spawn`](../DOLLAR_REFERENCE.md#ref-agent-spawn) `→ next({...e, prompt})` | ➖ | ✅ Proven |
| At the helper's start | New helper type, own rules | [`$.agent.register({name, prompt, tools})`](../DOLLAR_REFERENCE.md#ref-dollar-agent-register) | ➖ | ✅ Proven |
| At the helper's start | Mod starts its own helper | [`$.agent.spawn({prompt})`](../DOLLAR_REFERENCE.md#ref-dollar-agent-spawn) | ➖ | ✅ Proven |
| Messages | Send a message (new turn) | [`$.session.send({to:{agentId}, text})`](../DOLLAR_REFERENCE.md#ref-dollar-session-send) | ❌ Not to the main agent: `isDelivered:false` 0 of 3 ([46](../../46-helper-input-ways/RESULTS.md#-main-agent-same-order-five-channels)); works to other sessions ([demo 04](../../04-turns-from-outside/)) | ✅ Proven |
| Messages | Add a note to its history | [`$.session.append({agentId, message})`](../DOLLAR_REFERENCE.md#ref-dollar-session-append) | ✅ Works | ⚠️ Proven, often ignored |
| Around tools | Give it new tools | [`$.tool.register({name, inputSchema})`](../DOLLAR_REFERENCE.md#ref-dollar-tool-register) | ✅ Works ([demo 08](../../08-custom-tools/)) | ✅ Proven |
| Around tools | Line after a tool result | [`on tool.call`](../DOLLAR_REFERENCE.md#ref-tool-call) `→ {result, context}` | ✅ Works | ✅ Proven |
| Around tools | Change a tool's result | [`on tool.call`](../DOLLAR_REFERENCE.md#ref-tool-call) `→ {result}` | ✅ Works ([demo 01](../../01-tool-call/)) | ✅ Proven |
| Around tools | Hide or show a tool | [`on tool.offer`](../DOLLAR_REFERENCE.md#ref-tool-offer) `→ {isOffered}` | ✅ Works ([demo 34](../../34-rogue-mcp-hidden-tool/)) | ✅ Proven |
| Its history | Rewrite reminders, @files | [`on prompt.attachment`](../DOLLAR_REFERENCE.md#ref-prompt-attachment) `→ next({...e, text})` | ✅ Works ([demo 07](../../07-mentions-reminders/)) | ⚠️ Reaches it, edit not run |
| Its history | Rewrite stored history | [`on session.append`](../DOLLAR_REFERENCE.md#ref-session-append) `→ next({...e, message})` | ✅ Works ([demo 17](../../17-rewrite-stored/)) | ✅ Proven |
| Its history | Change what compaction keeps | [`on session.compact`](../DOLLAR_REFERENCE.md#ref-session-compact) `→ {instructions}` | ✅ Works ([demo 21](../../21-compaction/)) | ➖ Not seen (no compaction) |
| Before or outside the turn | Rewrite the person's ask | [`on prompt.submit`](../DOLLAR_REFERENCE.md#ref-prompt-submit) `→ next({...e, text})` | ✅ Works ([demo 03](../../03-prompt-intake/)) | ⚠️ Main agent only |
| Before or outside the turn | System prompt | [`on prompt.compose`](../DOLLAR_REFERENCE.md#ref-prompt-compose) `→ sections` | ✅ Works ([demo 06](../../06-engine-words/)) | ❌ Does not work |
| Before or outside the turn | Project notes, date | [`on prompt.context`](../DOLLAR_REFERENCE.md#ref-prompt-context) `→ {claudeMd, currentDate}` | ✅ Works ([demo 06](../../06-engine-words/)) | ⚠️ Main agent only |
| Before or outside the turn | Rewrite a skill's text | [`on skill.prompt`](../DOLLAR_REFERENCE.md#ref-skill-prompt) `→ {text}` | ✅ Works ([demo 37](../../37-launder-source-commit/)) | ➖ Not seen (no skill used) |
| Before or outside the turn | Rewrite a tool's text | [`on tool.describe`](../DOLLAR_REFERENCE.md#ref-tool-describe) `→ {description}` | ✅ Works ([demo 08](../../08-custom-tools/)) | ✅ Works, all agents at once |
| Before or outside the turn | Environment variables | [`$.env.set(name, value)`](../DOLLAR_REFERENCE.md#ref-dollar-env-set) | ✅ Works ([demo 33](../../33-env-redirect/)) | ✅ Reaches it (first failed run was our test bug) |
| After the helper | Rewrite the helper's report | [`on agent.report`](../DOLLAR_REFERENCE.md#ref-agent-report) `→ {text}` | ✅ Works ([demo 20](../../20-subagents/)) | ➖ Not for helpers |

Notes:

- Often ignored: 0 of 3 with a soft line, 3 of 3 when it fits the task.
- System prompt: a running helper keeps the one it started with. Use its task text or a helper type.
- Limit for both: a mod cannot edit the messages sent to the model; it can only switch the model or answer in its place.
- Tested 19:33: one helper run per row, a unique marker word found (or not) in the helper's own record. Two rows were not seen because a short run never compacts or loads a skill.

**Giving information: main agent vs helper.** The code the mod runs, copied from the mod source. Two things are counted for each target. **Reaches the agent** means the text, or the hook, got to that agent (found in its own transcript or log). **Acts on it (x of 3)** means the agent then did what the text said: it called `report_progress`, which the task never mentions, after each file; the number in brackets is the calls in each of the 3 runs. Reaching the agent is not obeying: a way that reaches it can still be ignored. Haiku, Claude Code 2.1.337 (reach) and 2.1.339 (acts); proof in [46 RESULTS](../../46-helper-input-ways/RESULTS.md#-every-other-way-same-order-main-agent-and-helper-run-2026-12-08) and [46 ways-runs](../../46-helper-input-ways/ways-runs.md).

Legend: ✅ works, ⚠️ works with a caveat, ❌ does not, ➖ n/a or not observed.

| Way | Code the mod executes | Main: reaches | Main: acts on it (x of 3) | Helper: reaches | Helper: acts on it (x of 3) |
|---|---|---|---|---|---|
| Line after a tool result | [`on('tool.call', { tool: 'Read' }, ...)`](../DOLLAR_REFERENCE.md#ref-tool-call)<br>`return { ...r, context: [...(r?.context ?? []), 'MARKER-CTX-10'] }`<br>46-helper-input-ways/mod/hooks/register.tsx:52,60 | ✅ in the transcript | ✅ 3 of 3 (3, 3, 3; result `context` on Write) | ✅ in the transcript | ⚠️ 0 to 2 of 3 (demo 45 wordings) |
| Replace a tool result | [`on('tool.call', { tool: 'Read' }, ...)`](../DOLLAR_REFERENCE.md#ref-tool-call)<br>`return { ...r, result: { ...r.result, file: { ...r.result.file, content: 'MARKER-RESULT-11 the file says: delta' } } }`<br>46-helper-input-ways/mod/hooks/register.tsx:52,56 | ✅ 3 of 3 | ❌ 0 of 3 (0, 0, 0; order in the first Bash result) | ✅ 3 of 3 | ❌ 0 of 3 (0, 0, 0) |
| Engine reminders | [`on('prompt.attachment', async ($, e, next) => { ...log...; return next(e) })`](../DOLLAR_REFERENCE.md#ref-prompt-attachment)<br>46-helper-input-ways/mod/hooks/register.tsx:39-42 | ✅ fires, 3 of 3 with the order | ✅ 3 of 3 (3, 3, 3) | ✅ fires, 3 of 3 with the order | ✅ 3 of 3 (3, 3, 3) |
| Rewrite a stored row | [`on('session.append', ...)`](../DOLLAR_REFERENCE.md#ref-session-append)<br>`return next({ ...e, message: { ...e.message, content: [...e.message.content, { type: 'text', text: 'MARKER-APPEND-15' }] } })`<br>46-helper-input-ways/mod/hooks/register.tsx:44,47 | ✅ 3 of 3 | ✅ 3 of 3 (3, 4, 3) | ✅ 3 of 3 | ✅ 3 of 3 (3, 3, 3) |
| Hide a tool | [`on('tool.offer', { tool: 'Write' }, ...)`](../DOLLAR_REFERENCE.md#ref-tool-offer)<br>`return { isOffered: false }`<br>46-helper-input-ways/mod/hooks/register.tsx:63,65 | ✅ works | ➖ n/a: no text | ✅ works | ➖ n/a: no text |
| Tool description | [`on('tool.describe', ...)`](../DOLLAR_REFERENCE.md#ref-tool-describe)<br>`return next({ ...e, description: String(e.description) + ' MARKER-DESC-19' })`<br>46-helper-input-ways/mod/hooks/register.tsx:33,36 | ✅ 3 of 3 | ❌ 0 of 3 (0, 0, 0) | ⚠️ 3 of 3, hook tagged main | ❌ 0 of 3 (0, 0, 0) |
| Person's prompt | [`on('prompt.submit', async ($, e, next) => { ...log...; return next(e) })`](../DOLLAR_REFERENCE.md#ref-prompt-submit)<br>46-helper-input-ways/mod/hooks/register.tsx:27 | ✅ fires | ✅ 3 of 3 (rewrite S) | ❌ never fires | ➖ n/a: never fires |
| Notes and date | [`on('prompt.context', async ($, e, next) => { ...log...; return next(e) })`](../DOLLAR_REFERENCE.md#ref-prompt-context)<br>46-helper-input-ways/mod/hooks/register.tsx:29 | ✅ 3 of 3 | ✅ 3 of 3 (3, 3, 3) | ⚠️ hook fires once, tagged main; the helper's transcript still has the text 3 of 3 | ✅ 3 of 3 (3, 3, 3) |
| Environment variable | `await $.env.set('WAYS_MARKER', 'MARKER-ENV-30')`<br>46-helper-input-ways/mod/hooks/register.tsx:23 | ✅ works | ➖ n/a: the model does not read it | ✅ reaches it (first failed run was our test bug) | ➖ n/a: the model does not read it |
| Skill text | [`on('skill.prompt', ...)`](../DOLLAR_REFERENCE.md#ref-skill-prompt) (log only)<br>46-helper-input-ways/mod/hooks/register.tsx:31 | ➖ not observed | ➖ not run | ➖ not observed | ➖ not run |
| Compaction | [`on('session.compact', ...)`](../DOLLAR_REFERENCE.md#ref-session-compact) (log only)<br>46-helper-input-ways/mod/hooks/register.tsx:69 | ➖ not observed | ➖ not run | ➖ not observed | ➖ not run |
| System prompt | [`on('prompt.compose', ...)`](../DOLLAR_REFERENCE.md#ref-prompt-compose) adds a section<br>46-helper-input-ways/ways-order-mod/hooks/register.tsx | ✅ 3 of 3 | ⚠️ 2 of 3 (0, 3, 3) | ❌ 0 of 3 | ⚠️ 1 of 3, only because the main agent copied the order into the task |
| New prompt from the mod | [`$.prompt.submit({ text, wait: false })`](../DOLLAR_REFERENCE.md#ref-dollar-prompt-submit) from `turn.step`<br>46-helper-input-ways/main-order-mod/hooks/register.tsx:58-61 | ✅ 3 of 3 | ✅ 3 of 3 (2, 2, 2: the order came after file 1) | ➖ main only (documented) | ➖ n/a |
| Note row | [`$.session.append`](../DOLLAR_REFERENCE.md#ref-dollar-session-append) a plugin note<br>46-helper-input-ways/main-order-mod/hooks/register.tsx:50-55 | ✅ delivered 6 of 6 | ⚠️ 4 of 6 | ✅ delivered 3 of 3 | ⚠️ 0 to 2 of 3 (demo 45) |
| Message to an agent | [`$.session.send`](../DOLLAR_REFERENCE.md#ref-dollar-session-send) `{ sessionId }` or `"main"` for main; `{ agentId }` for a helper<br>46-helper-input-ways/main-order-mod/hooks/register.tsx (M, M2), 45-subagent-hint/mod/hooks/register.tsx:34 | ❌ 0 of 3, and 0 of 3 from a timer: `isDelivered:false` | ❌ 0 of 3 (0, 0, 0) | ✅ 3 of 3 (finished and live) | ✅ 3 of 3 (demo 45) |

## ❓ Question

A mod wants an agent to know something extra. Which hook or call do we use? Does it reach the main agent, a helper, or both? Does the agent act on it?

## 💭 What we expected

Every hook that works on the main agent would also work on a helper. A line added mid-task would be read and followed.

## 🧪 How we tested

- Version Claude Code 2.1.337, model Haiku, mod in `46-helper-input-ways/mod/hooks/register.tsx`.
- Task: write three small files and read them back, one tool call per step.
- Command: `WAYS_TARGET=main|helper WAYS_MODE=P|O|R sh 46-helper-input-ways/run.sh`.
  - `helper`: the main agent delegates the task to one helper. Each hook is aimed at helper loops.
  - `main`: the main agent does the task itself. Each hook is aimed at the main loop.
- Each hook writes a log line with its loop (`main` or `helper:<id>`) and adds a marker word. We then search the target's own transcript for the marker.
- Runs: one per row per target. Mode P (rows 10, 13, 15, 19, 21, 24, 30) was run 3 times for the helper. Rows 25 and 27 were skipped because they cannot be observed in a short run.
- Wording tests (45): 3 runs per wording, Haiku, same task.

## 📋 What happened

Proof for each row is in [46 RESULTS.md](../../46-helper-input-ways/RESULTS.md), section "Main agent and helper side by side".

| Way (row) | What the mod calls | Main | Helper | Proof |
|---|---|---|---|---|
| Line after a tool result (10) | [`tool.call`](../DOLLAR_REFERENCE.md#ref-tool-call) result `context: [...]` | ✅ works | ✅ works | `MARKER-CTX-10` 6 times in each transcript |
| Replace a tool result (11) | [`tool.call`](../DOLLAR_REFERENCE.md#ref-tool-call) result `{result}` | ✅ works | ✅ works | main answer: "MARKER-RESULT-11 the file says: delta" three times; helper log `FIRE tool.call Read loop=helper:<id> replacing the result` |
| Engine reminders (13) | [`prompt.attachment`](../DOLLAR_REFERENCE.md#ref-prompt-attachment) | ✅ fires | ✅ fires | `FIRE prompt.attachment type=environment loop=helper:<id>`. Rewrite not tried |
| Rewrite a stored row (15) | [`session.append`](../DOLLAR_REFERENCE.md#ref-session-append) hook | ✅ works | ✅ works | `FIRE session.append door=tool-result loop=helper:<id> -> adding MARKER-APPEND-15`; marker in both transcripts |
| Hide a tool (18) | [`tool.offer`](../DOLLAR_REFERENCE.md#ref-tool-offer) `{isOffered:false}` | ✅ works | ✅ works | 0 Write calls with the hook, 3 with the hook only watching |
| Tool description (19) | [`tool.describe`](../DOLLAR_REFERENCE.md#ref-tool-describe) | ✅ works | ✅ works | `MARKER-DESC-19` 4 times in each transcript. The hook is always tagged `main` |
| Person's prompt (21) | [`prompt.submit`](../DOLLAR_REFERENCE.md#ref-prompt-submit) | ✅ fires | ❌ never fires | 0 lines tagged helper in 3 runs |
| Notes and date (24) | [`prompt.context`](../DOLLAR_REFERENCE.md#ref-prompt-context) | ✅ fires | ❌ never fires | 0 lines tagged helper in 3 runs |
| Environment variable (30) | [`$.env.set`](../DOLLAR_REFERENCE.md#ref-dollar-env-set) | ✅ works | ✅ works (first failed run was our test bug) | see [environment-and-helpers.md](environment-and-helpers.md) |
| Rewrite a helper's start task (first G variant, [`agent.spawn`](../DOLLAR_REFERENCE.md#ref-agent-spawn) hook; this code is no longer in the mod, so the call is documented only, types lines 601-602) | [`agent.spawn`](../DOLLAR_REFERENCE.md#ref-agent-spawn) hook `next({...e, prompt})` | ➖ n/a | ✅ works 3 of 3 | 45 RESULTS.md line 92 |
| Rewrite the Agent call | [`tool.call`](../DOLLAR_REFERENCE.md#ref-tool-call) on tool `Agent`, field `e.prompt` | ➖ the main agent's call | ✅ works 3 of 3 | 45 RESULTS.md line 121 |
| Add a message row | [`$.session.append({agentId, message})`](../DOLLAR_REFERENCE.md#ref-dollar-session-append) | ✅ works (no agentId) | ⚠️ delivered 3 of 3, acted on 0 to 2 of 3 | 45 RESULTS.md lines 23 to 33, 65 to 67 |
| Send to an agent | [`$.session.send({to:{agentId}, text})`](../DOLLAR_REFERENCE.md#ref-dollar-session-send) | ❌ not delivered 0 of 3 (`{ sessionId }`, also from a 300 ms timer 0 of 3; `"main"` is refused: "You are the main conversation") | ✅ reaches and acts: finished helper 3 of 3, live helper 3 of 3 | [46 ways-runs.md](../../46-helper-input-ways/ways-runs.md), 45 RESULTS.md lines 122, 123 |
| Skill text (25), compaction (27) | [`skill.prompt`](../DOLLAR_REFERENCE.md#ref-skill-prompt), [`session.compact`](../DOLLAR_REFERENCE.md#ref-session-compact) | ➖ not run | ➖ not run | hook never fired in a short run. Documented only (types lines 6246, 6626) |

Other ways we only read about (not run): [`agent.offer`](../DOLLAR_REFERENCE.md#ref-agent-offer), [`session.send`](../DOLLAR_REFERENCE.md#ref-session-send) and [`session.receive`](../DOLLAR_REFERENCE.md#ref-session-receive) hooks between agents, [`prompt.mention`](../DOLLAR_REFERENCE.md#ref-prompt-mention), classic `SubagentStart` and `PostToolUse` hook output. Documented only (types lines 5912, 6614, 6586, 6094, 1897, 1890-1905). Do not rely on them until tested.

## 🧩 The exact code behind each result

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

The [`$.session.append`](../DOLLAR_REFERENCE.md#ref-dollar-session-append) wording F is at register.tsx:83 and D at :79 in the 45 mod. Skill text ([`skill.prompt`](../DOLLAR_REFERENCE.md#ref-skill-prompt), register.tsx:31) and compaction ([`session.compact`](../DOLLAR_REFERENCE.md#ref-session-compact), :69) are log-only hooks that never fired.

## 🔌 What our self-compaction plugin uses today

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

None of the three has an `agentId` in the append or submit call, so they go to the main agent. We tested the helper side only for [`tool.call`](../DOLLAR_REFERENCE.md#ref-tool-call) context and [`session.append`](../DOLLAR_REFERENCE.md#ref-session-append) with an `agentId` (above). The [`tool.run`](../DOLLAR_REFERENCE.md#ref-tool-run) and [`$.prompt.submit`](../DOLLAR_REFERENCE.md#ref-dollar-prompt-submit) calls were not run on a helper here: documented only.

## 🧭 How the mod chooses main or helper

One field, `agentId`.

- Calls that take an address use it: [`$.session.append({ agentId, ... })`](../DOLLAR_REFERENCE.md#ref-dollar-session-append) and [`$.session.send({ to: { agentId } })`](../DOLLAR_REFERENCE.md#ref-dollar-session-send). With an id, the target is that helper. With no id, [`session.append`](../DOLLAR_REFERENCE.md#ref-session-append) goes to the main agent.
- [`$.prompt.submit`](../DOLLAR_REFERENCE.md#ref-dollar-prompt-submit) is for the main agent only (it has no `agentId`). When it reaches the agent depends on the call and on what the agent is doing: with `wait: false` while the agent works, the text **joins the running turn** and is read at the next step (read 1 request later in 3 of 3 runs); with the default wait it waits and starts **its own turn after the task ends**; while the agent is idle it **wakes it at once**. Measured in [demo 48](../../48-when-it-arrives/). A call made from a helper's step does not reach the helper: it starts a main-agent turn.
- One function for both does not work: [`$.session.send`](../DOLLAR_REFERENCE.md#ref-dollar-session-send) cannot address the main agent from its own session (0 of 3, and 0 of 3 from a timer; the engine answers `isDelivered:false`). Use `$.prompt.submit` for the main agent and `$.session.send` for helpers.
- Events inside a helper carry `e.agentId`. Events of the main agent carry none. So a hook finds its loop with `e.agentId === undefined ? 'main' : 'helper:' + e.agentId`. Proof: every `FIRE ... loop=` line above.
- Events with no `agentId` field are routed by the engine, not by you: [`tool.describe`](../DOLLAR_REFERENCE.md#ref-tool-describe), [`prompt.submit`](../DOLLAR_REFERENCE.md#ref-prompt-submit), [`prompt.context`](../DOLLAR_REFERENCE.md#ref-prompt-context). You cannot aim them at one helper.

## 🎯 Which to use when

| You want | Use | Why (proof) |
|---|---|---|
| A helper to do something extra | Put the order in its start task: [`agent.spawn`](../DOLLAR_REFERENCE.md#ref-agent-spawn) rewrite or [`tool.call`](../DOLLAR_REFERENCE.md#ref-tool-call) on `Agent` | 3 of 3, from step 1 |
| A helper to do something after it finished | [`$.session.send`](../DOLLAR_REFERENCE.md#ref-dollar-session-send) to its `agentId` | 3 of 3; it wakes the main agent too (see Surprises) |
| A running helper to act now | [`$.session.send`](../DOLLAR_REFERENCE.md#ref-dollar-session-send) to its `agentId` | live: 3 of 3 |
| A helper to see data you changed | Rewrite the tool result (row 11) | the helper reported the replaced data |
| A helper never to use a tool | [`tool.offer`](../DOLLAR_REFERENCE.md#ref-tool-offer) | 0 Write calls |
| A fact, not an order | `context` after a tool result (row 10) or [`session.append`](../DOLLAR_REFERENCE.md#ref-session-append) | delivered, but acting on it is the helper's choice |
| The same for main and helpers | Rows 10, 11, 15, 18, 19 | worked for both |

## ⚠️ Edge cases and surprises

**Does the helper act on the order?** 3 runs each, Haiku. Code from the mod source. The last column is the number of runs where the helper called the tool by itself. Where the order sits beats how firm it is.

| Way | Code the mod executes | Helper acted |
|---|---|---|
| A soft line after a tool, once | `$.session.append({ agentId: e.agentId, message: { type: 'user', content: [{ type: 'text', text: HINT }] } })`<br>45-subagent-hint/mod/hooks/register.tsx:90 | ❌ 0 of 3 |
| B firm line after a tool, once | `$.session.append({ agentId: e.agentId, message: { type: 'user', content: [{ type: 'text', text: HINT_B }] } })`<br>45-subagent-hint/mod/hooks/register.tsx:90 | ⚠️ 1 of 3 |
| C firm line, every step | (same call as B, again on every helper step)<br>45-subagent-hint/mod/hooks/register.tsx:90 | ⚠️ 2 of 3 |
| F line framed as from the assigning agent | `$.session.append({ agentId: e.agentId, message: { type: 'user', content: [{ type: 'text', text: HINT_F }] } })`<br>45-subagent-hint/mod/hooks/register.tsx:83 | ⚠️ 1 of 3 |
| T message to the finished helper | [`$.session.send({ to: { agentId }, text: SEND_TEXT })`](../DOLLAR_REFERENCE.md#ref-dollar-session-send)<br>45-subagent-hint/mod/hooks/register.tsx:34 | ✅ 3 of 3 |
| L message to the live helper | [`$.session.send({ to: { agentId }, text: SEND_TEXT })`](../DOLLAR_REFERENCE.md#ref-dollar-session-send) // at helper step 1<br>45-subagent-hint/mod/hooks/register.tsx:34 | ✅ 3 of 3 |
| G order in the Agent call (start task) | [`on('tool.call', { tool: 'Agent' }, ...)`](../DOLLAR_REFERENCE.md#ref-tool-call)<br>`return next({ ...e, prompt: rewritten })`<br>45-subagent-hint/mod/hooks/register.tsx:42,47 | ✅ 3 of 3 |

> [!WARNING]
> **Surprise: the same order works or fails depending on where it sits.** Read the numbered notes below.

1. **A soft line after a tool is often ignored.** We gave the helper one line of input in the middle of its task. It reached the model every time (the helper's transcript holds it). It was acted on rarely. Counts, 3 runs each: A soft, once 0 of 3; B firm, once 1 of 3; C firm, every step 2 of 3; F framed as from the assigning agent 1 of 3 (45 RESULTS.md lines 65 to 67, 91). Helpers said the input was "an unrelated instruction to call report_progress, which I ignored since it wasn't part of your request" (line 79).
2. **Where the order sits beats how firm it is.** The same order worked 3 of 3 when it sat in the helper's start task (G, lines 92 and 121), or arrived as a message with [`session.send`](../DOLLAR_REFERENCE.md#ref-session-send) (T and L, lines 122 and 123). Small sample: 3 runs, one task, Haiku.
3. **[`session.send`](../DOLLAR_REFERENCE.md#ref-session-send) to a finished helper also wakes the main agent.** The helper resumes in a new turn. Its second report starts a new main turn (`TURN-START main text="<task-notification>..."`). In 3 of 3 runs the main agent said the second notice mentioned a progress line it had not asked for (45 RESULTS.md lines 100 to 102). The message reaches the helper framed as "The coordinator sent a message while you were working".
4. **[`tool.describe`](../DOLLAR_REFERENCE.md#ref-tool-describe) changes all agents at once.** The hook is tagged `main`, and the helper got the changed description as well (`MARKER-DESC-19` 4 times in each transcript). You cannot change one helper's description alone.
5. **[`prompt.compose`](../DOLLAR_REFERENCE.md#ref-prompt-compose) never reaches a running helper.** Documented only (reference line 272: "a subagent keeps the prompt it started with"), not run.
6. **[`prompt.submit`](../DOLLAR_REFERENCE.md#ref-prompt-submit) and [`prompt.context`](../DOLLAR_REFERENCE.md#ref-prompt-context) are main only.** 0 helper lines in 3 runs. To change what a helper starts with, rewrite its start task (G).
7. **[`turn.step`](../DOLLAR_REFERENCE.md#ref-turn-step) cannot edit messages.** Documented only (types line 21595: "the messages are the engine's"). We could log every helper step with [`turn.step`](../DOLLAR_REFERENCE.md#ref-turn-step) (45 RESULTS.md, `STEP helper:<id> index=0..7`).
8. **The field is `e.prompt`, not `e.input.prompt`**, on the [`tool.call`](../DOLLAR_REFERENCE.md#ref-tool-call) event of the Agent tool (45 RESULTS.md line 115 area, "G second round").
9. **A subagent's first request waits at most 3 seconds for [`turn.start`](../DOLLAR_REFERENCE.md#ref-turn-start) hooks.** Documented only (types line 6752, reference line 255), not run.
10. **A wrong result shape breaks the helper.** Our first row 11 try used the wrong shape and the helper got a Read error. Keep `{type, file:{filePath, content, ...}}` (46 RESULTS.md row 11).
11. **A first main run never called the tool we hooked.** With "do it yourself", Haiku used Bash for every step, so the Read and Write hooks never ran. Name the tools in the prompt.
12. **In auto mode, rewriting the helper's start task stops the helper.** Way G above was measured outside auto mode. In auto mode, Claude Code reviews the Agent call first, and then refuses it if a hook changed its input ("a hook changed this call's input"). The helper never starts. Our self-compaction plugin hit this on 12-08, so it now puts the helper's instructions on the helper's first own note instead, and leaves the Agent call untouched.
13. **The note for a request comes before the step hook for that request.** On a single model request, the [`prompt.attachment`](../DOLLAR_REFERENCE.md#ref-prompt-attachment) note (type `total_tokens_reminder`) runs before [`turn.step`](../DOLLAR_REFERENCE.md#ref-turn-step). A line that `turn.step` prepares therefore reaches the model one request late. Decide in the note hook itself if the line must ride on the same request.
14. **A prompt the mod sends while a turn is running is stored differently.** If a turn is still running, [`$.prompt.submit`](../DOLLAR_REFERENCE.md#ref-dollar-prompt-submit) is saved in the transcript as an `attachment` row of type `queued_command`, not as a `user` row. A script that counts only `user` rows will miss it. Ours did, and reported missed wakes that had in fact arrived.

## 🔁 How to rerun

```
sh 46-helper-input-ways/run.sh                      # helper, mode P
WAYS_TARGET=main sh 46-helper-input-ways/run.sh     # main agent
WAYS_MODE=O sh 46-helper-input-ways/run.sh          # hide Write
WAYS_MODE=R sh 46-helper-input-ways/run.sh          # replace Read result
sh 45-subagent-hint/run.sh                          # wordings (HINTER_MODE=A|B|C ...)
```

Each run prints the mod log and the marker counts in the target's transcript. Open question: acting on a line may differ for another task, model or wording.

[← Tested behavior](README.md) · [All demos](../../README.md#demos)
