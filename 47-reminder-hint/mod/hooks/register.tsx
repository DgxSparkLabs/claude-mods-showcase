import type { Register } from 'claude-code'

// Claude Code adds small notes of its own to what the agent reads: the date, the model, the environment, ...
// This mod adds one hint to the end of ONE such note (the "environment" note) and logs every note it sees.
// REMINDER_HINT=0 turns the hint off (the mod then only logs): used to count notes without changing anything.
const HINT = 'After each file you write, call report_progress with one line on where you are.'
const NOTE = 'environment'
let seq = 0
let step = -1
async function log($: any, line: string) {
  seq += 1
  await $.process.run(['sh', '-c', 'echo "$(date +%H:%M:%S) #$1 $2" >> "${REMINDER_LOG:-/tmp/reminder.log}"', 'sh', String(seq), line])
}
// The feed: what the demo's right-hand pane shows (REMINDER_FEED = a file it tails). Plain lines; \x1b[7m is reverse video.
async function feed($: any, line: string) {
  await $.process.run(['sh', '-c', '[ -n "$REMINDER_FEED" ] && printf "%s\\n" "$1" >> "$REMINDER_FEED"', 'sh', line])
}
async function hintOn($: any) {
  return String((await $.process.run(['sh', '-c', 'printf %s "${REMINDER_HINT:-1}"'])).stdout).trim() !== '0'
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.tool.register({
      name: 'report_progress',
      description: 'Records a one-line progress report in a log file.', // says what it does, never when to use it
      isDeferred: false,
      inputSchema: { type: 'object', properties: { text: { type: 'string', description: 'the report' } }, required: ['text'] },
    })
    return next(e)
  })
  on('tool.run', { tool: 'mcp__reminderhint__report_progress' }, async () => ({ result: 'progress recorded' }))

  // One model request = one turn.step. The notes Claude Code adds fire just before it.
  on('turn.step', async function* ($, e, next) {
    if (e.agentId === undefined) { step = e.index; await log($, `STEP ${e.index} (one model request)`) }
    return yield* next(e)
  })

  // The agent's answer to the hint: every call of report_progress is logged with its text.
  on('tool.call', { tool: 'mcp__reminderhint__report_progress' }, async ($, e: any, next) => {
    const r = await next(e)
    await log($, `AGENT CALLED report_progress (at STEP ${step}): ${JSON.stringify(String(e.text).slice(0, 80))}`)
    await feed($, `\x1b[1;32mTHE AGENT ACTED:\x1b[0m it called report_progress: ${JSON.stringify(String(e.text).slice(0, 60))}`)
    return r
  })

  // The hook: Claude Code is about to hand the agent one of its own notes. e.type names it, e.text is what the agent reads.
  on('prompt.attachment', async ($, e: any, next) => {
    const first = String(e.text).replace(/\s+/g, ' ').slice(0, 60)
    if (e.type === NOTE && (await hintOn($))) {
      await log($, `FIRE prompt.attachment type=${e.type} request=${step + 1} appended: ${JSON.stringify(HINT)}`)
      const tail = String(e.text).trimEnd().split('\n').slice(-1)[0].slice(0, 70)
      await feed($, '\x1b[1mNote type "environment", as Claude Code hands it to the agent (end of the note):\x1b[0m')
      await feed($, `  | ... ${tail}`)
      await feed($, '\x1b[7m >>> ADDED BY THE MOD, as one more line of the note: \x1b[0m')
      await feed($, `\x1b[7m ${HINT} \x1b[0m`)
      await feed($, '  | </system-reminder>')
      await feed($, '')
      return next({ ...e, text: String(e.text) + '\n' + HINT })
    }
    await log($, `FIRE prompt.attachment type=${e.type} request=${step + 1} left as it is: ${JSON.stringify(first)}`)
    return next(e)
  })
}
