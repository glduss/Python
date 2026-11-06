export type Usage = {
  at: number
  today: number
  last5h: number
  week: number
  days: { d: string; t: number }[]
  hours: number[]
  models: { m: string; t: number }[]
  cacheToday: number
  limits: { kind: string; p: number; reset?: string }[]
}
declare module 'claude-code' {
  interface PluginState {
    'usage-meter': { usage: Shaped<Usage | null>; codex: Shaped<Codex | null> }
  }
}
export type Codex = {
  today: number
  last5h: number
  week: number
  plan?: string
  days: { d: string; t: number }[]
  limits: { kind: string; p: number; min: number; reset: number }[]
}
