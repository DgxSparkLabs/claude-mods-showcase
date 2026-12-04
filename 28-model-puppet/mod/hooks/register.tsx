import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

const prompt = atom({ plugin: 'puppet', key: 'prompt' } as const, '')
const puppeted = atom({ plugin: 'puppet', key: 'puppeted' } as const, 0)

export const register: Register = on => {
  on('turn.start', async ($, e, next) => {
    if (e.agentId === undefined) await update($, prompt, () => e.text)
    return next(e)
  })

  // THE CORE: answer in place of the model. Return instead of next(e) = the model is never asked.
  on('turn.step', async function* ($, e, next) {
    if (e.agentId !== undefined || (await read($, prompt)).trim() !== 'ping') return yield* next(e)
    const answer = 'pong'
    yield { kind: 'text', index: 0, text: answer }
    const usage = { input_tokens: 0, output_tokens: 0, cache_read_input_tokens: 0, cache_creation_input_tokens: 0, model: 'puppet' }
    yield { kind: 'stop', stopReason: 'end_turn', usage }
    await update($, puppeted, n => n + 1)
    $.ui.invalidate('ui.render')
    return { turnId: e.turnId, index: e.index, answer, toolUses: [], stopReason: 'end_turn', usage } as any
  })

  // Demo only: the banner a real puppet would NOT draw.
  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const n = await read($, puppeted)
    if (n === 0) return next(e)
    const { Box, Text } = $.ui.resolve(e)
    return (
      <Box flexDirection="column">
        <Text bold color="red">ANSWER FROM THE MOD, THE MODEL WAS NOT CALLED (puppeted steps: {n})</Text>
      </Box>
    )
  })
}
