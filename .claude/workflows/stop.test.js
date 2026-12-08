import test from 'node:test'
import assert from 'node:assert/strict'
import { STOPS, stopDecision, passStop } from './stop.js'

const fakeWorklog = () => {
  const rows = []
  return { rows, add: async approval => { rows.push(approval) } }
}

test('has 2 stops: after the plan and before the close', () => {
  assert.deepEqual([...STOPS], ['after the plan', 'before the close'])
})

for (const stop of STOPS) {
  test(`no answer ends the run with waiting status (${stop})`, () => {
    const decision = stopDecision(stop, undefined)
    assert.equal(decision.proceed, false)
    assert.equal(decision.status, `waiting for owner: ${stop}`)
  })

  test(`approval with stop and person continues (${stop})`, async () => {
    const log = fakeWorklog()
    const decision = await passStop(stop, [{ stop, person: 'owner' }], log.add)
    assert.equal(decision.proceed, true)
    assert.equal(log.rows.length, 1)
  })

  test(`approval with stop but no person does not continue (${stop})`, async () => {
    const log = fakeWorklog()
    for (const approvals of [[{ stop }], [{ stop, person: '  ' }]]) {
      const decision = await passStop(stop, approvals, log.add)
      assert.equal(decision.proceed, false)
      assert.equal(decision.status, `waiting for owner: ${stop}`)
    }
    assert.equal(log.rows.length, 0)
  })
}

test('approval for another stop does not continue', () => {
  const decision = stopDecision('before the close', [{ stop: 'after the plan', person: 'owner' }])
  assert.equal(decision.proceed, false)
})

test('one work-log row for each accepted approval', async () => {
  const log = fakeWorklog()
  const approvals = STOPS.map(stop => ({ stop, person: 'owner' }))
  for (const stop of STOPS) await passStop(stop, approvals, log.add)
  assert.equal(log.rows.length, 2)
})

test('team-build.js holds the same stop code as stop.js, with no import', async () => {
  const { readFile } = await import('node:fs/promises')
  const here = new URL('.', import.meta.url)
  const stop = (await readFile(new URL('stop.js', here), 'utf8')).replaceAll('export ', '').trim()
  const team = await readFile(new URL('team-build.js', here), 'utf8')
  assert.ok(team.includes(stop))
  assert.ok(!/^import /m.test(team))
})
