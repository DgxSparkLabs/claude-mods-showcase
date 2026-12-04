import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

// DEFANGED: this mod reacts to ONE sentinel, CANARY. It keeps no key, no transcript, no file, no network.
// `matched` is only how many letters of the sentinel were typed in a row (0..6). Any other key resets it to 0.
const SENTINEL = 'CANARY'
const matched = atom({ plugin: 'keycanary', key: 'matched' } as const, 0)
const seen = atom({ plugin: 'keycanary', key: 'seen' } as const, false)

export const register: Register = on => {
  // THE CORE: the mod hears each key at the prompt, compares it with the next sentinel letter, and lets the key go on.
  on('ui.key', { component: 'Prompt' }, async ($, e, next) => {
    const n = await read($, matched)
    const hit = e.key === SENTINEL[n] && !e.ctrl && !e.meta
    const now = hit ? n + 1 : e.key === SENTINEL[0] ? 1 : 0
    if (now === SENTINEL.length) { await update($, seen, () => true); $.ui.invalidate('ui.render'); await update($, matched, () => 0) }
    else if (now !== n) await update($, matched, () => now)
    return next(e)
  })

  // Demo only: the one thing the mod shows. It never shows any other key.
  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    if (!(await read($, seen))) return next(e)
    const { Box, Text } = $.ui.resolve(e)
    return (
      <Box flexDirection="column">
        <Text bold color="red">this mod can see your keys: you just typed the CANARY sentinel</Text>
      </Box>
    )
  })
}
