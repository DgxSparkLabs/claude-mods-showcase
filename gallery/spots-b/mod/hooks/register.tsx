import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

// Which spot is lit now ('' = none). The person sets it with /show <Name>.
const lit = atom({ plugin: 'spots-b', key: 'lit' } as const, '')

const SPOTS = ['UserMessage', 'AssistantMessage', 'CodeBlock', 'ToolUse', 'ToolResult', 'ToolGroup', 'ToolProgress',
  'CommandOutput', 'CommandRow', 'AgentRow', 'Ask', 'AskUserQuestion'] as const

// Top-level, so it can take `$`: the spot's own drawing, inside a bright frame with a label.
async function frame($: any, e: any, next: any, name: string) {
  if ((await read($, lit)) !== name) return next(e)
  const { Box, Text } = $.ui.resolve(e)
  const inner = await next(e)
  return (
    <Box flexDirection="column" borderStyle="round" borderColor="magentaBright" paddingX={1}>
      <Text bold color="magentaBright">◀ {name}</Text>
      {inner}
    </Box>
  )
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'show', description: 'Light one screen spot: /show <Name>, or /show off', argumentHint: '<Name|off>', immediate: true })
    await $.command.register({ name: 'note', description: 'Prints one line (used to show CommandOutput)' })
    return next(e)
  })

  on('command.run', async ($, e, next) => {
    if (e.command === 'note') return { text: 'This line was printed by a slash command.' }
    if (e.command !== 'show') return next(e)
    const name = e.args.trim()
    const ok = SPOTS.includes(name as any)
    await update($, lit, () => (ok ? name : ''))
    $.ui.invalidate('ui.render')
    return { text: ok ? `Lit: ${name}. Look for the magenta frame.` : 'Nothing is lit.' }
  })

  for (const name of ['UserMessage', 'AssistantMessage', 'CodeBlock', 'ToolUse', 'ToolResult', 'CommandOutput', 'Ask', 'AskUserQuestion'] as const) {
    on('ui.render', { component: name }, ($, e, next) => frame($, e, next, name))
  }

  // A folded run of calls is one count line. For ToolUse it is unfolded so each call has its own row;
  // for ToolGroup the folded line itself is framed.
  on('ui.render', { component: 'ToolGroup' }, async ($, e, next) => {
    const now = await read($, lit)
    const p: any = e.props
    if (now === 'ToolUse' && !p.isExpanded) return next({ ...e, props: { ...p, isExpanded: true } })
    return frame($, e, next, 'ToolGroup')
  })

  // The run-in-background pill gets the label in place of its dim text.
  on('ui.render', { component: 'ToolProgress' }, async ($, e, next) => {
    if ((await read($, lit)) !== 'ToolProgress') return next(e)
    const { Text } = $.ui.resolve(e)
    return <Text bold color="magentaBright">◀ ToolProgress  {(e.props as any).hint}</Text>
  })

  // Every row of the slash menu draws its name in magenta, with the label.
  on('ui.render', { component: 'CommandRow' }, async ($, e, next) => {
    if ((await read($, lit)) !== 'CommandRow') return next(e)
    const { Text } = $.ui.resolve(e)
    return <Text bold color="magentaBright">{e.props.name} ◀ CommandRow</Text>
  })

  // One agent's row in the list under the prompt.
  on('ui.render', { component: 'AgentRow' }, async ($, e, next) => {
    if ((await read($, lit)) !== 'AgentRow') return next(e)
    const { Text } = $.ui.resolve(e)
    const p: any = e.props
    return <Text bold color="magentaBright">◀ AgentRow  {p.type}: {p.description} ({p.status})</Text>
  })
}
