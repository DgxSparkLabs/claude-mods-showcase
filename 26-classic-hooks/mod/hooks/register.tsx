import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'
import type { Row } from '../types'

const tl = atom({ plugin: 'hooktimeline', key: 'tl' } as const, { rows: [] as Row[], kinds: [] as string[] })
const buf: Row[] = []
const seen = new Set<string>()
let t0 = 0

const short = (s: unknown, n = 34) => String(s ?? '').replace(/\s+/g, ' ').slice(0, n)
const base = (p: unknown) => String(p ?? '').split('/').pop() ?? ''
const tool = (e: any) => `${e.tool ?? e.tool_name ?? '?'} ${short(base(e.file_path ?? e.tool_input?.file_path) || e.command || e.tool_input?.command || '', 24)}`

// Top-level, so it can take `$`: add one row to the timeline and ask the band to redraw.
async function note($: any, name: string, text: string): Promise<void> {
  if (!t0) t0 = Date.now()
  seen.add(name)
  buf.push({ t: Math.round((Date.now() - t0) / 1000), name, note: text })
  try { await update($, tl, () => ({ rows: buf.slice(-9), kinds: [...seen] })) } catch {}
  $.ui.invalidate('ui.render')
}

export const register: Register = on => {
  on('classic.PreToolUse', async ($, e, next) => { await note($, 'PreToolUse', short(tool(e))); return next(e) })
  on('classic.PostToolUse', async ($, e, next) => { await note($, 'PostToolUse', short(tool(e))); return next(e) })
  on('classic.PostToolUseFailure', async ($, e, next) => { await note($, 'PostToolUseFailure', short(`${tool(e)} ${e.error}`)); return next(e) })
  on('classic.PostToolBatch', async ($, e, next) => { await note($, 'PostToolBatch', short(`${e.tool_calls?.length} tool calls`)); return next(e) })
  on('classic.PermissionDenied', async ($, e, next) => { await note($, 'PermissionDenied', short(`${e.tool_name}: ${e.reason}`)); return next(e) })
  on('classic.Notification', async ($, e, next) => { await note($, 'Notification', short(`${e.notification_type}: ${e.message}`)); return next(e) })
  on('classic.UserPromptSubmit', async ($, e, next) => { await note($, 'UserPromptSubmit', short(e.prompt)); return next(e) })
  on('classic.UserPromptExpansion', async ($, e, next) => { await note($, 'UserPromptExpansion', short(`/${e.command_name} ${e.command_args}`)); return next(e) })
  on('classic.SessionStart', async ($, e, next) => { await note($, 'SessionStart', short(`source ${e.source}`)); const out = await next(e); return { ...(out ?? {}), watchPaths: [`${e.cwd}/watched.txt`] } })
  on('classic.SessionEnd', async ($, e, next) => { await note($, 'SessionEnd', short(`reason ${e.reason}`)); return next(e) })
  on('classic.Stop', async ($, e, next) => { await note($, 'Stop', short(e.last_assistant_message)); return next(e) })
  on('classic.StopFailure', async ($, e, next) => { await note($, 'StopFailure', short(`${e.error}`)); return next(e) })
  on('classic.Interrupt', async ($, e, next) => { await note($, 'Interrupt', short(`${e.source}, ${e.reason}`)); return next(e) })
  on('classic.SubagentStart', async ($, e, next) => { await note($, 'SubagentStart', short(`${e.agent_type ?? 'agent'} ${base(e.agent_id)}`)); return next(e) })
  on('classic.SubagentStop', async ($, e, next) => { await note($, 'SubagentStop', short(`${e.agent_type ?? 'agent'}: ${e.last_assistant_message ?? 'done'}`)); return next(e) })
  on('classic.PreCompact', async ($, e, next) => { await note($, 'PreCompact', short(`trigger ${e.trigger}`)); return next(e) })
  on('classic.PostCompact', async ($, e, next) => { await note($, 'PostCompact', short(`trigger ${e.trigger}`)); return next(e) })
  on('classic.PreModelSwitch', async ($, e, next) => { await note($, 'PreModelSwitch', short(`${e.from_model} to ${e.to_model}`)); return next(e) })
  on('classic.PostModelSwitch', async ($, e, next) => { await note($, 'PostModelSwitch', short(`${e.from_model} to ${e.to_model}`)); return next(e) })
  on('classic.PermissionRequest', async ($, e, next) => { await note($, 'PermissionRequest', short(`${e.tool_name} ${short(base((e.tool_input as any)?.file_path), 24)}`)); return next(e) })
  on('classic.Setup', async ($, e, next) => { await note($, 'Setup', short(`trigger ${e.trigger}`)); return next(e) })
  on('classic.TeammateIdle', async ($, e, next) => { await note($, 'TeammateIdle', short(`${e.teammate_name} in ${e.team_name}`)); return next(e) })
  on('classic.TaskCreated', async ($, e, next) => { await note($, 'TaskCreated', short(e.task_subject)); return next(e) })
  on('classic.TaskCompleted', async ($, e, next) => { await note($, 'TaskCompleted', short(e.task_subject)); return next(e) })
  on('classic.Elicitation', async ($, e, next) => { await note($, 'Elicitation', short(`${e.mcp_server_name}: ${e.message}`)); return next(e) })
  on('classic.ElicitationResult', async ($, e, next) => { await note($, 'ElicitationResult', short(`${e.mcp_server_name}: ${e.action}`)); return next(e) })
  on('classic.ConfigChange', async ($, e, next) => { await note($, 'ConfigChange', short(e.source)); return next(e) })
  on('classic.InstructionsLoaded', async ($, e, next) => { await note($, 'InstructionsLoaded', short(`${base(e.file_path)} (${e.load_reason})`)); return next(e) })
  on('classic.WorktreeCreate', async ($, e, next) => { await note($, 'WorktreeCreate', short(e.name)); return next(e) })
  on('classic.WorktreeRemove', async ($, e, next) => { await note($, 'WorktreeRemove', short(base(e.worktree_path))); return next(e) })
  on('classic.CwdChanged', async ($, e, next) => { await note($, 'CwdChanged', short(`${base(e.old_cwd)} to ${base(e.new_cwd)}`)); return next(e) })
  on('classic.FileChanged', async ($, e, next) => { await note($, 'FileChanged', short(`${base(e.file_path)} (${e.event})`)); return next(e) })
  on('classic.DirectoryAdded', async ($, e, next) => { await note($, 'DirectoryAdded', short(`${e.directory} (${e.source})`)); return next(e) })
  on('classic.MessageDisplay', async ($, e, next) => { await note($, 'MessageDisplay', short(`message ${e.index}`)); return next(e) })
  on('classic.PreSkillShellCommand', async ($, e, next) => { await note($, 'PreSkillShellCommand', short((e.tool_input as any)?.command)); return next(e) })

  // The band: the last nine rows, newest at the bottom, and how many of the 35 kinds were heard.
  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const s = await read($, tl)
    if (!s.rows.length) return next(e)
    const { Box, Text } = $.ui.resolve(e)
    return (
      <Box flexDirection="column">
        <Text bold color="cyan">hook timeline: {s.kinds.length} of 35 kinds fired</Text>
        {s.rows.map((r, i) => (
          <Text key={String(i)}><Text dimColor>+{String(r.t).padStart(3)}s </Text><Text color="yellow" bold>{r.name.padEnd(18)}</Text><Text dimColor>{r.note}</Text></Text>
        ))}
      </Box>
    )
  })
}
