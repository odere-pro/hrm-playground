import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'

const SOURCE = readFileSync(new URL('./cleanroom.js', import.meta.url), 'utf8').replace(/^export const meta/m, 'const meta')
const AsyncFunction = Object.getPrototypeOf(async function () {}).constructor

export const STUB_STAGES = [
  { n: 1, spec: 'stages/stub-1.md' },
  { n: 2, spec: 'stages/stub-2.md' },
  { n: 5, spec: 'stages/stub-5.md', clockStart: true, stopPoint: { minute: 45, check: 'stub foundations merged' } },
  { n: 6, spec: 'stages/stub-6.md' },
]
export const ARGS = { stages: STUB_STAGES, repo: '/stub/repo', pack: '/stub/pack', progress: '/stub/runs/PROGRESS.md' }

// failChecks maps a stage number to how many checks fail before one passes.
export function makeWorld({ failChecks = { 2: 1 }, clockMinutes = 50, signingFailStage = 0 } = {}) {
  const files = new Map()
  const calls = []
  const failed = {}
  const between = (text, a, b) => text.slice(text.indexOf(`\n${a}\n`) + a.length + 2, text.lastIndexOf(`\n${b}`))
  const pathOf = text => text.match(/PATH: (.*)/)[1].trim()

  function respond(prompt, label) {
    if (label === 'scribe:read') return files.has(pathOf(prompt)) ? { exists: true, text: files.get(pathOf(prompt)) } : { exists: false }
    if (label === 'scribe:write') { files.set(pathOf(prompt), between(prompt, 'TEXT-BEGIN', 'TEXT-END')); return 'written' }
    if (label === 'preflight') return { exits: [{ cmd: 'gh auth status', exit: 0 }] }
    if (label.startsWith('stamp:')) return { exit: 0, timestamp: 'T', clock_minutes: clockMinutes }
    if (label.startsWith('clock:')) return { exit: 0 }
    const n = Number(label.split(':s')[1].split(':')[0])
    if (label.startsWith('stage:')) return { summary: `stage ${n} work`, signing_failed: n === signingFailStage }
    failed[n] = failed[n] || 0
    if (failed[n] < (failChecks[n] || 0)) { failed[n] += 1; return { exits: [{ cmd: 'make check', exit: 1, tail: 'FAILED 1 test' }] } }
    return { exits: [{ cmd: 'make check', exit: 0, tail: 'ok' }] }
  }

  async function agent(prompt, opts) {
    calls.push({ label: opts.label, prompt })
    return respond(prompt, opts.label)
  }

  return { files, calls, agent }
}

export async function runScript(world, args) {
  const logs = []
  const budget = { total: null, spent: () => 0, remaining: () => Infinity }
  const fn = new AsyncFunction('agent', 'parallel', 'pipeline', 'phase', 'log', 'args', 'budget', SOURCE)
  const result = await fn(world.agent, null, null, () => {}, m => logs.push(m), args, budget)
  return { result, logs }
}

export const stageCalls = calls => calls.filter(c => c.label.startsWith('stage:')).map(c => c.label)

async function main() {
  const out = line => process.stdout.write(`${line}\n`)
  const world = makeWorld()
  out('== Run 1: stop after 2 stages (simulates a crash or a usage stop) ==')
  const r1 = await runScript(world, { ...ARGS, stopAfterStages: 2 })
  r1.logs.forEach(l => out(`log: ${l}`))
  out(`result: ${JSON.stringify(r1.result)}`)
  out('== Run 2: a new run reads PROGRESS.md and goes on ==')
  const r2 = await runScript(world, ARGS)
  r2.logs.forEach(l => out(`log: ${l}`))
  out(`result: ${JSON.stringify(r2.result)}`)
  out(`prompts sent, in order: ${stageCalls(world.calls).join(', ')}`)
  out(`PROGRESS.md is outside the repo: ${world.files.has(ARGS.progress) && !ARGS.progress.startsWith(ARGS.repo)}`)
}

if (process.argv[1] === fileURLToPath(import.meta.url)) await main()
