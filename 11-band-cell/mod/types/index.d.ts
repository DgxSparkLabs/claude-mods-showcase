export type Chip = { kind: 'read' | 'write' | 'fail'; label: string }

declare module 'claude-code' {
  interface PluginState {
    footprints: { chips: Chip[]; usd: number }
  }
}
