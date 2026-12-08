import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'

const SOURCE = readFileSync(new URL('./cleanroom.js', import.meta.url), 'utf8').replace(/^export const meta/m, 'const meta')
const AsyncFunction = Object.getPrototypeOf(async function () {}).constructor
const PAD = 'x'.repeat(900)

export const STUB_STAGES = [
  { n: 1, title: 'Stub docs', spec: 'stages/stub-1.md', prs: false, pods: 2 },
  { n: 2, title: 'Stub code', spec: 'stages/stub-2.md', prs: true, pods: 4, clockStart: true, stopPoint: { minute: 45, check: 'stub foundations merged' } },
  { n: 3, title: 'Stub polish', spec: 'stages/stub-3.md', prs: true, pods: 3 },
]

export const STUB_CARDS = {
  1: [
    { id: 'S1-A', kind: 'doc', title: 'requirements', req: 'B-M1', files: ['spec/01-requirements.md'], deps: [], ac: ['make docs'] },
    { id: 'S1-B', kind: 'doc', title: 'compiled spec', req: 'B-M2', files: ['spec/02-compiled-spec.md'], deps: [], ac: ['make docs'] },
  ],
  2: [
    { id: 'S2-C', kind: 'code', title: 'gateway', req: 'R-M4', files: ['src/gateway.py', 'tests/test_gateway.py'], deps: [], ac: ['make test'] },
    { id: 'S2-D', kind: 'code', title: 'gateway allowlist', req: 'R-M4', files: ['src/gateway.py', 'tests/test_allow.py'], deps: [], ac: ['make test'] },
    { id: 'S2-E', kind: 'code', title: 'audit', req: 'R-M10', files: ['src/audit.py', 'tests/test_audit.py'], deps: [], ac: ['make test'] },
    { id: 'S2-F', kind: 'code', title: 'config', req: 'R-M2', files: ['src/config.py', 'Makefile'], deps: [], ac: ['make test'] },
    { id: 'S2-G', kind: 'code', title: 'mask', req: 'R-M4', files: ['src/mask.py', 'Makefile'], deps: [], ac: ['make test'] },
    { id: 'S2-H', kind: 'code', title: 'cli', req: 'R-M8', files: ['src/cli.py'], deps: ['S2-C'], ac: ['make test'] },
    { id: 'S2-K', kind: 'code', title: 'flaky part', req: 'R-M9', files: ['src/fallback.py'], deps: [], ac: ['make test'] },
    { id: 'S2-L', kind: 'code', title: 'needs K', req: 'R-M9', files: ['src/fallback_cli.py'], deps: ['S2-K'], ac: ['make test'] },
  ],
  3: [
    { id: 'S3-I', kind: 'doc', title: 'slides', req: 'B-M5', files: ['docs/slides.md'], deps: [], ac: ['make docs'] },
    { id: 'S3-J', kind: 'code', title: 'web page', req: 'R-S1', files: ['src/page.py'], deps: [], ac: ['make test'], cut: 'page' },
  ],
}

export function makeWorld({ failOnce = ['S2-E'], failAlways = ['S2-K'], clockMinutes = 50 } = {}) {
  const files = new Map()
  const calls = []
  const active = new Map()
  const violations = []
  const between = (text, a, b) => text.slice(text.indexOf(`\n${a}\n`) + a.length + 2, text.lastIndexOf(`\n${b}`))
  const pathOf = text => text.match(/PATH: (.*)/)[1].trim()
  const cardOf = label => STUB_CARDS[label.match(/S(\d+)-/)[1]].find(c => label.includes(`:${c.id}:`))
  const gate = (exit, card) => ({ exits: [{ cmd: 'make check', exit, tail: exit ? 'FAILED 1 test' : 'ok' }], changed_files: card.files })

  async function enter(card) {
    for (const [id, other] of active) if (other.files.some(f => card.files.includes(f))) violations.push(`${card.id} ran with ${id}`)
    active.set(card.id, card)
    await new Promise(r => setImmediate(r))
    active.delete(card.id)
  }

  async function agent(prompt, opts) {
    const out = await respond(prompt, opts)
    const keep = opts.label.startsWith('orchestrator:') ? prompt : ''
    calls.push({ label: opts.label, chars: prompt.length, answer: JSON.stringify(out ?? {}).length, prompt: keep })
    return out
  }

  async function respond(prompt, opts) {
    const label = opts.label
    const role = label.split(':')[0]
    if (role === 'scribe') {
      if (label === 'scribe:read') return files.has(pathOf(prompt)) ? { exists: true, text: files.get(pathOf(prompt)) } : { exists: false }
      files.set(pathOf(prompt), between(prompt, 'TEXT-BEGIN', 'TEXT-END'))
      return 'written'
    }
    if (role === 'orchestrator') {
      const kind = label.split(':')[2]
      const stage = Number(label.split(':s').pop())
      if (kind === 'plan') return { cards: STUB_CARDS[stage], reasoning: PAD }
      if (kind === 'handover') return { note: `generation ${label.split(':')[1]} hands over at stage ${stage}` }
      return { next: `go on with stage ${stage}`, reasoning: PAD }
    }
    if (role === 'pm' || role === 'em') return { accept: true, issues: [] }
    if (role === 'reviewer' || role === 'compliance') return { verdict: 'approve', findings: [], fail: 0 }
    if (label === 'qa:preflight') return { exits: [{ cmd: 'gh auth status', exit: 0 }] }
    if (label.startsWith('qa:stamp')) return { exit: 0, timestamp: 'T', clock_minutes: clockMinutes }
    if (label.startsWith('qa:clock') || label.endsWith(':ci') || label.endsWith(':merge')) return { exit: 0 }
    const card = cardOf(label)
    const step = label.split(':').pop()
    if (role === 'developer' || role === 'author') {
      if (step === 'test' || step === 'build0') await enter(card)
      return { done: true, signing_failed: false, pr: 100 + Number(card.id.charCodeAt(3)) }
    }
    if (step === 'red') return { exit: 1, tail: '1 failed' }
    const round = Number(step.replace('gate', ''))
    if (failAlways.includes(card.id)) return gate(1, card)
    if (failOnce.includes(card.id) && round === 0) return gate(1, card)
    return gate(0, card)
  }

  return { files, calls, violations, agent }
}

export async function runScript(world, args) {
  const logs = []
  const parallel = thunks => Promise.all(thunks.map(t => t().catch(() => null)))
  const budget = { total: null, spent: () => 0, remaining: () => Infinity }
  const fn = new AsyncFunction('agent', 'parallel', 'pipeline', 'phase', 'log', 'args', 'budget', SOURCE)
  const result = await fn(world.agent, parallel, null, () => {}, m => logs.push(m), args, budget)
  return { result, logs }
}

export function orchestratorTrace(calls) {
  return calls.filter(c => c.label.startsWith('orchestrator:')).map(c => ({ label: c.label, chars: c.chars }))
}

async function main() {
  const out = line => process.stdout.write(`${line}\n`)
  const world = makeWorld()
  const args = { stages: STUB_STAGES, windowTokens: 6000, repo: '/stub/repo', pack: '/stub/pack' }
  out('== Run 1: stop after 2 waves (simulates a crash or a usage stop) ==')
  const r1 = await runScript(world, { ...args, stopAfterWaves: 2 })
  r1.logs.forEach(l => out(`log: ${l}`))
  out(`result: ${JSON.stringify(r1.result)}`)
  out(`PROGRESS.md saved: ${world.files.has('/stub/repo/PROGRESS.md')}`)
  out('== Run 2: a new run reads PROGRESS.md and goes on ==')
  const r2 = await runScript(world, args)
  r2.logs.forEach(l => out(`log: ${l}`))
  out(`result: ${JSON.stringify(r2.result)}`)
  const builds = world.calls.filter(c => /:(test|build0)$/.test(c.label) && !(c.label.includes(':build0') && world.calls.some(d => d.label === c.label.replace('build0', 'test'))))
  out(`first build step per card: ${builds.map(c => c.label.split(':')[1]).join(', ')}`)
  out('waves (stage: cards | files):')
  const byId = Object.fromEntries(Object.values(STUB_CARDS).flat().map(c => [c.id, c]))
  r2.result.wave_log.forEach(w => out(`  ${w.stage}: ${w.cards.join(' ')} | ${w.cards.map(id => byId[id].files.join('+')).join(' ; ')}`))
  out(`file-sharing violations seen while pods ran: ${world.violations.length}`)
  out('== Default window ==')
  out(`handover threshold: ${200000 * 4 * 0.4} chars = ${200000 * 0.4} tokens (40 % of 200000)`)
}

if (process.argv[1] === fileURLToPath(import.meta.url)) await main()
