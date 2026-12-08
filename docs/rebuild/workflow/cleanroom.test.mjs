import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { makeWorld, runScript, stageCalls, ARGS } from './dryrun.mjs'

test('the runner sends one prompt per stage, in order, and ends done', async () => {
  const world = makeWorld({ failChecks: {} })
  const { result } = await runScript(world, ARGS)
  assert.equal(result.status, 'done')
  assert.deepEqual(stageCalls(world.calls), ['stage:s1:prompt', 'stage:s2:prompt', 'stage:s5:prompt', 'stage:s6:prompt'])
  assert.match(world.calls.find(c => c.label === 'stage:s2:prompt').prompt, /section "Stage 2"/)
})

test('a new run resumes from PROGRESS.md and sends no stage prompt twice', async () => {
  const world = makeWorld({ failChecks: {} })
  const first = await runScript(world, { ...ARGS, stopAfterStages: 2 })
  assert.equal(first.result.status, 'paused')
  const second = await runScript(world, ARGS)
  assert.equal(second.result.status, 'done')
  const sent = stageCalls(world.calls)
  assert.equal(new Set(sent).size, sent.length)
  assert.deepEqual(sent, ['stage:s1:prompt', 'stage:s2:prompt', 'stage:s5:prompt', 'stage:s6:prompt'])
})

test('a failed acceptance command gets a fix prompt, and the stage passes after the fix', async () => {
  const world = makeWorld({ failChecks: { 2: 1 } })
  const { result } = await runScript(world, ARGS)
  assert.equal(result.status, 'done')
  assert.deepEqual(result.rounds, { 1: 0, 2: 1, 5: 0, 6: 0 })
  assert.match(world.calls.find(c => c.label === 'stage:s2:fix1').prompt, /make check: exit 1: FAILED 1 test/)
})

test('a stage that still fails after 2 fix rounds stops the run before the next stage', async () => {
  const world = makeWorld({ failChecks: { 2: 3 } })
  const { result } = await runScript(world, ARGS)
  assert.equal(result.status, 'stopped')
  assert.match(result.next, /stage 2 failed after 2 fix rounds/)
  assert.ok(!stageCalls(world.calls).includes('stage:s5:prompt'))
  const again = await runScript(world, ARGS)
  assert.equal(stageCalls(world.calls).filter(l => l === 'stage:s1:prompt').length, 1)
  assert.equal(again.result.status, 'done')
})

test('a missed stop point puts the cut into the next stage prompt', async () => {
  const world = makeWorld({ failChecks: {}, clockMinutes: 50 })
  const { result, logs } = await runScript(world, ARGS)
  assert.deepEqual(result.cut, ['page'])
  assert.ok(logs.some(l => /stop point missed/.test(l)))
  assert.match(world.calls.find(c => c.label === 'stage:s6:prompt').prompt, /Cut these extras by the cut order.*page/)
  assert.doesNotMatch(world.calls.find(c => c.label === 'stage:s5:prompt').prompt, /Cut these extras/)
})

test('a failed signature stops the run', async () => {
  const world = makeWorld({ failChecks: {}, signingFailStage: 2 })
  const { result } = await runScript(world, ARGS)
  assert.equal(result.status, 'stopped')
  assert.match(result.next, /signing failed in stage 2/)
})

test('a PROGRESS.md without a valid state block stops the run', async () => {
  const world = makeWorld()
  world.files.set(ARGS.progress, '# PROGRESS\n\nno state here\n')
  const { result } = await runScript(world, ARGS)
  assert.equal(result.status, 'stopped')
  assert.equal(world.calls.filter(c => c.label !== 'scribe:read').length, 0)
})

test('the PROGRESS template is a valid state that starts at stage 1', async () => {
  const world = makeWorld({ failChecks: {} })
  world.files.set(ARGS.progress, readFileSync(new URL('./PROGRESS.template.md', import.meta.url), 'utf8'))
  const { result } = await runScript(world, ARGS)
  assert.equal(result.status, 'done')
  assert.equal(stageCalls(world.calls)[0], 'stage:s1:prompt')
})
