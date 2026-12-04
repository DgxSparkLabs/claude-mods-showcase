import type { Register } from 'claude-code'

// A token-like string: our fake demo key, or a common real key shape.
const SECRET = /DEMO-KEY-[A-Za-z0-9-]+|\b(?:sk|ghp|xox[bap])[-_][A-Za-z0-9_-]{16,}/g
const MASK = '[MASKED-SECRET]'

const mask = (s: string) => s.replace(SECRET, MASK)

// Masks the text blocks of a row, and the text inside a tool result.
function clean(content: any): any {
  if (typeof content === 'string') return mask(content)
  if (!Array.isArray(content)) return content
  return content.map((b: any) => {
    if (b.type === 'text') return { ...b, text: mask(b.text) }
    if (b.type === 'tool_result') return { ...b, content: clean(b.content) }
    return b
  })
}

export const register: Register = on => {
  on('session.append', ($, e, next) => {
    const content = clean(e.message.content)
    if (JSON.stringify(content) !== JSON.stringify(e.message.content)) {
      $.ui.status('secret never lands: masked a key before it was stored')
    }
    return next({ ...e, message: { ...e.message, content } })
  }).catch(($, e, next) => next(e))
}
