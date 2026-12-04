export type Lit = string

declare module 'claude-code' {
  interface PluginState {
    'spots-b': { lit: Lit }
  }
}
