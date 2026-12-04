import type { Register } from 'claude-code'

// Which block or call is shown now. `/show Box` lights one; `/show off` clears it.
let shown = ''
let tick = 0
let typed = ''
let picked = 'haiku'
let pressed = 0
const MAG = 'magenta'
const NONE = 0x01000000
const PANE = 'blk'
const BLOCKS = ['Box', 'Text', 'Button', 'Input', 'Select', 'Link', 'Code', 'Markdown', 'Progress', 'Client', 'Raster']

// Raster cells: [code point, foreground, background] as three little-endian u32 per cell.
function pack(words: number[]): string {
  return new Uint8Array(Uint32Array.from(words).buffer).toBase64()
}

// A moving colour field: `phase` shifts the bands, so each frame differs.
function field(w: number, h: number, phase: number): string {
  const words: number[] = []
  const chars = [0x2591, 0x2592, 0x2593, 0x2588]
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const v = Math.sin((x + phase) / 3) + Math.cos((y * 2 + phase) / 2)
    const k = Math.floor(((v + 2) / 4) * 4) % 4
    const r = Math.floor(120 + 120 * Math.sin((x + phase) / 5)), b = Math.floor(120 + 120 * Math.cos((y + phase) / 2))
    words.push(chars[k], (r << 16) | (60 << 8) | b, NONE)
  }
  return pack(words)
}

const MD = '# Markdown\nA **bold** word, `inline code` and a [link](https://example.com).\n- first item\n- second item\n\n| prop | meaning |\n|---|---|\n| text | the markdown |'
const CODE = ['function greet(name) {', '  return `hello ${name}`', '}'].join('\n')
const DIFF = ['@@ -1,3 +1,3 @@', ' function greet(name) {', '-  return "hi " + name', '+  return `hello ${name}`', ' }'].join('\n')

// Top-level, so it can take `$`: lets a script change what is shown by writing a name into .gallery-show.
async function poll($: any): Promise<void> {
  tick++
  if (BLOCKS.includes(shown)) $.ui.invalidate('ui.render')
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'show', description: 'Gallery: /show <Name> draws one building block or runs one visual call; /show off clears it', argumentHint: '<Name>|off' })
    $.ui.toast('BEFORE: plain Claude Code', { timeoutMs: 6000 })
    await $.clock.every(700, () => poll($))
    return next(e)
  })

  on('command.run', { command: 'show' }, async ($, e, next) => {
    const name = e.args.trim().split(/\s+/)[0] ?? ''
    if (name === 'before') return { text: 'BEFORE: plain Claude Code. The mod is loaded and changes nothing yet.' }
    if (name === 'off' || name === '') {
      shown = ''
      await $.ui.close({ id: PANE }).catch(() => null)
      $.ui.status(undefined)
      return { text: 'AFTER: back to plain.' }
    }
    shown = name
    typed = ''; pressed = 0; picked = 'haiku'; tick = 0
    if (BLOCKS.includes(name)) {
      await $.ui.open({ id: PANE, title: name, focus: true, closeOnEscape: true, rows: name === 'Markdown' ? 13 : 9 })
      return { text: `AFTER: ${name} is drawn in the pane. Look for the label with the arrow.` }
    }
    if (name === 'ui.toast') $.ui.toast('ui.toast: mod box ◀', { timeoutMs: 9000 })
    if (name === 'ui.status') $.ui.status('ui.status: this line is pinned under the prompt by a mod ◀')
    if (name === 'ui.log') { $.ui.log('ui.log: a mod added this line to the transcript'); $.ui.log('ui.log: like a system notice, dim, never sent to the model') }
    if (name === 'ui.open') await $.ui.open({ id: PANE, title: 'ui.open', rows: 5 })
    if (name === 'ui.place') await $.ui.place({ id: 'row1' })
    if (name === 'ui.blit') {
      await $.ui.open({ id: PANE, title: 'ui.blit', rows: 8 })
      let n = 0
      $.clock.every(500, () => { if (shown === 'ui.blit') $.ui.blit({ requestId: PANE, key: 'live', cells: field(24, 3, n++) }) })
    }
    return { text: `AFTER: ${name} ran. Look for the magenta part.` }
  })

  // The pane draws the one block named by /show, with a label with an arrow beside it.
  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const { Box, Text, Button, Input, Select, Link, Code, Markdown, Progress, Client, Raster } = $.ui.resolve(e) as any
    const tag = (s: string) => <Text bold color={MAG}> ◀ {s}</Text>
    if (shown === 'ui.open') return (
      <Box flexDirection="column">
        <Text bold color={MAG}>ui.open: a mod opened this framed pane</Text>
        <Text color="cyan">It has a title tab and its own rows. Esc or $.ui.close removes it.</Text>
      </Box>)
    if (shown === 'ui.blit') return (
      <Box flexDirection="column">
        <Box><Raster key="live" columns={24} rows={3} cells={field(24, 3, 0)} />{tag('Raster, repainted by $.ui.blit')}</Box>
        <Text dimColor>$.ui.blit swaps the cells 2 times a second, no render pass.</Text>
      </Box>)
    if (shown === 'Box') {
      const styles = ['round', 'double', 'bold', 'single']
      const colors = ['magenta', 'cyan', 'yellow', 'green']
      const dir = Math.floor(tick / 4) % 2 ? 'row' : 'column'
      return (
        <Box flexDirection="column">
          <Box>
            <Box flexDirection={dir} borderStyle={styles[tick % 4]} borderColor={colors[tick % 4]} paddingX={2} paddingY={0}>
              <Box backgroundColor="blue" paddingX={1}><Text>one</Text></Box>
              <Box backgroundColor="magenta" paddingX={1}><Text>two</Text></Box>
              <Box backgroundColor="green" paddingX={1}><Text>three</Text></Box>
            </Box>
            {tag('Box')}
          </Box>
          <Text dimColor>borderStyle={styles[tick % 4]} borderColor={colors[tick % 4]} flexDirection={dir} paddingX=2</Text>
        </Box>)
    }
    if (shown === 'Text') return (
      <Box flexDirection="column">
        <Box><Text bold>bold </Text><Text italic>italic </Text><Text underline>underline </Text><Text strikethrough>strike </Text><Text inverse>inverse </Text><Text dimColor>dim </Text><Text color="cyan">color </Text><Text color="white" backgroundColor="magenta">backgroundColor</Text>{tag('Text')}</Box>
        <Text dimColor>each run above is one Text with one prop</Text>
      </Box>)
    if (shown === 'Button') return (
      <Box flexDirection="column">
        <Box>
          <Button key="b" hotkey="p" variant="primary" label={`p: press me (pressed ${pressed})`}
            onPress={() => { pressed++; $.ui.toast(`Button onPress ran (${pressed})`, { timeoutMs: 3000 }); $.ui.invalidate('ui.render') }} />
          {tag('Button')}
        </Box>
        <Button key="c" plain hotkey="x" label="plain variant, hotkey x" onPress={() => $.ui.toast('plain pressed', { timeoutMs: 3000 })} />
        <Text dimColor>hotkey="p" presses it from the keyboard; onPress runs in the mod</Text>
      </Box>)
    if (shown === 'Input') return (
      <Box flexDirection="column">
        <Box>
          <Input key="i" label="name " placeholder="type here" submitLabel="send" autoFocus
            onInput={(v: string) => { typed = v; $.ui.invalidate('ui.render') }} onSubmit={(v: string) => $.ui.toast(`onSubmit: ${v}`, { timeoutMs: 4000 })} />
          {tag('Input')}
        </Box>
        <Text dimColor>onInput heard: "{typed}"</Text>
      </Box>)
    if (shown === 'Select') return (
      <Box flexDirection="column">
        <Box>
          <Select key="s" label="model " value={picked} autoFocus options={[{ value: 'haiku', label: 'Haiku' }, { value: 'sonnet', label: 'Sonnet' }, { value: 'opus', label: 'Opus' }]}
            onSelect={(v: string) => { picked = v; $.ui.invalidate('ui.render') }} />
          {tag('Select')}
        </Box>
        <Text dimColor>onSelect got: {picked}</Text>
      </Box>)
    if (shown === 'Link') return (
      <Box flexDirection="column">
        <Box><Link href="https://example.com/docs" label="Open the docs" />{tag('Link')}</Box>
        <Box><Link href="https://example.com" /><Text dimColor>  (no label: the URL is the text)</Text></Box>
      </Box>)
    if (shown === 'Code') {
      const diff = Math.floor(tick / 5) % 2 === 1
      return (
        <Box flexDirection="column">
          <Box flexDirection="column">
            <Code source={diff ? DIFF : CODE} language="js" startLine={1} format={diff ? 'diff' : 'source'} />
          </Box>
          <Text bold color={MAG}>▲ Code, format={diff ? "'diff'" : "'source'"}, language=js, startLine=1</Text>
        </Box>)
    }
    if (shown === 'Markdown') return (
      <Box flexDirection="column">
        <Markdown text={MD} />
        <Text bold color={MAG}>▲ Markdown: one element draws headings, lists, tables and links like a reply</Text>
      </Box>)
    if (shown === 'Progress') {
      const v = Math.min(1, tick / 10)
      return (
        <Box flexDirection="column">
          <Box><Box width={50}><Progress label="Indexing" value={v} max={1} valueText={`${Math.round(v * 100)}%`} color="magenta" /></Box>{tag('Progress')}</Box>
          <Box width={50}><Progress label="Unknown end (no value)" /></Box>
          <Text dimColor>value rises with a timer; leave value out when the end is unknown</Text>
        </Box>)
    }
    if (shown === 'Client') return (
      <Box flexDirection="column">
        <Box><Client key="t" module="./ticker.tsx" props={{ n: tick }} width={36} height={3} />{tag('Client')}</Box>
        <Text dimColor>The hook sends props {'{ n: ' + tick + ' }'}; a separate module file draws the cyan box.</Text>
      </Box>)
    if (shown === 'Raster') return (
      <Box flexDirection="column">
        <Box><Raster key="r" columns={24} rows={3} cells={field(24, 3, tick * 2)} />{tag('Raster: colour cells')}</Box>
        <Text dimColor>24 x 3 cells, each [char, fg, bg]; redrawn by the hook every 0.7 s</Text>
      </Box>)
    return <Text>nothing</Text>
  })

  // Placed: a row put at the end of the transcript with $.ui.place.
  on('ui.render', { component: 'Placed' }, async ($, e) => {
    const { Box, Text } = $.ui.resolve(e)
    return (
      <Box borderStyle="round" borderColor={MAG} paddingX={1}>
        <Text bold color={MAG}>ui.place: a row a mod put at the end of the transcript</Text>
      </Box>
    )
  })
}
