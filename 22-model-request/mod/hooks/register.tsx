import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'
import type { Take, Line } from '../types'

const takes = atom({ plugin: 'tape', key: 'takes' } as const, {} as Record<string, Take>)
const replay = atom({ plugin: 'tape', key: 'replay' } as const, false)
const prompt = atom({ plugin: 'tape', key: 'prompt' } as const, '')
const lines = atom({ plugin: 'tape', key: 'lines' } as const, [] as Line[])
const plays = atom({ plugin: 'tape', key: 'plays' } as const, 0)

// Top-level, so it can take `$`: add one row to the band and ask for a redraw.
async function addLine($: any, line: Line): Promise<void> {
  await update($, lines, list => [...list, line].slice(-6))
  $.ui.invalidate('ui.render')
}

// The tape key: the turn's prompt and the step's place in it (the engine does not hand us the request itself).
const keyOf = (text: string, index: number) => `${index}|${text.trim()}`

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'replay', description: 'Toggle replay: answer from the tape, call no model' })
    return next(e)
  })

  on('command.run', { command: 'replay' }, async $ => {
    const now = await update($, replay, v => !v)
    await update($, lines, () => [])
    $.ui.invalidate('ui.render')
    return { text: now ? 'Replay on. A prompt that is on the tape calls no model.' : 'Replay off. Every request goes to the model, and is taped.' }
  })

  on('turn.start', async ($, e, next) => {
    if (e.agentId === undefined) {
      await update($, prompt, () => e.text)
      await update($, lines, () => [])
    }
    return next(e)
  })

  // Every model request of the turn passes here. In replay, a stored answer is yielded and the model is never asked.
  on('turn.step', async function* ($, e, next) {
    if (e.agentId !== undefined) return yield* next(e)
    const text = await read($, prompt)
    const key = keyOf(text, e.index)
    const stored = (await read($, takes))[key]
    if (!(await read($, replay)) || !stored) {
      const take: Take = { text: '', tools: [], inTok: 0, outTok: 0 }
      const result = yield* tape(next(e), take)
      take.inTok = (result?.usage?.input_tokens ?? 0) + (result?.usage?.cache_read_input_tokens ?? 0) + (result?.usage?.cache_creation_input_tokens ?? 0)
      take.outTok = result?.usage?.output_tokens ?? 0
      await update($, takes, t => ({ ...t, [key]: take }))
      await addLine($, { n: e.index + 1, mode: 'rec', inTok: take.inTok, outTok: take.outTok, what: take.tools.length ? take.tools[0].name : 'answer' })
      return result
    }
    // Replay: build the response from the tape. Fresh tool ids, so the transcript stays valid.
    const n = await read($, plays)
    await update($, plays, v => v + 1)
    let i = 0
    for (const t of stored.tools) {
      const id = `${t.id}_r${n}`
      yield { kind: 'tool', index: i, id, name: t.name }
      yield { kind: 'input', index: i, json: t.json }
      i++
    }
    if (stored.text) yield { kind: 'text', index: i, text: stored.text }
    const usage = { input_tokens: 0, output_tokens: 0, cache_read_input_tokens: 0, cache_creation_input_tokens: 0, model: 'replay' }
    const stopReason = stored.tools.length ? 'tool_use' : 'end_turn'
    yield { kind: 'stop', stopReason, usage }
    await addLine($, { n: e.index + 1, mode: 'replay', inTok: 0, outTok: 0, what: stored.tools.length ? stored.tools[0].name : 'answer' })
    return { turnId: e.turnId, index: e.index, answer: stored.text, toolUses: stored.tools.map(t => ({ name: t.name, input: JSON.parse(t.json || '{}') })), stopReason, usage } as any
  })

  // The band above the prompt: one row per model request, with its tokens.
  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const list = await read($, lines)
    const rep = await read($, replay)
    if (list.length === 0 && !rep) return next(e)
    const { Box, Text } = $.ui.resolve(e)
    const total = list.reduce((s, l) => s + l.inTok + l.outTok, 0)
    return (
      <Box flexDirection="column">
        <Text bold color={rep ? 'green' : 'yellow'}>{rep ? 'REPLAY' : 'RECORD'} <Text dimColor>{rep ? '(no model call)' : '(taping each request)'}</Text></Text>
        {list.map(l => (
          <Text key={String(l.n)} color={l.mode === 'replay' ? 'green' : undefined}>
            {`request ${l.n}  ${l.mode === 'replay' ? 'from tape' : 'model     '}  ${l.what.padEnd(7)} in ${String(l.inTok).padStart(6)}  out ${String(l.outTok).padStart(4)}`}
          </Text>
        ))}
        {list.length > 0 && <Text bold color={total === 0 ? 'green' : undefined}>{total === 0 ? 'replay: 0 tokens' : `${total} tokens`}</Text>}
      </Box>
    )
  })
}

// Top-level: pass the stream on and copy what it says into the take.
async function* tape(stream: any, take: Take): AsyncGenerator<any, any> {
  const byIndex: Record<number, string> = {}
  const calls: Record<number, { id: string; name: string; json: string }> = {}
  const gen = stream[Symbol.asyncIterator]()
  while (true) {
    const step = await gen.next()
    if (step.done) { take.tools = Object.keys(calls).map(Number).sort((a, b) => a - b).map(k => calls[k]); return step.value }
    const c = step.value
    if (c.kind === 'text') take.text += c.text
    if (c.kind === 'tool') calls[c.index] = { id: c.id, name: c.name, json: '' }
    if (c.kind === 'input' && calls[c.index]) calls[c.index].json += c.json
    void byIndex
    yield c
  }
}
