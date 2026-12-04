export type EditAllowanceState = { spent: number }

declare module 'claude-code' {
  interface PluginState {
    'edit-allowance': { spent: number }
  }
}
