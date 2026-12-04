export type DropBoxNote = string

declare module 'claude-code' {
  interface PluginState {
    'drop-box': { seen: string[]; note: DropBoxNote }
  }
}
