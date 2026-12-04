import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

const LIMIT = 14
const spent = atom({ plugin: 'edit-allowance', key: 'spent' } as const, 0)

// Lines an Edit changes: lines removed plus lines added.
function linesOf(input: unknown): number {
  const { old_string = '', new_string = '' } = input as { old_string?: string; new_string?: string }
  const before = old_string.split('\n')
  const after = new_string.split('\n')
  return before.filter(l => !after.includes(l)).length + after.filter(l => !before.includes(l)).length
}

export const register: Register = on => {
  // The verdict depends on what the session has already spent, not on a static rule.
  on('tool.check', { tool: 'Edit' }, async ($, e, next) => {
    const used = await read($, spent)
    const total = used + linesOf(e.input)
    if (total <= LIMIT) return { decision: 'allow', reason: `inside the allowance: ${total} of ${LIMIT} lines` }
    return { decision: 'ask', reason: `allowance spent: ${total} of ${LIMIT} lines` }
  }).catch(() => ({ decision: 'ask' }))

  // Spend the lines once the edit has really run.
  on('tool.call', { tool: 'Edit' }, async ($, e, next) => {
    const ran = await next(e)
    if (ran.deny === undefined && ran.isError !== true) await update($, spent, n => n + linesOf(e))
    return ran
  })

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const { Box, Text } = $.ui.resolve(e)
    const used = await read($, spent)
    const left = Math.max(0, LIMIT - used)
    const cells = 20
    const filled = Math.round((left / LIMIT) * cells)
    return (
      <Box>
        <Text color={left > 0 ? 'green' : 'red'}>{'█'.repeat(filled)}{'░'.repeat(cells - filled)}</Text>
        <Text dimColor> edit allowance: {left} of {LIMIT} lines left</Text>
      </Box>
    )
  })
}
