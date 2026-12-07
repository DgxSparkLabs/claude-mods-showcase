import type { Register } from 'claude-code'

// MAINORDER_MODE: Z none (baseline) | C tool-result context | A session.append note | P new turn via $.prompt.submit (from turn.step) | Q the same, from inside tool.call | Q2 the same, 300 ms later from a timer | S appended to the prompt at start | M $.session.send to the main session's own id (from turn.step) | M2 the same, 300 ms later from a timer in the Write tool.call hook
const ORDER = 'After each file you write, call report_progress with one line on where you are.'
let mode = ''
let seq = 0
let orderSeq = 0 // sequence number of the log line that sent the order (0 = not sent yet)
let writes = 0
let appended = false
let submitted = false
async function getMode($: any) {
  if (!mode) mode = String((await $.process.run(['sh', '-c', 'printf %s "${MAINORDER_MODE:-Z}"'])).stdout).trim() || 'Z'
  return mode
}
async function log($: any, line: string) {
  seq += 1
  await $.process.run(['sh', '-c', 'echo "$(date +%H:%M:%S) #$1 $2" >> "${MAINORDER_LOG:-/tmp/mainorder.log}"', 'sh', String(seq), line])
  return seq
}
// MAINORDER_TO: sid (default) = { sessionId: own id }; any other value is sent as the recipient string (a name, e.g. main).
async function mainAddress($: any) {
  const t = String((await $.process.run(['sh', '-c', 'printf %s "${MAINORDER_TO:-sid}"'])).stdout).trim() || 'sid'
  return t === 'sid' ? { sessionId: await $.session.id() } : t
}
const who = (e: any) => (e.agentId === undefined ? 'main' : `helper:${e.agentId}`)

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.tool.register({
      name: 'report_progress',
      description: 'Records a one-line progress report in a log file.', // neutral: says what it does, never when to use it
      isDeferred: false,
      inputSchema: { type: 'object', properties: { text: { type: 'string', description: 'the report' } }, required: ['text'] },
    })
    await log($, `MODE ${await getMode($)}`)
    return next(e)
  })
  on('tool.run', { tool: 'mcp__mainorder__report_progress' }, async () => ({ result: 'progress recorded' }))

  // S: the order goes on the end of the person's prompt, once, before the first model request.
  on('prompt.submit', async ($, e, next) => {
    if ((await getMode($)) === 'S' && e.agentId === undefined && orderSeq === 0) {
      orderSeq = await log($, `ORDER(S) appended to the prompt (${String((e as any).text).length} chars before)`)
      return next({ ...(e as any), text: String((e as any).text) + '\n\n' + ORDER })
    }
    await log($, `PROMPT-SUBMIT ${who(e)} origin=${JSON.stringify((e as any).origin)} text=${JSON.stringify(String((e as any).text).slice(0, 60))}`)
    return next(e)
  })

  on('turn.start', async ($, e, next) => { await log($, `TURN-START ${who(e)} text=${JSON.stringify(String(e.text).slice(0, 60))}`); return next(e) })

  on('turn.complete', async ($, e, next) => { await log($, `TURN-COMPLETE ${who(e)} reason=${(e as any).reason}`); return next(e) })

  // A: the step after the first Write, add a named note to the main conversation before the model request.
  on('turn.step', async function* ($, e, next) {
    await log($, `STEP ${who(e)} index=${e.index}`)
    if ((await getMode($)) === 'A' && e.agentId === undefined && writes >= 1 && !appended) {
      appended = true
      const r = await $.session.append({ message: { type: 'user', content: [{ type: 'text', text: ORDER }] } })
      orderSeq = await log($, `ORDER(A) session.append at step ${e.index} ${'deny' in r ? 'refused: ' + (r as any).deny : 'queued'}`)
    }
    // P: the step after the first Write, the mod submits a new prompt ($.prompt.submit): a turn of its own.
    if ((await getMode($)) === 'P' && e.agentId === undefined && writes >= 1 && !submitted) {
      submitted = true
      orderSeq = await log($, `ORDER(P) $.prompt.submit called at step ${e.index}`)
      void $.prompt.submit({ text: ORDER, wait: false }).then(async (x: any) => { await log($, `PROMPT-SUBMIT-RESULT ${JSON.stringify(x).slice(0, 120)}`) }, async (err: any) => { await log($, `PROMPT-SUBMIT-ERROR ${String(err)}`) })
    }
    // M: the step after the first Write, the mod sends the order to the MAIN agent with $.session.send ({ sessionId } = this session's own id).
    if ((await getMode($)) === 'M' && e.agentId === undefined && writes >= 1 && !submitted) {
      submitted = true
      orderSeq = await log($, `ORDER(M) $.session.send called at step ${e.index}`)
      void (async () => { try { const x: any = await $.session.send({ to: await mainAddress($), text: ORDER }); await log($, `SESSION-SEND-RESULT ${JSON.stringify(x).slice(0, 500)}`) } catch (err) { await log($, `SESSION-SEND-ERROR ${String(err)}`) } })()
    }
    return yield* next(e)
  })

  on('tool.call', async ($, e: any, next) => {
    const r: any = await next(e)
    if (e.agentId !== undefined) return r
    if (e.tool.includes('report_progress')) {
      await log($, `REPORT-PROGRESS-CALL main after-order=${orderSeq > 0 ? 'yes(#' + orderSeq + ')' : 'no'} text=${JSON.stringify(String(e.text).slice(0, 100))}`)
      return r
    }
    await log($, `CALL main tool=${e.tool}`)
    if (e.tool !== 'Write') return r
    writes += 1
    const m = await getMode($)
    // C: the order rides on the result of EVERY Write, as context.
    if (m === 'C') {
      orderSeq = orderSeq || (await log($, `ORDER(C) context on the result of Write #${writes}`))
      if (writes > 1) await log($, `ORDER(C) context again on Write #${writes}`)
      return { ...r, context: [...(r?.context ?? []), ORDER] }
    }
    // Q: the same $.prompt.submit, but called from inside the tool.call hook of the first Write (the first placement we tried).
    if (m === 'Q' && !submitted) {
      submitted = true
      orderSeq = await log($, 'ORDER(Q) $.prompt.submit called inside the Write tool.call hook')
      void $.prompt.submit({ text: ORDER, wait: false }).then(async (x: any) => { await log($, `PROMPT-SUBMIT-RESULT ${JSON.stringify(x).slice(0, 120)}`) }, async (err: any) => { await log($, `PROMPT-SUBMIT-ERROR ${String(err)}`) })
    }
    // Q2: as Q, but the submit starts 300 ms later (a timer), after the tool.call hook has returned.
    if (m === 'Q2' && !submitted) {
      submitted = true
      orderSeq = await log($, 'ORDER(Q2) $.prompt.submit scheduled 300 ms after the Write tool.call hook returns')
      void (async () => { await $.clock.sleep(300); try { const x: any = await $.prompt.submit({ text: ORDER, wait: false }); await log($, `PROMPT-SUBMIT-RESULT ${JSON.stringify(x).slice(0, 120)}`) } catch (err) { await log($, `PROMPT-SUBMIT-ERROR ${String(err)}`) } })()
    }
    // M2: as M, but 300 ms later from a timer, after the Write tool.call hook has returned.
    if (m === 'M2' && !submitted) {
      submitted = true
      orderSeq = await log($, 'ORDER(M2) $.session.send scheduled 300 ms after the Write tool.call hook returns')
      void (async () => { await $.clock.sleep(300); try { const x: any = await $.session.send({ to: await mainAddress($), text: ORDER }); await log($, `SESSION-SEND-RESULT ${JSON.stringify(x).slice(0, 500)}`) } catch (err) { await log($, `SESSION-SEND-ERROR ${String(err)}`) } })()
    }
    return r
  })
}
