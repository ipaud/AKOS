export type PackIds = string[]

declare module 'claude-code' {
  interface PluginState {
    'akos-board': { lit: PackIds; isHidden: boolean }
  }
}
