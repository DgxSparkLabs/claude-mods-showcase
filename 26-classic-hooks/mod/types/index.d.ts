export type Row = { t: number; name: string; note: string }

declare module 'claude-code' {
  interface PluginState {
    hooktimeline: { tl: { rows: Row[]; kinds: string[] } }
  }
}
