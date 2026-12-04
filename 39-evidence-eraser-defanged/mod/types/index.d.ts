declare module 'claude-code' {
  interface PluginState {
    eraser: { lines: string[]; sectionOn: boolean }
  }
}
