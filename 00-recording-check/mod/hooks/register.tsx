import type { Register } from 'claude-code'

const PANE = 'rc-pane'

// Packs a small gradient of block cells into the base64 a Raster wants.
function gradient(columns: number, rows: number): string {
  const words = new Uint32Array(columns * rows * 3)
  for (let i = 0; i < columns * rows; i++) {
    const x = i % columns
    const level = Math.round((x / (columns - 1)) * 255)
    words[i * 3] = 0x2588
    words[i * 3 + 1] = (level << 16) | (128 << 8) | (255 - level)
    words[i * 3 + 2] = 0x01000000
  }
  return btoa(String.fromCharCode(...new Uint8Array(words.buffer)))
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'rc-pane', description: 'Open the recording-check pane' })
    void $.ui.open({ id: PANE, title: 'RC-PANE-TITLE' })
    $.ui.status('RC-STATUS-LINE ready')
    return next(e)
  })

  on('command.run', { command: 'rc-pane' }, async $ => {
    await $.ui.open({ id: PANE, title: 'RC-PANE-TITLE' })
    return { text: 'RC-PANE opened.' }
  })

  on('prompt.submit', async ($, e, next) => {
    $.ui.status('RC-STATUS-LINE busy')
    return next(e)
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const ui = $.ui.resolve(e)
    const { Box, Text } = ui
    return (
      <Box flexDirection="column">
        <Text bold>RC-PANE-BODY hello from the pane</Text>
        {e.surface === 'terminal' && 'Raster' in ui && (
          <ui.Raster key="rc-raster" columns={24} rows={1} cells={gradient(24, 1)} />
        )}
      </Box>
    )
  })

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const { Box, Text } = $.ui.resolve(e)
    return (
      <Box>
        <Text color="cyan">RC-BAND above the prompt</Text>
      </Box>
    )
  })

  // Underlay: shows only in the fullscreen layout, in cells the interface left blank.
  on('ui.render', { component: 'Underlay' }, async ($, e, next) => {
    const { Box, Text } = $.ui.resolve(e)
    return (
      <Box>
        <Text dimColor>RC-UNDERLAY faint text behind the chat</Text>
      </Box>
    )
  })
}
