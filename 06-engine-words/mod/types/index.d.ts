export type SectionId = string

declare module 'claude-code' {
  interface PluginState {
    xray: { picked: SectionId; rewrite: boolean }
  }
}
