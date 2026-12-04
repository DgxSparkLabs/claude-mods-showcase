export type AsideItem = { q: string; a: string; cacheRead: number; fresh: number }
export type PromptKind = 'question' | 'change' | ''

declare module 'claude-code' {
  interface PluginState {
    aside: { items: AsideItem[]; kind: PromptKind; busy: boolean }
  }
}
