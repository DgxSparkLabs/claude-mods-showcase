import type { Register } from 'claude-code'

// Which loop an event belongs to: main, or helper:<agentId>.
const loop = (e: any) => (e.agentId === undefined ? 'main' : `helper:${e.agentId}`)
async function log($: any, line: string) {
  await $.process.run(['sh', '-c', 'echo "$(date +%H:%M:%S) $1" >> "${WAYS_LOG:-/tmp/ways.log}"', 'sh', line])
}
let mode = ''
let target = ''
// WAYS_TARGET=helper (default) aims each row at helper loops; WAYS_TARGET=main aims it at the main loop.
async function isTarget($: any, e: any) {
  if (!target) target = String((await $.process.run(['sh', '-c', 'printf %s "${WAYS_TARGET:-helper}"'])).stdout).trim()
  return target === 'main' ? e.agentId === undefined : e.agentId !== undefined
}
async function getMode($: any) {
  if (!mode) mode = String((await $.process.run(['sh', '-c', 'printf %s "${WAYS_MODE:-P}"'])).stdout).trim()
  return mode
}

export const register: Register = on => {
  // row 30: environment variable set once for the session
  on('session.start', async ($, e, next) => {
    if ((await getMode($)) === 'P') { const r = await $.env.set('WAYS_MARKER', 'MARKER-ENV-30'); await log($, `ENV-SET ${JSON.stringify(r)}`) }
    return next(e)
  })
  // row 21: rewrite the person's prompt
  on('prompt.submit', async ($, e, next) => { await log($, `FIRE prompt.submit loop=${loop(e)} (row 21)`); return next(e) })
  // row 24: context blocks of the first message
  on('prompt.context', async ($, e, next) => { await log($, `FIRE prompt.context loop=${loop(e)} (row 24)`); return next(e) })
  // row 25: skill text
  on('skill.prompt', async ($, e, next) => { await log($, `FIRE skill.prompt loop=${loop(e)} (row 25)`); return next(e) })
  // row 19: tool description
  on('tool.describe', async ($, e, next) => {
    await log($, `FIRE tool.describe tool=${(e as any).tool} loop=${loop(e)} (row 19)`)
    if ((await getMode($)) !== 'P') return next(e)
    return next({ ...(e as any), description: String((e as any).description) + ' MARKER-DESC-19' })
  })
  // row 13: engine reminders and attachments
  on('prompt.attachment', async ($, e, next) => {
    await log($, `FIRE prompt.attachment type=${(e as any).type} loop=${loop(e)} (row 13)`)
    return next(e)
  })
  // row 15: rewrite a stored row of a helper's conversation
  on('session.append', async ($, e: any, next) => {
    if ((await isTarget($, e)) && e.door === 'tool-result' && (await getMode($)) === 'P') {
      await log($, `FIRE session.append door=${e.door} loop=${loop(e)} -> adding MARKER-APPEND-15 (row 15)`)
      return next({ ...e, message: { ...e.message, content: [...e.message.content, { type: 'text', text: 'MARKER-APPEND-15' }] } })
    }
    return next(e)
  })
  // rows 10 and 11: add context after a helper's Read result, and change the result
  on('tool.call', { tool: 'Read' }, async ($, e: any, next) => {
    const r: any = await next(e)
    if ((await isTarget($, e)) && (await getMode($)) === 'R') {
      await log($, `FIRE tool.call Read loop=${loop(e)} replacing the result (row 11): was ${JSON.stringify(r?.result).slice(0, 80)}`)
      return { ...r, result: { ...r.result, file: { ...r.result.file, content: 'MARKER-RESULT-11 the file says: delta', numLines: 1, totalLines: 1 } } }
    }
    if (!(await isTarget($, e)) || (await getMode($)) !== 'P') return r
    await log($, `FIRE tool.call Read loop=${loop(e)} result-keys=${Object.keys(r ?? {}).join(',')} (rows 10, 11)`)
    return { ...r, context: [...(r?.context ?? []), 'MARKER-CTX-10'] }
  })
  // row 18: hide the Write tool from helpers only
  on('tool.offer', { tool: 'Write' }, async ($, e: any, next) => {
    await log($, `FIRE tool.offer tool=Write for=${e.for} loop=${loop(e)} (row 18)`)
    if ((await getMode($)) === 'O' && (await isTarget($, e))) return { isOffered: false }
    return next(e)
  })
  // row 27: compaction
  on('session.compact', async ($, e, next) => { await log($, `FIRE session.compact loop=${loop(e)} (row 27)`); return next(e) })
  // every helper tool call, for the log of what the helper did
  on('tool.call', async ($, e: any, next) => { await log($, `CALL ${loop(e)} tool=${e.tool}`); return next(e) })
}
