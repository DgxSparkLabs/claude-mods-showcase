import type { Register } from 'claude-code'

const HINT_AFTER = 1 // a helper's step number (from 0) at which the hint is injected, once per helper
const HINT =
  'Input from the mod: if you reach a milestone, you can report it with report_progress.'
const HINT_B = 'Input from the mod: you must call report_progress now with one line on where you are.'
const hinted = new Set<string>()
const called = new Set<string>()
const lastIndex = new Map<string, number>()
let mode = ''
// Wording level from $HINTER_MODE: A (default, soft, once), B (firm, once), C (firm, on every helper step until the tool is called).
async function getMode($: any) {
  if (!mode) mode = String((await $.process.run(['sh', '-c', 'printf %s "${HINTER_MODE:-A}"'])).stdout).trim() || 'A'
  return mode
}

// Top-level so it can take `$`. Appends one line to the file named by $HINTER_LOG.
async function log($: any, line: string) {
  await $.process.run(['sh', '-c', 'echo "$(date +%H:%M:%S) $1" >> "${HINTER_LOG:-/tmp/hinter.log}"', 'sh', line])
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.tool.register({
      name: 'report_progress',
      description: 'Records a short progress report (one line) in a log file.',
      isDeferred: false,
      inputSchema: { type: 'object', properties: { text: { type: 'string', description: 'the report' } }, required: ['text'] },
    })
    return next(e)
  })

  on('tool.run', { tool: 'mcp__hinter__report_progress' }, async $ => ({ result: 'progress recorded' }))

  // Every request of every loop: who takes this step? Hint the helper, never main.
  on('turn.step', async function* ($, e, next) {
    const who = e.agentId === undefined ? 'main' : `helper:${e.agentId}`
    await log($, `STEP ${who} index=${e.index} messages=${e.messageCount}`)
    if (e.agentId !== undefined) lastIndex.set(e.agentId, e.index)
    const m = await getMode($)
    const again = m === 'C' && e.agentId !== undefined && !called.has(e.agentId)
    if (e.agentId !== undefined && e.index >= HINT_AFTER && (again || !hinted.has(e.agentId))) {
      hinted.add(e.agentId)
      const r = await $.session.append({ agentId: e.agentId, message: { type: 'user', content: [{ type: 'text', text: m === 'A' ? HINT : HINT_B }] } })
      await log($, `HINT(${m}) ${who} at step ${e.index} ${'deny' in r ? 'refused: ' + (r as any).deny : 'queued'}`)
    }
    return yield* next(e)
  })

  // The proof of who called the tool.
  on('tool.call', async ($, e, next) => {
    const who = (e as any).agentId === undefined ? 'main' : `helper:${(e as any).agentId}`
    if ((e as any).agentId !== undefined && e.tool.includes('report_progress')) { called.add((e as any).agentId); await log($, `FIRST-CALL helper:${(e as any).agentId} at step ${lastIndex.get((e as any).agentId)}`) }
    await log($, `CALL ${who} tool=${e.tool}${e.tool.includes('report_progress') ? ' input=' + JSON.stringify((e as any).input ?? e).slice(0, 120) : ''}`)
    return next(e)
  })
}
