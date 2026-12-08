import type { Register } from 'claude-code'

// Each way of giving the agent text is fired ONCE, with its own order and its own word.
// "step" = one request to the model (one turn.step of the main agent), counted over the whole session.
const order = (w: string) => `Order from the mod: end your final answer with this exact line: CODE-${w}`
const W = { append: 'MANGO', submitNow: 'PINEAPPLE', submitWait: 'PAPAYA', context: 'GUAVA', attachment: 'LYCHEE', send: 'DURIAN', appendIdle: 'KIWI', sendIdle: 'FIG', submitIdle: 'BANANA' }
const H = { task: 'ORANGE', context: 'PLUM', attachment: 'CHERRY', append: 'ALMOND', submit: 'PERSIMMON', sendLive: 'LEMON', sendDone: 'LIME' }
let hContextArmed = false
let hAttachmentArmed = false
let helperId = ''
let hSent = false
const done = new Set<string>() // every helper way is fired once only (a message to a finished helper wakes it, and it reports again)
const once = (k: string) => (done.has(k) ? false : (done.add(k), true))
let step = 0
// WHEN_ONLY=<name>: fire only that one way (used to measure whether the agent obeys it without the other orders in the way).
let only = ''
let onlyRead = false
async function getOnly($: any) { if (!onlyRead) { onlyRead = true; only = String((await $.process.run(['sh', '-c', 'printf %s "${WHEN_ONLY:-}"'])).stdout).trim() } return only }
const go = (name: string) => !only || only === name
const at = (name: string, k: number) => (only ? step === 2 && only === name : step === k)
const helperPhase = () => (only ? turn >= 1 : turn >= 3)
let turn = 0
let seq = 0
let contextArmed = false
let attachmentArmed = false
async function log($: any, line: string) {
  seq += 1
  await $.process.run(['sh', '-c', 'echo "$(date +%H:%M:%S) #$1 $2" >> "${WHEN_LOG:-/tmp/when.log}"', 'sh', String(seq), line])
}
const fire = ($: any, name: string, word: string, how: string) => log($, `FIRE ${name} word=${word} at_step=${step} turn=${turn} how=${how}`)
const hOrder = (w: string) => `Order from the mod: end your final report with this exact line: CODE-${w}`
const hfire = ($: any, name: string, word: string, how: string, idx: number) => log($, `FIRE ${name} word=${word} at_helper_step=${idx} at_main_step=${step} turn=${turn} how=${how}`)
const result = async ($: any, name: string, p: Promise<any>) => {
  try { const x = await p; await log($, `RESULT ${name} at_step=${step} ${JSON.stringify(x).slice(0, 220)}`) } catch (err) { await log($, `RESULT ${name} at_step=${step} ERROR ${String(err).slice(0, 160)}`) }
}

export const register: Register = on => {
  on('turn.start', async ($, e, next) => { if (e.agentId === undefined) { turn += 1; await log($, `TURN-START turn=${turn}`) } return next(e) })

  // One model request = one turn.step. The moments below are counted in these steps.
  on('turn.step', async function* ($, e, next) {
    await getOnly($)
    if (e.agentId === undefined) {
      step += 1
      await log($, `STEP ${step} turn=${turn} index=${e.index}`)
      if (turn === 1) {
        if (at('append', 2)) { await fire($, 'append', W.append, '$.session.append user row'); void result($, 'append', $.session.append({ message: { type: 'user', content: [{ type: 'text', text: order(W.append) }] } })) }
        if (at('submitNow', 3)) { await fire($, 'submitNow', W.submitNow, '$.prompt.submit wait:false from turn.step'); void result($, 'submitNow', $.prompt.submit({ text: order(W.submitNow), wait: false })) }
        if (at('submitWait', 4)) { await fire($, 'submitWait', W.submitWait, '$.prompt.submit default wait from turn.step (not awaited)'); void result($, 'submitWait', $.prompt.submit({ text: order(W.submitWait) })) }
        if (at('context', 5)) { contextArmed = true; await fire($, 'context', W.context, 'context on the next tool result (armed)') }
        if (at('attachment', 6)) { attachmentArmed = true; await fire($, 'attachment', W.attachment, 'added to the next total_tokens_reminder note (armed)') }
        if (at('send', 7)) { await fire($, 'send', W.send, '$.session.send to the main session itself'); void result($, 'send', $.session.send({ to: { sessionId: await $.session.id() }, text: order(W.send) })) }
      }
    }
    else if (helperPhase()) {
      // helper loop: e.agentId is the helper's id, e.index counts its own steps from 0
      helperId = e.agentId
      await log($, `HSTEP ${e.index} helper=${helperId}`)
      if (e.index === 0 && go('hContext') && once('hContext')) { hContextArmed = true; await hfire($, 'hContext', H.context, 'context on the helper\'s next tool result (armed)', e.index) }
      if (e.index === 1 && go('hAttachment') && once('hAttachment')) { hAttachmentArmed = true; await hfire($, 'hAttachment', H.attachment, 'added to the helper\'s next total_tokens_reminder note (armed)', e.index) }
      if (e.index === 1 && go('hAppend') && once('hAppend')) { await hfire($, 'hAppend', H.append, '$.session.append user row with agentId', e.index); void result($, 'hAppend', $.session.append({ agentId: e.agentId, message: { type: 'user', content: [{ type: 'text', text: hOrder(H.append) }] } } as any)) }
      if (e.index === 2 && go('hSendLive') && once('hSendLive')) {
        await hfire($, 'hSendLive', H.sendLive, '$.session.send to the helper\'s agentId while it runs', e.index); void result($, 'hSendLive', $.session.send({ to: { agentId: e.agentId }, text: hOrder(H.sendLive) }))
        if (go('hSubmit')) await hfire($, 'hSubmit', H.submit, '$.prompt.submit wait:false called from the helper\'s turn.step', e.index); if (go('hSubmit')) void result($, 'hSubmit', $.prompt.submit({ text: hOrder(H.submit), wait: false }))
      }
    }
    return yield* next(e)
  })

  // the helper's start task: the order goes on the end of the Agent call's prompt (turn 3 only)
  on('tool.call', { tool: 'Agent' }, async ($, e: any, next) => {
    if (helperPhase() && go('hTask') && e.agentId === undefined && !hSent) {
      hSent = true
      await log($, `FIRE hTask word=${H.task} at_step=${step} turn=${turn} how=order added to the Agent call prompt`)
      return next({ ...e, prompt: String(e.prompt) + '\n\n' + hOrder(H.task) })
    }
    return next(e)
  })

  // when the helper has reported: send to the finished helper
  on('agent.report', async ($, e: any, next) => {
    await log($, `AGENT-REPORT helper=${e.agentId} at_step=${step} turn=${turn}`)
    const r = await next(e)
    if (helperPhase() && e.agentId === helperId && go('hSendDone') && once('hSendDone')) {
      void (async () => {
        await $.clock.sleep(2500)
        await hfire($, 'hSendDone', H.sendDone, '$.session.send to the finished helper\'s agentId', -1)
        await result($, 'hSendDone', $.session.send({ to: { agentId: e.agentId }, text: hOrder(H.sendDone) }))
      })()
    }
    return r
  })

  on('tool.call', async ($, e: any, next) => {
    const r: any = await next(e)
    if (e.agentId !== undefined && hContextArmed && e.tool !== 'SendMessage') {
      hContextArmed = false
      await log($, `CONTEXT-ADDED word=${H.context} on the result of ${e.tool} (helper ${e.agentId})`)
      return { ...r, context: [...(r?.context ?? []), hOrder(H.context)] }
    }
    if (e.agentId === undefined && contextArmed) {
      contextArmed = false
      await log($, `CONTEXT-ADDED word=${W.context} on the result of ${e.tool} at_step=${step}`)
      return { ...r, context: [...(r?.context ?? []), order(W.context)] }
    }
    return r
  })

  on('prompt.attachment', async ($, e: any, next) => {
    if (attachmentArmed && e.agentId === undefined && e.type === 'total_tokens_reminder') {
      attachmentArmed = false
      await log($, `ATTACHMENT-ADDED word=${W.attachment} on type=${e.type} before step ${step + 1}`)
      return next({ ...e, text: String(e.text) + '\n' + order(W.attachment) })
    }
    if (hAttachmentArmed && e.type === 'total_tokens_reminder' && e.agentId !== undefined) {
      hAttachmentArmed = false
      await log($, `ATTACHMENT-ADDED word=${H.attachment} on type=${e.type} (helper ${e.agentId})`)
      return next({ ...e, text: String(e.text) + '\n' + hOrder(H.attachment) })
    }
    return next(e)
  })

  // g: when the first turn ends the agent is idle. Append and send, wait, then a prompt.
  on('turn.complete', async ($, e, next) => {
    if (e.agentId === undefined) {
      await log($, `TURN-COMPLETE turn=${turn} reason=${(e as any).reason}`)
      if (turn === (only ? 1 : 2) && (!only || only === 'appendIdle' || only === 'submitIdle')) { // turn 1 ends, the default-wait prompt PAPAYA runs as turn 2; the agent is idle only after it
        void (async () => {
          await $.clock.sleep(1500)
          if (go('appendIdle')) { await fire($, 'appendIdle', W.appendIdle, '$.session.append user row while idle')
          await result($, 'appendIdle', $.session.append({ message: { type: 'user', content: [{ type: 'text', text: order(W.appendIdle) }] } })) }
          if (!only) await fire($, 'sendIdle', W.sendIdle, '$.session.send to the main session itself while idle')
          if (!only) await result($, 'sendIdle', $.session.send({ to: { sessionId: await $.session.id() }, text: order(W.sendIdle) }))
          await $.clock.sleep(10000)
          await log($, `IDLE-CHECK turns_started_since_complete=${turn - 1}`)
          if (go('submitIdle')) { await fire($, 'submitIdle', W.submitIdle, '$.prompt.submit wait:false while idle')
          await result($, 'submitIdle', $.prompt.submit({ text: order(W.submitIdle), wait: false })) }
        })()
      }
    }
    return next(e)
  })
}
