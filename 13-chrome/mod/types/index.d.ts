export type Doing = string

declare module 'claude-code' {
  interface PluginState {
    'honest-chrome': { doing: Doing; rate: string; asked: string; declined: number }
  }
}
