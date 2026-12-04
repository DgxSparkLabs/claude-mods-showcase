export type Change = { path: string; before: string | null; after: string; status: 'kept' | 'reverted' }

declare module 'claude-code' {
  interface PluginState {
    keepfiles: { changes: Change[]; picked: string }
  }
}
