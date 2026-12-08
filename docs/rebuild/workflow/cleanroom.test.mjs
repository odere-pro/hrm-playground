import { test } from 'node:test'
import assert from 'node:assert/strict'
import { makeWorld, runScript, STUB_STAGES, STUB_CARDS } from './dryrun.mjs'

const ARGS = { stages: STUB_STAGES, windowTokens: 6000, repo: '/stub/repo', pack: '/stub/pack' }
const THRESHOLD = 6000 * 4 * 0.4
const CARD = Object.fromEntries(Object.values(STUB_CARDS).flat().map(c => [c.id, c]))

async function twoRuns() {
  const world = makeWorld()
  const first = await runScript(world, { ...ARGS, stopAfterWaves: 2 })
  const second = await runScript(world, ARGS)
  return { world, first: first.result, second: second.result }
}

test('handover fires at the first call that brings the count to 40 % of the window', async () => {
  const { world, second } = await twoRuns()
  const orch = world.calls.filter(c => c.label.startsWith('orchestrator:'))
  assert.ok(second.handovers.length >= 2)
  let sum = 0
  let generation = 1
  for (const [i, c] of orch.entries()) {
    assert.ok(c.label.startsWith(`orchestrator:g${generation}:`), c.label)
    if (c.label.includes(':handover:')) {
      assert.ok(sum >= THRESHOLD)
      const h = second.handovers[generation - 1]
      assert.equal(h.at_chars, sum)
      assert.ok(orch[i + 1] === undefined || orch[i + 1].prompt.includes('You have no notes'))
      generation += 1
      sum = 0
      continue
    }
    assert.ok(sum < THRESHOLD, `${c.label} ran after the count passed 40 %`)
    sum += c.chars + c.answer
  }
})

test('a new run resumes from PROGRESS.md and builds no card twice', async () => {
  const { world, first, second } = await twoRuns()
  assert.equal(first.status, 'paused')
  assert.equal(second.status, 'done')
  const count = label => world.calls.filter(c => c.label.endsWith(label)).length
  const built = Object.values(CARD).filter(c => !['S3-J', 'S2-L'].includes(c.id))
  for (const c of built) {
    assert.equal(count(`:${c.id}:build0`), 1, c.id)
    if (c.kind === 'code') assert.equal(count(`:${c.id}:test`), 1, c.id)
  }
  for (const n of [1, 2]) assert.equal(world.calls.filter(c => c.label.includes(':plan:s' + n)).length, 1)
  assert.deepEqual(new Set(second.wave_log.flatMap(w => w.cards)).size, second.wave_log.flatMap(w => w.cards).length)
})

test('two cards with a common file never share a wave', async () => {
  const { world, second } = await twoRuns()
  for (const w of second.wave_log) {
    const files = w.cards.flatMap(id => CARD[id].files)
    assert.equal(new Set(files).size, files.length, `wave ${w.cards.join(',')}`)
  }
  assert.equal(world.violations.length, 0)
  const waveOf = id => second.wave_log.findIndex(w => w.cards.includes(id))
  assert.notEqual(waveOf('S2-C'), waveOf('S2-D'))
  assert.notEqual(waveOf('S2-F'), waveOf('S2-G'))
  assert.ok(waveOf('S2-H') > waveOf('S2-C'))
})

test('a third failure blocks the card and its dependants; a missed stop point cuts by the cut order', async () => {
  const { world, second } = await twoRuns()
  assert.equal(world.calls.filter(c => /qa:S2-K:gate\d$/.test(c.label)).length, 3)
  assert.ok(second.blocked['S2-K'])
  assert.match(second.blocked['S2-L'], /dependency/)
  assert.deepEqual(second.cut, ['S3-J'])
  assert.ok(!world.calls.some(c => c.label.startsWith('developer:S3-J')))
})

test('a PROGRESS.md without a valid state block stops the run', async () => {
  const world = makeWorld()
  world.files.set('/stub/repo/PROGRESS.md', '# PROGRESS\n\nno state here\n')
  const { result } = await runScript(world, ARGS)
  assert.equal(result.status, 'stopped')
  assert.equal(world.calls.filter(c => !c.label.startsWith('scribe:')).length, 0)
})

test('the PROGRESS template is a valid state that starts at stage 1', async () => {
  const { readFileSync } = await import('node:fs')
  const world = makeWorld()
  world.files.set('/stub/repo/PROGRESS.md', readFileSync(new URL('./PROGRESS.template.md', import.meta.url), 'utf8'))
  const { result } = await runScript(world, ARGS)
  assert.equal(result.status, 'done')
  assert.equal(world.calls.filter(c => c.label.includes(':plan:s1')).length, 1)
})
