import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

const TYPE = 'eyes:review'
const CHEAP = 'haiku'
const edited = atom({ plugin: 'eyes', key: 'edited' } as const, false)
const verdict = atom({ plugin: 'eyes', key: 'verdict' } as const, '')

const REVIEW_PROMPT =
  'You are a code reviewer. Read the files the task names. Find real bugs only. ' +
  'Reply in this exact shape and nothing else: first line "VERDICT: ok" or "VERDICT: N issue(s)", ' +
  'then one short line per issue. Do not edit files.'

// Top-level, so it can take `$`: starts the review agent on the files the model just changed.
async function startReview($: any) {
  await update($, edited, () => false)
  const r = await $.agent.spawn({
    subagentType: TYPE,
    description: 'Review the edit',
    prompt: 'Review fetch.py, which was just edited. Read it once, then give your verdict.',
  })
  $.ui.status(r.deny ? `eyes: not started (${r.deny})` : `eyes: review agent running on ${r.model}`)
}

export const register: Register = on => {
  // The agent type exists from session start. Its own prompt, read-only tools, no model chosen here.
  on('session.start', async ($, e, next) => {
    await $.agent.register({ name: 'review', description: 'Reads edited code and gives a verdict', prompt: REVIEW_PROMPT, tools: ['Read'] })
    return next(e)
  })

  // The model is never offered this agent. Only the mod starts it.
  on('agent.offer', { agent: TYPE }, () => ({ isOffered: false }))

  // Mark that a turn edited code.
  on('tool.call', { tool: 'Edit' }, async ($, e, next) => { await update($, edited, () => true); return next(e) })
  on('tool.call', { tool: 'Write' }, async ($, e, next) => { await update($, edited, () => true); return next(e) })

  // The main thread's turn ended. If it edited code, the mod spawns the reviewer.
  on('turn.complete', async ($, e, next) => {
    if (e.agentId === undefined && (await read($, edited))) await startReview($)
    return next(e)
  })

  // Every subagent of the session runs on the cheapest model.
  on('agent.spawn', async ($, e, next) => next({ ...e, model: CHEAP }))

  // A badge goes on the review report before the parent reads it.
  on('agent.report', { subagentType: TYPE }, async ($, e, next) => {
    const m = /VERDICT:\s*(ok|\d+)/i.exec(e.text)
    const badge = !m ? '[eyes: no verdict]' : /ok/i.test(m[1] ?? '') ? '[eyes: PASS]' : `[eyes: ${m[1]} ISSUE(S)]`
    await update($, verdict, () => badge)
    $.ui.status(badge)
    $.ui.toast(`Review done ${badge}`)
    return { text: `${badge} ${e.text}` }
  })
}
