import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'
import type { AsideItem, PromptKind } from '../types'

const PANE = 'aside'
const items = atom({ plugin: 'aside', key: 'items' } as const, [] as AsideItem[], { shape: 'items-1' })
const kind = atom({ plugin: 'aside', key: 'kind' } as const, '' as PromptKind)
const busy = atom({ plugin: 'aside', key: 'busy' } as const, false)

// Top-level, so it can take `$`: one side question over the session's own transcript.
// effort "low" keeps the fork quick; the fork leaves no row in the main conversation.
async function ask($: any, q: string): Promise<AsideItem> {
  const r = await $.model.fork({
    prompt: `Side question from the person, not part of the task. Answer in at most 3 short sentences. Use no tools. Question: ${q}`,
    effort: 'low',
  })
  if (!r.isAnswered) return { q, a: `No answer (${r.reason}).`, cacheRead: 0, fresh: 0 }
  const u = r.usage ?? {}
  return { q, a: r.text.trim(), cacheRead: u.cache_read_input_tokens ?? 0, fresh: (u.input_tokens ?? 0) + (u.cache_creation_input_tokens ?? 0) }
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'aside', description: 'Ask the session a side question; the chat does not see it' })
    return next(e)
  })

  // The command answers with empty text, so the main conversation gets neither question nor answer.
  on('command.run', { command: 'aside' }, async ($, e) => {
    const q = e.args.trim()
    if (!q) return { text: '' }
    await $.ui.open({ id: PANE, title: 'Aside', focus: true, closeOnEscape: true, rows: 12 })
    await update($, busy, () => true)
    const item = await ask($, q)
    await update($, items, list => [...list, item].slice(-5))
    await update($, busy, () => false)
    $.ui.invalidate('ui.render')
    return { text: '' }
  })

  // A small, fast model sorts each prompt; the label goes to the band.
  on('prompt.submit', async ($, e, next) => {
    if (e.command || e.isMeta) return next(e)
    try {
      const k = await $.model.classify(e.text, ['question', 'change'], { model: 'haiku' })
      await update($, kind, () => (k === 'question' || k === 'change' ? k : ''))
    } catch {
      await update($, kind, () => '')
    }
    return next(e)
  }).catch(($, e, next) => next(e))

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const k = await read($, kind)
    const n = (await read($, items)).length
    if (e.props.hasSurvey || (!k && !n)) return next(e)
    const { Box, Text } = $.ui.resolve(e)
    return (
      <Box>
        <Text dimColor>aside: prompt is a </Text>
        <Text color={k === 'question' ? 'cyan' : 'yellow'}>{k || 'none'}</Text>
        <Text dimColor> (haiku) | {n} aside{n === 1 ? '' : 's'}, not in chat</Text>
      </Box>
    )
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const { Box, Text } = $.ui.resolve(e)
    const list = await read($, items)
    const working = await read($, busy)
    const last = list[list.length - 1]
    return (
      <Box flexDirection="column">
        {last && <Text color="cyan">Q: {last.q}</Text>}
        {last && <Text>{last.a}</Text>}
        {last && <Text dimColor>fork read {last.cacheRead} tokens from the cache, {last.fresh} new</Text>}
        {working && <Text dimColor>asking a fork of this session...</Text>}
        {!last && !working && <Text dimColor>No asides yet. Type /aside and a question.</Text>}
        <Text dimColor>The chat never sees this. Esc closes.</Text>
      </Box>
    )
  })
}
