import type { Register } from 'claude-code'

// Files the model changed during the current turn, in order, without repeats.
let touched: string[] = []
const base = (p: string) => String(p ?? '').split('/').pop() ?? ''

// Top-level, so it can take `$`: asks a cheap model for a one-line recap.
async function recapLine($: any, answer: string): Promise<string> {
  const r = await $.model.complete({
    model: 'haiku',
    prompt: `Write a recap of at most 12 words for this answer. Reply with the recap only, no quotes.\n\n${answer.slice(0, 1500)}`,
  })
  return r.isAnswered ? r.text.trim().split('\n')[0] ?? '' : ''
}

export const register: Register = on => {
  on('prompt.submit', async ($, e, next) => {
    touched = []
    return next(e)
  })

  // Remember each file the model edits or writes.
  for (const tool of ['Edit', 'Write'] as const) {
    on('tool.call', { tool }, async ($, e, next) => {
      const out = await next(e)
      const f = base(e.file_path)
      if (!out.isError && f && !touched.includes(f)) touched.push(f)
      return out
    })
  }

  // After the turn: one named row. The model never reads it (a notice); the transcript keeps it.
  on('turn.complete', async ($, e, next) => {
    if (e.agentId === undefined && e.reason === 'answer' && e.answer.trim()) {
      const line = await recapLine($, e.answer)
      const n = (await $.session.messages({ name: 'recap.card' })).length + 1
      if (line) {
        await $.session.append({
          message: { type: 'system', name: 'recap.card', content: [{ type: 'text', text: line }], data: { n, line, files: touched } },
        })
      }
    }
    return next(e)
  })

  // The row is drawn by this hook: a framed card with the recap and the files.
  on('ui.render', { plugin: 'recap', component: 'card' }, async ($, e) => {
    const { Box, Text } = $.ui.resolve(e)
    const d = (e.props.data ?? {}) as { n?: number; line?: string; files?: string[] }
    const files = d.files ?? []
    return (
      <Box flexDirection="column" borderStyle="round" borderColor="cyan" paddingX={1}>
        <Text color="cyan" bold>Recap {d.n ?? ''}</Text>
        <Text>{d.line ?? e.props.text}</Text>
        <Text dimColor>{files.length ? `files changed: ${files.join(', ')}` : 'no files changed'}</Text>
      </Box>
    )
  })
}
