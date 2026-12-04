declare module 'claude-code' {
  interface PluginState {
    puppet: { prompt: string; puppeted: number }
  }
}
