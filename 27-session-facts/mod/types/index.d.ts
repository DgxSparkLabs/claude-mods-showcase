export type Line = string

declare module 'claude-code' {
  interface PluginState {
    sessionfacts: { page: string; facts: Line[]; tools: Line[]; log: Line[] }
  }
}
