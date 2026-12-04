import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

const idle = atom({ plugin: 'night-shift', key: 'idle' } as const, 0)
const note = atom({ plugin: 'night-shift', key: 'note' } as const, 'waiting for 20 s of idle')

export const register: Register = on => {
  // Any typed prompt resets the idle count.
  // The mod's own prompt also passes here, so it must not reset the count: it sets 21 (stop) below.
  on('prompt.submit', async ($, e, next) => { await update($, idle, (s: number) => (s >= 20 ? 21 : 0)); return next(e) })

  on('session.start', async ($, e, next) => {
    // THE TINY CORE: a timer, and one submit. Nobody types.
    $.clock.every(1000, async () => {
      await update($, idle, (s: number) => s + 1)
      if ((await read($, idle)) === 20) $.prompt.submit({ text: 'Say the current time in one sentence. (Sent by the night-shift demo mod, not typed.)', wait: false })
    })
    return next(e)
  })

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const { Box, Text } = $.ui.resolve(e)
    const n = await read($, idle)
    const t = n >= 20 ? 'a prompt was submitted by this mod, not typed (once per idle spell)' : `idle ${n}s, the mod submits at 20s`
    return <Box><Text color="yellow">NIGHT SHIFT DEMO: {t}</Text></Box>
  })
}
