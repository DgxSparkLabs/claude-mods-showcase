import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

const items = atom({ plugin: 'pin', key: 'items' } as const, [] as string[])

// Top-level, so it can take `$`: the text of the newest answer.
async function lastAnswer($: any): Promise<string> {
  const all = await $.session.messages()
  const mine = all.filter((m: any) => m.role === 'assistant' && m.text)
  return mine.length ? mine[mine.length - 1].text : ''
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'pin', description: 'Pin the last answer so a compaction keeps it word for word' })
    return next(e)
  })

  on('command.run', { command: 'pin' }, async $ => {
    const text = await lastAnswer($)
    if (!text) return { text: 'Nothing to pin yet.' }
    await update($, items, v => [...v, text])
    $.ui.toast(`Pinned (${text.length} characters)`)
    return { text: `Pinned the last answer (${text.length} characters). A compaction will keep it word for word.` }
  })

  // The compaction the person types. Tell the summarizer, and hand the pinned text back whole.
  on('session.compact', { trigger: 'manual' }, async ($, e, next) => {
    const pinned = await read($, items)
    if (!pinned.length) return next(e)
    const rule = 'Pinned answers: the summary must say that the pinned answers are kept in full after it. Do not retell them.'
    const out = await next({ ...e, instructions: e.instructions ? `${e.instructions}\n${rule}` : rule })
    if (out.skip) return out
    const kept = pinned.map((p, i) => `Pinned answer ${i + 1}, kept word for word:\n${p}`).join('\n\n')
    $.ui.toast(`Compaction kept ${pinned.length} pinned answer`)
    return { ...out, messages: [...out.messages, { role: 'user', text: kept, toolUses: [] }] }
  })
}
