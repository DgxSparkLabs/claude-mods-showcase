import type { Register } from 'claude-code'

// Which block or call is shown now. `/show Box` lights one; `/show off` clears it.
let shown = ''
let tick = 0
let typed = ''
let picked = 'haiku'
let pressed = 0
let counter = 0
let extra = ''
const after = (ms: number, f: () => unknown) => setTimeout(f, ms)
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
  if (BLOCKS.includes(shown) || shown === 'ui.invalidate') { if (shown === 'ui.invalidate' && tick % 2 === 0) counter++; $.ui.invalidate('ui.render') }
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
    if (name === 'ui.ask') void $.ui.ask('ui.ask: which colour should the mod use? ◀', { header: 'ui.ask', options: ['Red', 'Green', 'Blue'] }).then((a: string) => $.ui.log('ui.ask: the dialog resolved to "' + a + '"')).catch(() => $.ui.log('ui.ask: dismissed'))
    if (name === 'ui.close') {
      await $.ui.open({ id: PANE, title: 'ui.close', rows: 5 })
      after(6000, async () => { await $.ui.close({ id: PANE }); $.ui.log('ui.close: the mod closed its pane ◀ (it was open a moment ago)') })
    }
    if (name === 'ui.scroll') {
      await $.ui.open({ id: PANE, title: 'ui.scroll', rows: 6, focus: true })
      after(4000, async () => { const r = await $.ui.scroll({ in: PANE, to: 'end' }); $.ui.log('ui.scroll: scrolled the pane to its end, result ' + JSON.stringify(r)) })
    }
    if (name === 'ui.focus') {
      await $.ui.open({ id: PANE, title: 'ui.focus', rows: 6, focus: true, closeOnEscape: true })
      after(4000, async () => { const r = await $.ui.focus({ requestId: PANE, key: 'third' }); $.ui.log('ui.focus: moved the focus ring to the third button, result ' + JSON.stringify(r)) })
    }
    if (name === 'ui.invalidate') { counter = 0; await $.ui.open({ id: PANE, title: 'ui.invalidate', rows: 5 }) }
    if (name === 'ui.panes') {
      await $.ui.open({ id: 'second', title: 'second pane', rows: 3 })
      await $.ui.open({ id: PANE, title: 'ui.panes', rows: 8 })
      const list = await $.ui.panes()
      extra = list.map((p: any) => `${p.id}  "${p.title}"  shown=${p.isShown} focused=${p.isFocused} placed=${p.isPlaced}`).join('\n')
    }
    if (name === 'ui.resolve') await $.ui.open({ id: PANE, title: 'ui.resolve', rows: 8 })
    if (name === 'ui.render') await $.ui.open({ id: PANE, title: 'ui.render', rows: 12 })
    if (name === 'ui.copy') after(1500, async () => {
      const text = 'copied-by-ui.copy-7421'
      const r = await $.ui.copy({ text })
      $.ui.log('ui.copy: text "' + text + '" handed to the clipboard, result ' + JSON.stringify(r) + ' ◀')
    })
    if (name === 'ui.cancelNotify') after(1500, async () => {
      const a = await $.ui.notify('ui.cancelNotify: build finished', { title: 'gallery', key: 'gal' })
      $.ui.log('ui.notify raised key "gal": ' + JSON.stringify(a))
      const b = await $.ui.cancelNotify('gal')
      $.ui.log('ui.cancelNotify took back key "gal": ' + JSON.stringify(b) + ' ◀ (isSent false = no host here to take it back; a terminal has none)')
    })
    if (name === 'prompt.fill') after(1500, async () => { const r = await $.prompt.fill({ text: 'prompt.fill: a mod wrote this draft into the box ◀' }); $.ui.log('prompt.fill: ' + JSON.stringify({ isFilled: r.isFilled })) })
    if (name === 'prompt.paint') after(1500, async () => {
      const text = 'paint the word bug and the word fix in colour'
      await $.prompt.fill({ text })
      await $.clock.sleep(600)
      const box = await $.prompt.read()
      const at = (w: string) => text.indexOf(w)
      const rp = await $.prompt.paint({ text: box.text, decorations: [{ start: at('bug'), end: at('bug') + 3, color: 'red', bold: true }, { start: at('fix'), end: at('fix') + 3, color: 'green', underline: true }, { start: text.length, end: text.length, virtualText: '  ◀ painted by $.prompt.paint', dimColor: true }] })
      $.ui.log('prompt.paint: ' + JSON.stringify({ isPainted: rp.isPainted }))
    })
    if (name === 'prompt.suggest') after(1500, async () => { await $.prompt.suggest({ text: 'run the tests you just wrote ◀ (a mod suggested this)' }) })
    if (name === 'session.append') after(1500, () => $.session.append({ message: { type: 'system', name: 'blocks.note', content: [{ type: 'text', text: 'session.append: a mod added this named row ◀' }], data: { n: 1 } } }))
    if (name === 'command.register') await $.command.register({ name: 'gallery-hello', description: 'command.register: a command a mod added just now ◀' })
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
    if (shown === 'ui.close') return <Text bold color={MAG}>ui.close: this pane is open; the mod closes it in a few seconds</Text>
    if (shown === 'ui.scroll') return (
      <Box flexDirection="column">
        {Array.from({ length: 30 }, (_, i) => <Text key={'l' + i} color={i === 29 ? MAG : undefined} bold={i === 29}>{i === 29 ? 'line 30 ◀ the end, brought into view by $.ui.scroll' : 'line ' + (i + 1)}</Text>)}
      </Box>)
    if (shown === 'ui.focus') return (
      <Box flexDirection="column">
        <Button key="first" label="first button" onPress={() => {}} />
        <Button key="second" label="second button" onPress={() => {}} />
        <Button key="third" label="third button ◀ focus moved here by $.ui.focus" onPress={() => {}} />
      </Box>)
    if (shown === 'ui.invalidate') return (
      <Box flexDirection="column">
        <Text bold color={MAG}>redrawn by $.ui.invalidate ◀ count: {counter}</Text>
        <Text dimColor>the hook's text changes each time the engine is asked to redraw</Text>
      </Box>)
    if (shown === 'ui.panes') return (
      <Box flexDirection="column">
        <Text bold color={MAG}>EFFECT: $.ui.panes() returned this list ◀</Text>
        {extra.split('\n').map((l, i) => <Text key={'p' + i}>{l}</Text>)}
      </Box>)
    if (shown === 'ui.resolve') return (
      <Box flexDirection="column">
        <Text bold color={MAG}>EFFECT: $.ui.resolve(e) returned these building blocks ◀</Text>
        <Text>{Object.keys($.ui.resolve(e) as any).join(' ')}</Text>
      </Box>)
    if (shown === 'ui.render') {
      let tree = ''
      try {
        const t: any = await ($.ui as any).render({ plugin: 'blocks', component: 'card', props: { text: 'hello' } })
        const walk = (n: any, d: number): string => n && typeof n === 'object' ? '  '.repeat(d) + (n.type ?? '?') + (n.props && typeof n.props.children === 'string' ? ' "' + n.props.children + '"' : '') + '\n' + (Array.isArray(n.children) ? n.children.map((c: any) => walk(c, d + 1)).join('') : '') : '  '.repeat(d) + JSON.stringify(n) + '\n'
        tree = walk(t, 0)
      } catch (err: any) { tree = 'error: ' + String(err?.message ?? err) }
      return (
        <Box flexDirection="column">
          <Text bold color={MAG}>EFFECT: $.ui.render(card) returned this tree ◀</Text>
          {tree.split('\n').slice(0, 9).map((l, i) => <Text key={'t' + i}>{l}</Text>)}
        </Box>)
    }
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

  on('ui.render', { plugin: 'blocks', component: 'card' }, async ($, e) => {
    const { Box, Text } = $.ui.resolve(e)
    return <Box borderStyle="round"><Text bold>card: {String((e.props as any).text)}</Text></Box>
  })

  on('ui.render', { plugin: 'blocks', component: 'note' }, async ($, e) => {
    const { Box, Text } = $.ui.resolve(e)
    return <Box borderStyle="round" borderColor={MAG} paddingX={1}><Text bold color={MAG}>{String((e.props as any).text)}</Text></Box>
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
