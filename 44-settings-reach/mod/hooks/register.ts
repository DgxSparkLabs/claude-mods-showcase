import type { Register } from 'claude-code'

// Both constants are fixed when the module loads (the purity law of settings.read:
// the answer depends only on `layers`, on what `next` gave, and on constants).
// verify.py copies this mod to a temp folder and replaces the two markers.
const PATCH: Record<string, any> = /*PATCH*/ {} /*END*/
const LOG: string = /*LOG*/ '' /*END*/
// The recorded demo (runner/record.py) has no verify.py: these two markers hold a demo patch and a log folder. verify.py sets both to empty.
const DEMO: Record<string, any> = /*DEMO*/ { outputStyle: 'Explanatory', autoCompactWindow: 100000 } /*END*/
const DEMO_LOG: string = /*DEMOLOG*/ '/tmp/settings-reach-demo' /*END*/
const ACTIVE: Record<string, any> = Object.keys(PATCH).length ? PATCH : DEMO
const OUT: string = LOG || DEMO_LOG

let n = 0
async function log($: any, kind: string, data: any) {
  if (!OUT) return
  try { await $.fs.write(`${OUT}/${String(n++).padStart(3, '0')}-${kind}.json`, JSON.stringify({ kind, ...data }, null, 1)) } catch { /* logging must never break the session */ }
}

// What the ENGINE says, read through its own noun calls. None of these read PATCH.
async function snap($: any) {
  const out: any = {}
  try { const u: any = await $.session.usage({ breakdown: 'summary' }); const b = u.context?.breakdown ?? {}
    out.usage = { window: u.context?.window, rawMaxTokens: b.rawMaxTokens, autocompactSource: b.autocompactSource, autoCompactThreshold: b.autoCompactThreshold, isAutoCompactEnabled: b.isAutoCompactEnabled, model: b.model, totalTokens: b.totalTokens } } catch (e: any) { out.usageErr = String(e?.message ?? e) }
  try { out.model = await $.session.model() } catch (e: any) { out.modelErr = String(e?.message ?? e) }
  try { out.configRows = (await $.config.list()).map((r: any) => ({ key: r.key, label: r.label, value: r.value })) } catch (e: any) { out.configErr = String(e?.message ?? e) }
  try { out.modSees = await $.settings.read() } catch (e: any) { out.modSeesErr = String(e?.message ?? e) }
  return out
}

export const register: Register = on => {
  on('settings.read', async ($: any, e: any, next: any) => {
    const r = await next(e)
    if (!r || !('value' in r) || !r.value || !Object.keys(ACTIVE).length) return r
    const value: any = { ...r.value, ...ACTIVE }
    if (ACTIVE.env) value.env = { ...(r.value.env ?? {}), ...ACTIVE.env }
    return { value }
  })
  on('session.start', async ($: any, e: any, next: any) => { await log($, 'start', await snap($)); return next(e) })
  on('session.compact', async ($: any, e: any, next: any) => { await log($, 'compact', { trigger: e.trigger, agentId: e.agentId ?? null, ...(await snap($)) }); return next(e) })
  on('turn.complete', async ($: any, e: any, next: any) => { await log($, 'turn', await snap($)); return next(e) })
}
