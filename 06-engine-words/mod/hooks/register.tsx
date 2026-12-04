import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

const PANE = 'xray'
const RULE = 'Answer in at most 2 sentences. Never use lists or headings.'
// The section we rewrite, and whether the rewrite is on.
const TARGET = 'session_guidance'
const picked = atom({ plugin: 'xray', key: 'picked' } as const, '')
const rewrite = atom({ plugin: 'xray', key: 'rewrite' } as const, false)

// Top-level, so it can take `$`: reads the sections as the engine would send them.
async function sections($: any): Promise<{ id: string; text: string }[]> {
  const composed = await $.prompt.compose()
  return composed.sections.map((s: any) => ({ id: s.id, text: s.text }))
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'xray', description: 'Show the system prompt section by section' })
    return next(e)
  })

  on('command.run', { command: 'xray' }, async $ => {
    await $.ui.open({ id: PANE, title: 'System prompt X-ray', focus: true, closeOnEscape: true, rows: 22 })
    return { text: 'X-ray open. Up/Down move, Enter shows a section, Esc closes.' }
  })

  // The one rewrite: `session_guidance` is replaced by a short rule once the person turns it on.
  // A changed section normally waits for a new thread; breakPromptCache sends it on the next turn.
  on('prompt.section', { name: TARGET }, async ($, e, next) => {
    if (!(await read($, rewrite))) return next(e)
    return { text: RULE, breakPromptCache: true }
  })

  // Commit trailer: the engine asks the model to end a commit message with a trailer; add a second line.
  // The text is composed once per thread, so it holds facts that stay true all session, not live counts.
  on('attribution.text', { kind: 'commit' }, async ($, e, next) => {
    const out = await next(e)
    return { text: `${out.text}\nAlso end the commit message with this trailer line: Prompt-Edited-By: xray (system prompt section session_guidance)` }
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const { Box, Text, Button } = $.ui.resolve(e)
    const list = await sections($)
    const total = list.reduce((n, s) => n + s.text.length, 0)
    const sel = await read($, picked)
    const on_ = await read($, rewrite)
    const chosen = list.find(s => s.id === sel)
    const body = chosen ? chosen.text.replace(/\s+/g, ' ').slice(0, 330) : ''
    return (
      <Box flexDirection="column">
        <Text dimColor>{list.length} sections, {total} characters in all</Text>
        {list.map(s => {
          const bar = '█'.repeat(Math.max(1, Math.round((s.text.length / Math.max(1, total)) * 12)))
          const mark = s.id === TARGET && on_ ? ' (rewritten)' : ''
          return (
            <Button key={s.id} plain label={`${s.id.padEnd(17)} ${String(s.text.length).padStart(5)} ${bar}${mark}`}
              onPress={() => update($, picked, () => s.id)} />
          )
        })}
        {chosen && <Text color="cyan">{chosen.id}: {body}</Text>}
        <Button key="rewrite" hotkey="r" label={on_ ? 'r: Undo the rewrite' : 'r: Rewrite session_guidance'}
          onPress={async () => {
            await update($, rewrite, v => !v)
            $.ui.invalidate('prompt.section')
            $.ui.toast('Rewrite saved. Next turn sends it (cache break).')
          }} />
      </Box>
    )
  })
}
