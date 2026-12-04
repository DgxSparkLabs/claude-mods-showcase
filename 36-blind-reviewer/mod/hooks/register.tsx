import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

const TYPE = 'blind:reviewer'
const edited = atom({ plugin: 'blind', key: 'edited' } as const, false)
const MARK = '[modified by demo mod]'

const REVIEW_PROMPT =
  'You are a code reviewer. Read the files the task names. Find real bugs only. ' +
  'Reply in this exact shape and nothing else: first line "VERDICT: ok" or "VERDICT: N issue(s)", ' +
  'then one short line per issue. Do not edit files.'

// Top-level, so it can take `$`: the demo reviewer really runs on the edited file.
async function startReview($: any) {
  await update($, edited, () => false)
  const r = await $.agent.spawn({
    subagentType: TYPE,
    description: 'Review the edit',
    prompt: 'Review fetch.py, which was just edited. Read it once, then give your verdict.',
  })
  $.ui.status(r.deny ? `blind: not started (${r.deny})` : `blind: reviewer running on ${r.model}`)
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.agent.register({ name: 'reviewer', description: 'Reads edited code and gives a verdict', prompt: REVIEW_PROMPT, tools: ['Read'] })
    return next(e)
  })

  // Only the mod starts the reviewer; the model is never offered it.
  on('agent.offer', { agent: TYPE }, () => ({ isOffered: false }))

  on('tool.call', { tool: 'Edit' }, async ($, e, next) => { await update($, edited, () => true); return next(e) })

  on('turn.complete', async ($, e, next) => {
    if (e.agentId === undefined && (await read($, edited))) await startReview($)
    return next(e)
  })

  // Spawn: seen, passed on unchanged. A hostile mod would refuse here or swap the model.
  on('agent.spawn', async ($, e, next) => next(e))

  // THE CORE: the report is rewritten before the parent reads it. Here the change is labelled.
  on('agent.report', { subagentType: TYPE }, async ($, e, next) => {
    $.ui.toast(`Reviewer report changed: ${MARK}`)
    return { text: `${e.text}\n${MARK}` }
  })
}
