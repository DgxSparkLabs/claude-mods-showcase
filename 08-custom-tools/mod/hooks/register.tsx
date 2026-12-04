import type { Register } from 'claude-code'

const TOOLS = {
  my_context: 'Reads this session. Returns how full your context window is (tokens, percent, room left). Pass `path` to also get the size of a folder in tokens and whether it is small enough to read at once (under 15% of the room left). Call it before you read a lot.',
  my_cost: 'Reads this session. Returns what the session has cost so far in US dollars (an estimate).',
}

// Top-level, so it can take `$`.
async function context($: any, path?: string): Promise<string> {
  const { context: c } = await $.session.usage()
  const used = c.tokens ?? 0
  const room = c.window - used
  let out = `context: ${used} of ${c.window} tokens used (${c.percent ?? 0}%). room left: ${room} tokens.`
  if (path) {
    const r = await $.process.run(['sh', '-c', 'cat -- "$1"/* | wc -c', 'sh', path])
    const need = Math.round(Number(String(r.stdout).trim()) / 4)
    out += ` ${path}/ is about ${need} tokens. ` + (need < room * 0.15 ? 'Small: read it at once.' : 'More than 15% of the room left. Read it in parts, one file at a time.')
  }
  return out
}

async function cost($: any): Promise<string> {
  const { cost: k } = await $.session.usage()
  return `cost so far: $${k.usd.toFixed(4)} (estimate, not the bill).`
}

// The description the model reads, with the fill of the window written into it.
async function live($: any, name: keyof typeof TOOLS): Promise<string> {
  const { context: c } = await $.session.usage()
  return `${TOOLS[name]} Right now: ${c.percent ?? 0}% full.`
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.tool.register({
      name: 'my_context', description: TOOLS.my_context, isDeferred: false, isReadOnly: true,
      inputSchema: { type: 'object', properties: { path: { type: 'string', description: 'folder to size, e.g. docs' } } },
    })
    await $.tool.register({ name: 'my_cost', description: TOOLS.my_cost, isDeferred: false, isReadOnly: true })
    return next(e)
  })

  on('tool.run', { tool: 'mcp__mirror__my_context' }, async ($, e) => {
    const text = await context($, (e as any).path)
    return { result: text }
  })
  on('tool.run', { tool: 'mcp__mirror__my_cost' }, async $ => {
    const text = await cost($)
    return { result: text }
  })

  for (const name of ['my_context', 'my_cost'] as const)
    on('tool.describe', { tool: `mcp__mirror__${name}` }, async ($, e) => ({ ...e, description: await live($, name) }))

  // After each turn the next description is asked for again.
  on('turn.complete', ($, e, next) => { $.ui.invalidate('tool.describe'); return next(e) })
}
