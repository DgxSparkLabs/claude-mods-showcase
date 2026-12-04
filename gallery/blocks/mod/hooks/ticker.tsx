import type { ClientModule } from 'claude-code'

// A surface module: it runs on the drawing thread, gets props from the hook and draws a small tree. No `$` here.
const Ticker: ClientModule<{ n: number }> = (props, surface) => {
  const { Box, Text } = surface.elements
  const bar = '█'.repeat((props.n % 10) + 1).padEnd(10, '·')
  return (
    <Box borderStyle="round" borderColor="cyan" paddingX={1} width={34}>
      <Text color="cyan">module ran: tick {props.n} {bar}</Text>
    </Box>
  )
}
export default Ticker
