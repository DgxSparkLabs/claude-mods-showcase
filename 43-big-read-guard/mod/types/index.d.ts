export type Saved = number

declare module 'claude-code' {
  interface PluginState {
    'read-guard': { saved: Saved; fill: string }
  }
}
