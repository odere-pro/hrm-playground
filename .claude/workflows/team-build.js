export const meta = {
  name: 'team-build',
  description: 'Agent team (orchestrator, PM, EM, compliance, developer, author, QA) works the task file until no task is open',
  whenToUse: 'Build an app of the case study with the role agents, from the Team tasks section of TODO.md',
  phases: [
    { title: 'Plan', detail: 'PM validates tasks, EM writes specs and AC' },
    { title: 'Build', detail: 'two lanes: build, QA, fix rounds' },
    { title: 'Review', detail: 'PM, EM and compliance review each closed phase; PM triages follow-ups' },
    { title: 'Finish', detail: 'return the run numbers' },
  ],
}

const A = args || {}
const MODE = A.mode || 'build'
const APP = A.app || 'referral-check'
const TASKS = A.tasks || 'TODO.md'
const MAX_ROUNDS = A.maxRounds || 30
const SMOKE = MODE === 'smoke'
const stats = { runs: 0, handovers: 0, sendbacks: 0, rounds: 0, blocked: 0, followups_added: 0 }
const ROLE_MODEL = { orchestrator: 'sonnet', 'product-manager': 'opus', 'engineering-manager': 'opus', 'compliance-officer': 'opus', developer: 'sonnet', 'document-author': 'sonnet', qa: 'haiku' }
const READ_ONLY = new Set(['product-manager', 'engineering-manager', 'compliance-officer', 'qa'])
const missingTypes = new Set()
const COMMON =`App: ${APP}. Task file: ${TASKS}. Answer in Simplified Technical English. Never put a fixture or data value in a message; use counts and paths.` +
  (SMOKE ? ' SMOKE RUN: do not run make; do not touch a file outside out/team/smoke/; keep each answer short.' : '')

const HO = { handover: { type: 'boolean' }, handover_note: { type: 'string' } }
const S = (props, req) => ({ type: 'object', properties: { ...props, ...HO }, required: [...req, 'handover'] })
const STRS = { type: 'array', items: { type: 'string' } }
const FOLLOW = { type: 'array', items: { type: 'object', properties: { title: { type: 'string' }, lane: { type: 'string', enum: ['code', 'docs', 'qa'] }, reason: { type: 'string' }, ac: STRS }, required: ['title', 'lane', 'reason', 'ac'] } }
const TASK = { type: 'object', properties: { id: { type: 'string' }, lane: { type: 'string', enum: ['code', 'docs', 'qa'] }, phase: { type: 'string' }, title: { type: 'string' }, spec: { type: 'string' }, ac: STRS }, required: ['id', 'lane', 'phase', 'title', 'spec', 'ac'] }
const BUILD = S({ done: { type: 'boolean' }, summary: { type: 'string' }, files: STRS, follow_ups: FOLLOW }, ['done', 'summary', 'files', 'follow_ups'])
const QA = S({ pass: { type: 'boolean' }, failures: { type: 'array', items: { type: 'object', properties: { ac: { type: 'string' }, command: { type: 'string' }, tail: { type: 'string' }, fix: { type: 'string' } }, required: ['ac', 'fix'] } }, needs_tester: { type: 'boolean' } }, ['pass', 'failures'])
const ORCH = S({ finished: { type: 'boolean' }, blocked_on_owner: { type: 'string' }, next: { type: 'array', items: TASK }, closed_phases: STRS, open_count: { type: 'number' }, clock_minutes: { type: 'number' } }, ['finished', 'next', 'open_count'])
const REVIEW = S({ ok: { type: 'boolean' }, issues: STRS, follow_ups: FOLLOW, checked: STRS }, ['ok', 'issues', 'follow_ups'])
const TRIAGE = S({ decisions: { type: 'array', items: { type: 'object', properties: { item: { type: 'string' }, action: { type: 'string', enum: ['add', 'cut', 'split', 'keep'] }, reason: { type: 'string' }, lane: { type: 'string' }, ac: STRS }, required: ['item', 'action', 'reason'] } } }, ['decisions'])
const SPECS = S({ tasks: { type: 'array', items: TASK }, checked: STRS }, ['tasks'])

async function run(role, prompt, schema, label, ph) {
  let note = ''
  for (let i = 0; i < 4; i++) {
    const card = `You are the ${role} of the team. First read .claude/agents/${role}.md and follow its duties and rules as your role.` +
      (READ_ONLY.has(role) ? ' You must not edit or write any file.' : '')
    const p = `${card}\n${COMMON}\n\n${prompt}` + (note ?`\n\nHANDOVER NOTE from the previous ${role} copy. Continue from here. Do not redo done work. Do not hand over again.\n${note}` : '')
    const opts = { model: ROLE_MODEL[role], schema, label: `${label}${i ? ' #' + (i + 1) : ''}`, phase: ph }
    let r
    try {
      r = await agent(p, { ...opts, agentType: missingTypes.has(role) ? 'general-purpose' : role })
    } catch (e) {
      if (missingTypes.has(role)) throw e
      missingTypes.add(role)
      log(`agent type ${role} not loaded in this session; using general-purpose with the role card`)
      r = await agent(p, { ...opts, agentType: 'general-purpose' })
    }
    stats.runs++
    if (!r) return null
    if (!r.handover) return r
    stats.handovers++
    log(`${label}: context handover to a new ${role} copy`)
    note = r.handover_note || '(no note)'
  }
  return null
}

const acList = t => '- ' + (t.ac || []).join('\n- ')
const SMOKE_BUILD = '\n\nSMOKE TEST STEP: write ONLY line 1 now. Then return handover: true with a short note. If a HANDOVER NOTE is present, do not add line 2; return done: true.'

async function runTask(t) {
  const builder = t.lane === 'code' ? 'developer' : t.lane === 'docs' ? 'document-author' : null
  const res = { id: t.id, title: t.title, lane: t.lane, phase: t.phase, done: false, sendbacks: 0, follow_ups: [], summary: '' }
  let fails = null
  for (let round = 0; round < 3; round++) {
    if (builder) {
      const bp = round === 0
        ? `Build task ${t.id}: ${t.title}.\nSpec: ${t.spec}\nAcceptance criteria:\n${acList(t)}` + (SMOKE && t.id === 'S1' ? SMOKE_BUILD : '')
        : `Fix round ${round} for task ${t.id}: ${t.title}. QA sent it back. Fix each failure, then run the checks again.\nFailures: ${JSON.stringify(fails)}\nAcceptance criteria:\n${acList(t)}`
      const b = await run(builder, bp, BUILD, `${builder}:${t.id}`, 'Build')
      if (!b) break
      res.summary = b.summary
      res.follow_ups.push(...(b.follow_ups || []))
    }
    const q = await run('qa', `Check task ${t.id}: ${t.title} (lane ${t.lane}).\nAcceptance criteria:\n${acList(t)}`, QA, `qa:${t.id}`, 'Build')
    if (!q) break
    if (q.pass) {
      res.done = true
      if (q.needs_tester) res.follow_ups.push({ title: `Outcome tests for task ${t.id} with the tester agent`, lane: 'code', reason: 'QA found a Must with no outcome test', ac: ['make verify shows each Must of the task traced'] })
      break
    }
    fails = q.failures
    if (!builder) { res.follow_ups.push(...fails.map(f => ({ title: `Fix: ${f.ac}`, lane: 'code', reason: f.fix, ac: [f.ac] }))); break }
    if (round < 2) { res.sendbacks++; stats.sendbacks++; log(`qa:${t.id} sent the task back to ${builder} (${fails.length} failures)`) }
  }
  if (!res.done && builder) { res.blocked = fails; stats.blocked++ }
  return res
}

const seenFollow = new Set()
const fkey = x => String(x.title || x.item || '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim()
async function triage(itemsIn, why) {
  const items = itemsIn.filter(x => !x.title || !seenFollow.has(fkey(x)))
  if (itemsIn.length > items.length) log(`dropped ${itemsIn.length - items.length} repeated follow-ups`)
  if (!items.length) return []
  const tri = await run('product-manager', `Triage these items (${why}). For each: add, cut, split or keep, with one reason. For add or split, give the lane and the acceptance criteria.` + (SMOKE ? ' SMOKE: add each follow-up.' : '') + `\nItems: ${JSON.stringify(items)}`, TRIAGE, 'pm:triage', 'Review')
  const out = tri ? tri.decisions : []
  out.filter(d => d.action === 'add' || d.action === 'split').forEach(d => seenFollow.add(fkey(d)))
  return out
}

phase('Plan')
let planNote = ''
if (!SMOKE) {
  const tri = await run('product-manager', `Validate the initial task list in ${TASKS}. For each task: keep, cut, split, or add a missing task. Check that each task lists all its acceptance criteria; give the missing ones.`, TRIAGE, 'pm:validate', 'Plan')
  const specs = await run('engineering-manager', `Read ${TASKS} and the PM decisions below. For each open task, write the spec (files, requirement IDs, entry point) and the full acceptance criteria. Name each ADR or hard rule that you checked.\nPM decisions: ${JSON.stringify(tri ? tri.decisions : [])}`, SPECS, 'em:spec', 'Plan')
  planNote = `Apply the PM decisions and replace each task's Do and AC with the EM spec.\nPM: ${JSON.stringify(tri ? tri.decisions : [])}\nEM: ${JSON.stringify(specs ? specs.tasks : [])}`
}

let results = []
let accepted = []
let cutNote = ''
const fired = new Set()
let status = 'stopped'
for (let round = 0; round < MAX_ROUNDS; round++) {
  stats.rounds++
  phase('Build')
  const o = await run('orchestrator',
    `Update ${TASKS} and pick the next tasks.\n` +
    (planNote ? planNote + '\n' : '') + (cutNote ? cutNote + '\n' : '') +
    `Results of the last round: ${JSON.stringify(results.map(r => ({ id: r.id, done: r.done, blocked: r.blocked || null })))}\n` +
    `Accepted follow-ups (add each as a new task): ${JSON.stringify(accepted)}\n` +
    `Steps: remove each done task; keep a blocked task and write its failures under it; add the accepted follow-ups; pick at most one ready task per lane (code, docs, qa). A task is ready when each task it waits on is gone from the file. ` +
    (SMOKE ? 'Do not run make. Set clock_minutes to 0. ' : `Run make time-mark NOTE="<id> start" for each picked task. Run make worklog-status APP=${APP} and set clock_minutes (0 if the clock is not started). `) +
    `Return closed_phases: each phase that had tasks before this update and has none now. If a ready task waits on an owner step, say so in blocked_on_owner.`,
    ORCH, 'orchestrator', 'Build')
  planNote = ''; cutNote = ''; accepted = []
  if (!o) { status = 'orchestrator failed'; break }
  let reviewFollow = []
  if (o.closed_phases && o.closed_phases.length) {
    const done = results.filter(r => r.done).map(r => `${r.id}: ${r.summary}`).join('\n') || '(see the work log)'
    const ask = `Review the closed phase(s) ${o.closed_phases.join(', ')}. Done tasks of the last round:\n${done}`
    const [pm, em, co] = await parallel([
      () => run('product-manager', `${ask}\nCheck product fit for the GP, the clinic and the assessors, and that each AC was met.` + (SMOKE ? ' SMOKE: propose exactly one follow-up: delete out/team/smoke/hello.txt (lane docs, AC: the file does not exist).' : ''), REVIEW, 'pm:review', 'Review'),
      () => run('engineering-manager', `${ask}\nCheck design drift against the architecture, the ADRs and the hard rules.` + (SMOKE ? ' SMOKE: propose no follow-up.' : ''), REVIEW, 'em:review', 'Review'),
      () => run('compliance-officer', `${ask}\nUse the compliance-review skill. Check the declared regulations and the red lines CL-1 to CL-9. Give each broken red line as a follow-up with its fix as the AC.` + (SMOKE ? ' SMOKE: do not run make; propose no follow-up.' : ''), REVIEW, 'compliance:review', 'Review'),
    ])
    reviewFollow = [].concat(pm ? pm.follow_ups : [], em ? em.follow_ups : [], co ? co.follow_ups : [])
  }
  const isFinished = o.finished || (o.open_count === 0 && !o.next.length)
  if (isFinished) {
    const d = await triage(reviewFollow, 'follow-ups from the phase reviews')
    accepted = d.filter(x => x.action === 'add' || x.action === 'split')
    stats.followups_added += accepted.length
    if (accepted.length) { results = []; log(`review added ${accepted.length} follow-ups; loop goes on`); continue }
    status = 'finished'; break
  }
  for (const m of [45, 85, 110]) {
    if (o.clock_minutes >= m && !fired.has(m)) {
      fired.add(m)
      const d = await triage([{ item: `Stop point at ${m} of 180 minutes; ${o.open_count} tasks open`, open_tasks: o.next.map(t => t.id) }], `time box: use the cut order in ${APP}/spec/5-delivery-plan.md`)
      cutNote = `PM cut decisions at ${m} min: ${JSON.stringify(d)}`
    }
  }
  if (!o.next.length) {
    if (reviewFollow.length) {
      const d = await triage(reviewFollow, 'follow-ups from the phase reviews')
      accepted = d.filter(x => x.action === 'add' || x.action === 'split')
      stats.followups_added += accepted.length
      if (accepted.length) { results = []; continue }
    }
    status = o.blocked_on_owner ? `blocked on owner: ${o.blocked_on_owner}` : 'stalled: no ready task'; break
  }
  results = (await parallel(o.next.map(t => () => runTask(t)))).filter(Boolean)
  let follow = results.flatMap(r => r.follow_ups).concat(reviewFollow)
  const blocked = results.filter(r => r.blocked)
  if (blocked.length) follow = follow.concat(blocked.map(b => ({ title: `Blocked after 2 send-backs: task ${b.id} ${b.title}`, lane: b.lane, reason: 'cut or split it by the cut order', ac: [] })))
  const decisions = await triage(follow, 'follow-ups from the builders, QA and the reviews')
  accepted = decisions.filter(d => d.action === 'add' || d.action === 'split')
  stats.followups_added += accepted.length
  log(`round ${round + 1}: ${results.filter(r => r.done).length} done, ${blocked.length} blocked, ${accepted.length} follow-ups accepted`)
}

phase('Finish')
return { status, stats }
