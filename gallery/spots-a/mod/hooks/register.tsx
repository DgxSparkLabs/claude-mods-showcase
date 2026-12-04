import type { Register } from 'claude-code'

// Which spot is lit now, and its option. `/show StatusLine` lights one; `/show off` clears it.
let shown = ''
let opt = ''
const MAG = 'magenta'
const NONE = 0x01000000

// Raster cells: [code point, foreground, background] as three little-endian u32 per cell.
function pack(words: number[]): string {
  return new Uint8Array(Uint32Array.from(words).buffer).toBase64()
}

// A sparse magenta dot grid for the Underlay: the layer under the whole window.
function dots(w: number, h: number): string {
  const words: number[] = []
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const on = (x + y * 3) % 7 === 0
    words.push(on ? 0x2591 : 0x20, on ? 0xd02ad0 : 0x000000, NONE)
  }
  return pack(words)
}

const is = (n: string) => shown === n

// Top-level, so it can take `$`: lets a script light a spot that shows only in a fresh box, by writing its name into .gallery-show.
async function poll($: any): Promise<void> {
  const want = String(await $.fs.read('.gallery-show').catch(() => '')).trim()
  if (want && want !== shown) { shown = want; $.ui.toast(`AFTER: ${want} is on`, { timeoutMs: 8000 }); $.ui.invalidate('ui.render') }
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'show', description: 'Gallery: /show <Name> lights one screen spot, /show off clears it', argumentHint: '<Name>|off' })
    $.ui.toast('BEFORE: plain Claude Code', { timeoutMs: 7000 })
    await $.clock.every(500, () => poll($))
    return next(e)
  })

  on('command.run', { command: 'show' }, async ($, e) => {
    const [name = '', o = ''] = e.args.trim().split(/\s+/)
    if (name === 'before') return { text: 'BEFORE: plain Claude Code. The mod is loaded and changes nothing yet.' }
    if (name === 'off' || name === '') {
      shown = ''; opt = ''
      await $.ui.close({ id: 'gal' }).catch(() => null)
      $.ui.invalidate('ui.render')
      return { text: 'AFTER: back to plain.' }
    }
    shown = name; opt = o
    if (name === 'Pane') await $.ui.open({ id: 'gal', title: 'Pane', rows: 5 })
    if (name === 'Placed') await $.ui.place({ id: 'gal' })
    $.ui.invalidate('ui.render')
    return { text: `AFTER: ${name} is on${o ? ' (' + o + ')' : ''}. Look for the magenta part.` }
  })

  // StatusLine: the line under the prompt, above the hint.
  on('ui.render', { component: 'StatusLine' }, async ($, e, next) => {
    if (!is('StatusLine')) return next(e)
    const { Box, Text } = $.ui.resolve(e)
    return <Box><Text bold color={MAG}>StatusLine: a mod wrote this line ◀</Text></Box>
  })

  // AbovePrompt: the band directly above the prompt box. AbovePromptList also needs a row to wrap.
  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    if (!is('AbovePrompt') && !is('AbovePromptList')) return next(e)
    const { Box, Text } = $.ui.resolve(e)
    return <Box><Text bold color={MAG}>▼ this band is AbovePrompt: a mod row sits right above the prompt box</Text></Box>
  })

  // AbovePromptList: the whole stack of band rows; a hook may wrap, hide or reorder it.
  on('ui.render', { component: 'AbovePromptList' }, async ($, e, next) => {
    if (!is('AbovePromptList')) return next(e)
    const { Box, Text } = $.ui.resolve(e)
    return (
      <Box flexDirection="column" borderStyle="round" borderColor={MAG} paddingX={1}>
        <Text bold color={MAG}>AbovePromptList: this frame wraps every band row</Text>
        {await next(e)}
      </Box>
    )
  })

  // BesidePrompt: a small cell to the right of the prompt. BesidePromptList can hide it.
  on('ui.render', { component: 'BesidePrompt' }, async ($, e, next) => {
    if (!is('BesidePrompt') && !is('BesidePromptList')) return next(e)
    if (e.props.maxColumns < 20) return next(e)
    const { Text } = $.ui.resolve(e)
    return <Text bold color={MAG}>◀ BesidePrompt</Text>
  })
  on('ui.render', { component: 'BesidePromptList' }, async ($, e, next) => {
    if (!is('BesidePromptList') || opt !== 'hide') return next(e)
    return next({ ...e, props: { ...e.props, plugins: e.props.plugins.filter((p: string) => p !== $.plugin.name) } })
  })

  // PromptHint: the dim hint line under the prompt; `tail` adds text after it.
  on('ui.render', { component: 'PromptHint' }, async ($, e, next) => {
    if (!is('PromptHint')) return next(e)
    return next({ ...e, props: { ...e.props, tail: '◀ PromptHint: a mod added this tail' } })
  })

  // Placeholder: the dim example in a fresh, empty prompt box.
  on('ui.render', { component: 'Placeholder' }, async ($, e, next) => {
    if (!is('Placeholder')) return next(e)
    return next({ ...e, props: { ...e.props, text: 'Placeholder: this example text came from a mod ◀' } })
  })

  // SessionMode: the dim mode labels at the right of the footer.
  on('ui.render', { component: 'SessionMode' }, async ($, e, next) => {
    if (!is('SessionMode')) return next(e)
    return next({ ...e, props: { ...e.props, modes: [...e.props.modes, '◀ SessionMode: mod label'] } })
  })

  // Spinner: the animated line while a turn runs.
  on('ui.render', { component: 'Spinner' }, async ($, e, next) => {
    if (!is('Spinner')) return next(e)
    return next({ ...e, props: { ...e.props, message: 'SPINNER: text from a mod', suffix: ' ◀' } })
  })

  // TurnDuration: the line that closes a turn.
  on('ui.render', { component: 'TurnDuration' }, async ($, e, next) => {
    if (!is('TurnDuration')) return next(e)
    return next({ ...e, props: { ...e.props, word: 'TurnDuration (a mod wrote this word), done' } })
  })

  // Welcome: the logo block at the top of the session.
  on('ui.render', { component: 'Welcome' }, async ($, e, next) => {
    if (!is('Welcome')) return next(e)
    const { Box, Text } = $.ui.resolve(e)
    return (
      <Box flexDirection="column" borderStyle="round" borderColor={MAG} paddingX={1}>
        <Text bold color={MAG}>Welcome: the logo is replaced by a mod</Text>
        <Text>model: {e.props.model}</Text>
      </Box>
    )
  })

  // InfoNotice: one dim line under the logo.
  on('ui.render', { component: 'InfoNotice' }, async ($, e, next) => {
    if (!is('InfoNotice')) return next(e)
    return next({ ...e, props: { ...e.props, text: 'InfoNotice: a mod rewrote this notice line', command: null } })
  })

  // Pane: the framed region opened with $.ui.open.
  on('ui.render', { component: 'Pane', requestId: 'gal' }, async ($, e) => {
    const { Box, Text } = $.ui.resolve(e)
    return (
      <Box flexDirection="column">
        <Text bold color={MAG}>Pane: a framed region a mod opened and drew</Text>
        <Text color="cyan">It has a title tab and its own rows.</Text>
      </Box>
    )
  })

  // Placed: a row put at the end of the transcript with $.ui.place.
  on('ui.render', { component: 'Placed' }, async ($, e) => {
    const { Box, Text } = $.ui.resolve(e)
    return (
      <Box borderStyle="round" borderColor={MAG} paddingX={1}>
        <Text bold color={MAG}>Placed: a row a mod put in the transcript</Text>
      </Box>
    )
  })

  // Underlay: a layer under the whole window; it shows on blank cells only.
  on('ui.render', { component: 'Underlay' }, async ($, e, next) => {
    if (!is('Underlay') && !is('UnderlayList')) return next(e)
    const { Box, Raster } = $.ui.resolve(e) as any
    const p: any = e.props
    const w = Math.min(512, p.columns), rows = Math.min(256, p.rows)
    return <Box><Raster key="dots" columns={w} rows={rows} cells={dots(w, rows)} /></Box>
  })
  // UnderlayList: the order of layers; a hook may hide ours.
  on('ui.render', { component: 'UnderlayList' }, async ($, e, next) => {
    if (!is('UnderlayList') || opt !== 'hide') return next(e)
    return next({ ...e, props: { ...e.props, plugins: e.props.plugins.filter((p: string) => p !== $.plugin.name) } })
  })
}
