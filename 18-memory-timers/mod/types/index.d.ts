declare module 'claude-code' {
  interface PluginState {
    tally: { calls: number; secs: number }
  }
}
