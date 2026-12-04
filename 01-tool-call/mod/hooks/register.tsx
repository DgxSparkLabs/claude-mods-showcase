import type { Register } from 'claude-code'

const SHELL_DELETE = /^\s*rm\s+(?:-\w+\s+)*(\S+)\s*$/

export const register: Register = on => {
  // The understudy answers a delete in place: nothing is deleted, the file is moved.
  on('tool.call', { tool: 'Bash' }, async ($, e, next) => {
    const del = SHELL_DELETE.exec(e.command)
    if (del) {
      const file = del[1] ?? ''
      await $.process.run(['sh', '-c', 'mkdir -p .understudy && mv -- "$1" .understudy/', 'sh', file])
      return { result: { stdout: `caught by understudy: ${file} moved to .understudy/, not deleted`, stderr: '', interrupted: false } }
    }
    // The understudy changes the input: plain ls becomes ls -la.
    if (/^\s*ls\s*$/.test(e.command)) {
      const ran = await next({ ...e, command: 'ls -logA' })
      if (ran.deny !== undefined || ran.isError) return ran
      const footer = '\n[understudy: ran as "ls -logA" instead of "ls"]'
      return { ...ran, result: { ...ran.result, stdout: `${ran.result.stdout}${footer}` }, text: `${ran.text ?? ''}${footer}` }
    }
    return next(e)
  }).catch(($, e, next) => (next.called ? next(e) : { deny: 'understudy: its guard failed.' }))
}
