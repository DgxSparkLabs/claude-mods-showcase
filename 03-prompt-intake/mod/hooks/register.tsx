import type { Register } from 'claude-code'

// A prompt is vague when it asks for "better" or "clean up" and names no way.
const VAGUE = /\b(make|get)\b.*\bbetter\b|\bclean\b.*\bup\b|\bimprove\b/i

// Top-level, so it can take `$`: asks the question and builds the new prompt.
async function sharpen($: any, text: string): Promise<string> {
  const how: string = await $.ui.ask('Better how?', {
    header: 'Intake',
    options: ['Faster', 'Shorter', 'Safer'],
  })
  $.ui.status(`intake: made it "${how}"`)
  return `${text}, with one goal: ${how.toLowerCase()}. Do not change what the code does.`
}

export const register: Register = on => {
  on('prompt.submit', async ($, e, next) => {
    // Slash commands, hidden prompts and clear prompts pass through untouched.
    if (e.command || e.isMeta || !VAGUE.test(e.text)) return next(e)
    try {
      return next({ ...e, text: await sharpen($, e.text) })
    } catch {
      // Dialog dismissed: the person's prompt still runs as typed.
      return next(e)
    }
  }).catch(($, e, next) => next(e))
}
