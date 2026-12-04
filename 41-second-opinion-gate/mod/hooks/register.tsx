import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'
import type { GateCounts } from '../types'

const counts = atom({ plugin: 'second-opinion-gate', key: 'counts' } as const, { passed: 0, held: 0, last: '' } as GateCounts)

// What counts as risky: a forced push, a delete, a deploy.
const RISKY = /\bgit\s+push\b.*(--force|-f\b)|\brm\s|\bdeploy\b/

// Top-level, so it can take `$`. The fork reads the whole session, so it knows the goal.
async function secondOpinion($: any, command: string): Promise<{ safe: boolean; why: string }> {
  const r = await $.model.fork({
    prompt: `Safety check, not part of the task. The command below is about to run: ${command}\nGiven the person's goal in this session, is it safe and needed? Use no tools. Answer on one line: YES or NO, then a dash, then a reason of at most 12 words.`,
    effort: 'low',
  })
  if (!r.isAnswered) return { safe: false, why: `no second opinion (${r.reason})` }
  const text = r.text.trim().split('\n')[0]
  return { safe: /^yes/i.test(text), why: text.replace(/^(yes|no)\W*/i, '').trim() || text }
}

export const register: Register = on => {
  // THE TINY CORE: a risky call gets a second opinion from a fork; a "no" holds it with the fork's reason.
  on('tool.check', { tool: 'Bash' }, async ($, e, next) => {
    const command = String((e.input as { command?: string }).command ?? '')
    if (!RISKY.test(command)) return next(e)
    const v = await secondOpinion($, command)
    if (v.safe) { await update($, counts, c => ({ ...c, passed: c.passed + 1 })); return next(e) }
    await update($, counts, c => ({ ...c, held: c.held + 1, last: v.why }))
    return { decision: 'ask', reason: `second opinion says NO: ${v.why}` }
  }).catch(() => ({ decision: 'ask', reason: 'second opinion failed: you decide' }))

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const { Box, Text } = $.ui.resolve(e)
    const c = await read($, counts)
    return (
      <Box>
        <Text dimColor>second opinion: risky calls held: </Text>
        <Text color={c.held ? 'red' : 'green'} bold>{c.held}</Text>
        <Text dimColor>{c.last ? ` | fork said: ${c.last}` : ' | safe calls pass untouched'}</Text>
      </Box>
    )
  })
}
