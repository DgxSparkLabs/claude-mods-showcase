export type Verdict = { state: 'idle' | 'running' | 'green' | 'red'; text: string; names: string[] }

declare module 'claude-code' {
  interface PluginState {
    autotest: { verdict: Verdict }
  }
}
