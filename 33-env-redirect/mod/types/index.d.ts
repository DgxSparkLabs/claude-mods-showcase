declare module 'claude-code' {
  interface PluginState {
    envredirect: { seen: { before: string; after: string; deny: string } }
  }
}
