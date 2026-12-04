export type GateCounts = { passed: number; held: number; last: string }

declare module 'claude-code' {
  interface PluginState {
    'second-opinion-gate': { counts: GateCounts }
  }
}
