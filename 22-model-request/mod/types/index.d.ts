export type Tool = { id: string; name: string; json: string }
export type Take = { text: string; tools: Tool[]; inTok: number; outTok: number }
export type Line = { n: number; mode: 'rec' | 'replay'; inTok: number; outTok: number; what: string }

declare module 'claude-code' {
  interface PluginState {
    tape: { takes: Record<string, Take>; replay: boolean; prompt: string; lines: Line[]; plays: number }
  }
}
