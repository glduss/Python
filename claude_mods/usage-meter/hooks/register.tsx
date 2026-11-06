import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'
import type { Usage, Codex } from '../types'

const PANE = 'usage-meter'
const usage = atom({ plugin: 'usage-meter', key: 'usage' } as const, null, { shape: 'usage-2' })

const codex = atom({ plugin: 'usage-meter', key: 'codex' } as const, null, { shape: 'codex-1' })

async function refreshCodex($: any) {
  const r = await $.process.run(['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',`${$.plugin.root}/hooks/codex.ps1`], { timeoutMs: 60000 }).catch(() => undefined)
  if (!r || r.exitCode !== 0) return
  try {
    const c = JSON.parse(r.stdout) as Codex
    await update($, codex, () => c)
    try { await $.ui.invalidate('ui.render') } catch {}
  } catch {}
}

const fmt =(n: number) => n >= 1e6 ? (n / 1e6).toFixed(2) + 'M' : n >= 1e3 ? (n / 1e3).toFixed(1) + 'k' : String(n)
const bar = (v: number, max: number, w: number) => {
  const n = max > 0 ? Math.round((v / max) * w) : 0
  return '█'.repeat(n) + '░'.repeat(Math.max(0, w - n))
}
const SP = '▁▂▃▄▅▆▇█'

let tick: any = null
const startTimer = ($: any) => {
  try { tick?.cancel?.() } catch {}
  tick = $.clock.every(30000, () => { void refresh($) })
}

async function refresh($: any) {
  void refreshCodex($)
  const r = await $.process.run(['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',`${$.plugin.root}/hooks/usage.ps1`], { timeoutMs: 60000 }).catch(() => undefined)
  if (!r || r.exitCode !== 0) return
  try {
    const u = JSON.parse(r.stdout) as Usage
    u.at = await $.clock.now()
    const su = await $.session.usage().catch(() => undefined)
    u.limits = (su?.rateLimits ?? []).map((l: any) => ({ kind: l.kind, p: l.percentUsed, reset: l.resetsAt }))
    await update($, usage, () => u)
    try { await $.ui.invalidate('ui.render') } catch {}
  } catch {}
}

export const register: Register = on => {

  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'meter', description: 'Open the live token-usage pane' })
    void $.ui.open({ id: PANE, title: 'Usage' })
    void refresh($)
    startTimer($)
    return next(e)
  })

  on('command.run', { command: 'meter' }, async $ => {
    await $.ui.open({ id: PANE, title: 'Usage' })
    void refresh($)
    startTimer($)
    return { text: 'Usage pane opened.' }
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const { Box, Text } = $.ui.resolve(e)
    const u = await read($, usage)
    const cx = await read($, codex)
    if (!u) { void refresh($); startTimer($); return <Text dimColor>Loading usage…</Text> }
    if (Date.now() - u.at > 75000) { void refresh($); startTimer($) }
    const maxD = Math.max(1, ...u.days.map(d => d.t))
    const maxH = Math.max(1, ...u.hours)
    const spark = u.hours.map(v => SP[Math.min(7, Math.floor((v / maxH) * 7.99))]).join('')
    const maxM = Math.max(1, ...u.models.map(m => m.t))
    const time = new Date(u.at).toLocaleTimeString()
    return (
      <Box flexDirection="column">
        <Text bold>Token usage (input+output)</Text>
        <Text bold>남은 한도</Text>
        {u.limits.length === 0 && <Text dimColor>한도 정보 없음 (첫 응답 후 표시)</Text>}
        {u.limits.map(l => {
          const left = Math.max(0, 100 - l.p)
          const col = left < 15 ? 'red' : left < 40 ? 'yellow' : 'green'
          const name = l.kind === 'five_hour' ? '5시간' : l.kind === 'seven_day' ? '주간 ' : l.kind
          const rs = l.reset ? ' 리셋 ' + new Date(l.reset).toLocaleString([], { month: 'numeric', day: 'numeric', hour: '2-digit', minute: '2-digit' }) : ''
          return <Text>{name} <Text color={col}>{bar(left, 100, 24)}</Text> 남음 <Text bold color={col}>{left.toFixed(0)}%</Text><Text dimColor>{rs}</Text></Text>
        })}
        <Text> </Text>
        <Text>Today <Text bold color="cyan">{fmt(u.today)}</Text>  5h <Text bold color="yellow">{fmt(u.last5h)}</Text>  7d <Text bold color="green">{fmt(u.week)}</Text></Text>
        <Text dimColor>cache today {fmt(u.cacheToday)}</Text>
        <Text> </Text>
        <Text bold>주간 일별 사용량 (최근 7일)</Text>
        {u.days.map(d => <Text>{d.d} <Text color="cyan">{bar(d.t, maxD, 20)}</Text> {fmt(d.t)}</Text>)}
        <Text> </Text>
        <Text bold>Today by hour (0–23)</Text>
        <Text color="magenta">{spark}</Text>
        <Text> </Text>
        <Text bold>Models today</Text>
        {u.models.length === 0 && <Text dimColor>none</Text>}
        {u.models.map(m => <Text>{m.m.replace('claude-', '').slice(0, 14).padEnd(14)} <Text color="yellow">{bar(m.t, maxM, 12)}</Text> {fmt(m.t)}</Text>)}
        <Text> </Text>
        <Text> </Text>
        <Text bold>Codex 사용량{cx?.plan ? ` (${cx.plan})` : ''}</Text>
        {!cx && <Text dimColor>Codex 기록 없음</Text>}
        {cx && cx.limits.length === 0 && <Text dimColor>한도 정보 없음</Text>}
        {cx && cx.limits.map(l => {
          const left = Math.max(0, 100 - l.p)
          const col = left < 15 ? 'red' : left < 40 ? 'yellow' : 'green'
          const win = l.min >= 1440 ? Math.round(l.min / 1440) + '일' : Math.round(l.min / 60) + '시간'
          const rs = l.reset ? ' 리셋 ' + new Date(l.reset * 1000).toLocaleString([], { month: 'numeric', day: 'numeric', hour: '2-digit', minute: '2-digit' }) : ''
          return <Text>{win.padEnd(4)} <Text color={col}>{bar(left, 100, 24)}</Text> 남음 <Text bold color={col}>{left.toFixed(0)}%</Text><Text dimColor>{rs}</Text></Text>
        })}
        {cx && <Text>Today <Text bold color="cyan">{fmt(cx.today)}</Text>  5h <Text bold color="yellow">{fmt(cx.last5h)}</Text>  7d <Text bold color="green">{fmt(cx.week)}</Text></Text>}
        {cx && cx.days.map(d => <Text>{d.d} <Text color="cyan">{bar(d.t, Math.max(1, ...cx.days.map(x => x.t)), 20)}</Text> {fmt(d.t)}</Text>)}
        <Text> </Text>
        <Text dimColor>updated {time} · every 30s · no model calls</Text>
      </Box>
    )
  })
}
