export const meta = {
  name: 'cleanroom',
  description: 'Clean-room rebuild of referral-check as referral-gap-check: 10 stages, pods in waves, orchestrator handover at 40 % context',
  whenToUse: 'After the owner did stage 0 (preflight) and make-input-pack.sh printed its manifest',
  phases: [
    { title: 'Resume', detail: 'read PROGRESS.md, run the preflight checks' },
    { title: 'Stage 1', detail: 'brief to requirements' },
    { title: 'Stage 2', detail: 'compiled spec, use case chosen' },
    { title: 'Stage 3', detail: 'regulations, models, timetable' },
    { title: 'Stage 4', detail: 'repo, harness, work log, CI' },
    { title: 'Stage 5', detail: 'team DX, plan and design, test plan' },
    { title: 'Stage 6', detail: 'data and foundations; the clock starts' },
    { title: 'Stage 7', detail: 'core checks R-M1 to R-M10' },
    { title: 'Stage 8', detail: 'eval and one fix' },
    { title: 'Stage 9', detail: 'architecture, guardrails, slides, demo' },
    { title: 'Stage 10', detail: 'log, hours, release' },
  ],
}

const A = args || {}
const CHARS_PER_TOKEN = 4
const HANDOVER_SHARE = 0.4
const WINDOW_TOKENS = A.windowTokens || 200000
const HANDOVER_CHARS = WINDOW_TOKENS * CHARS_PER_TOKEN * HANDOVER_SHARE
const MAX_FIX_ROUNDS = 2
const USAGE_STOP_SHARE = 0.96
const REPO = A.repo || '~/Git/referral-gap-check'
const PACK = A.pack || '~/Git/cleanroom-inputs/referral-gap-check'
const PROGRESS = `${REPO}/PROGRESS.md`
const TASKS = `${REPO}/TASKS.md`
const STOP_AFTER_WAVES = A.stopAfterWaves || 0
const CUT_ORDER = ['page', 'model-ladder', 'second-specialty', 'hl7']
const FENCE = '```'
const STAGES = A.stages || [
  { n: 1, title: 'Brief to requirements', spec: 'stages/01-brief-to-requirements.md', prs: false, pods: 1 },
  { n: 2, title: 'Compiled spec', spec: 'stages/02-compiled-spec.md', prs: false, pods: 1 },
  { n: 3, title: 'Regulations, models, timetable', spec: 'stages/03-regulations-models-timetable.md', prs: false, pods: 3 },
  { n: 4, title: 'Repo, harness, CI', spec: 'stages/04-repo-harness-ci.md', prs: false, pods: 2 },
  { n: 5, title: 'Team DX, design, test plan', spec: 'stages/05-team-design-test-plan.md', prs: true, pods: 3 },
  { n: 6, title: 'Data and foundations', spec: 'stages/06-data-and-foundations.md', prs: true, pods: 4, clockStart: true, stopPoint: { minute: 45, check: 'data and foundations merged' } },
  { n: 7, title: 'Core checks', spec: 'stages/07-core-checks.md', prs: true, pods: 4, stopPoint: { minute: 85, check: 'the CLI runs on one bundle' } },
  { n: 8, title: 'Eval and one fix', spec: 'stages/08-eval-and-fix.md', prs: true, pods: 2, stopPoint: { minute: 120, check: 'the eval ran' } },
  { n: 9, title: 'Architecture, guardrails, slides', spec: 'stages/09-architecture-slides-demo.md', prs: true, pods: 3 },
  { n: 10, title: 'Log, hours, release', spec: 'stages/10-log-hours-release.md', prs: true, pods: 1 },
]

const ROLE = {
  orchestrator: { type: 'team-build:orchestrator', model: 'sonnet' },
  pm: { type: 'team-build:product-manager', model: 'opus' },
  em: { type: 'team-build:engineering-manager', model: 'opus' },
  developer: { type: 'team-build:developer', model: 'sonnet' },
  author: { type: 'team-build:document-author', model: 'sonnet' },
  qa: { type: 'team-build:qa', model: 'haiku' },
  compliance: { type: 'reg-check:compliance-officer', model: 'sonnet' },
  reviewer: { type: 'house-rules:reviewer', model: 'sonnet' },
  scribe: { type: null, model: 'haiku' },
}

const STR = { type: 'string' }
const STRS = { type: 'array', items: STR }
const NUM = { type: 'number' }
const obj = (properties, required) => ({ type: 'object', properties, required })
const CARD = obj({ id: STR, kind: { type: 'string', enum: ['code', 'doc'] }, title: STR, req: STR, files: STRS, deps: STRS, ac: STRS, test_cmd: STR, cut: STR }, ['id', 'kind', 'title', 'req', 'files', 'deps', 'ac'])
const PLAN = obj({ cards: { type: 'array', items: CARD } }, ['cards'])
const NEXT = obj({ next: STR }, ['next'])
const NOTE = obj({ note: STR }, ['note'])
const CHECK = obj({ accept: { type: 'boolean' }, issues: STRS }, ['accept', 'issues'])
const BUILT = obj({ done: { type: 'boolean' }, pr: NUM, signing_failed: { type: 'boolean' }, summary: STR }, ['done', 'signing_failed'])
const GATE = obj({ exits: { type: 'array', items: obj({ cmd: STR, exit: NUM, tail: STR }, ['cmd', 'exit']) }, changed_files: STRS }, ['exits'])
const RUN = obj({ exit: NUM, tail: STR, timestamp: STR, clock_minutes: NUM, signing_failed: { type: 'boolean' } }, ['exit'])
const VERDICT = obj({ verdict: { type: 'string', enum: ['approve', 'changes'] }, findings: STRS, fail: NUM }, ['verdict'])
const READ = obj({ exists: { type: 'boolean' }, text: STR }, ['exists'])

async function call(role, label, prompt, schema, ph) {
  const r = ROLE[role]
  const opts = { label: `${role}:${label}`, model: r.model, schema, phase: ph }
  if (!r.type) return agent(prompt, opts)
  try {
    return await agent(prompt, { ...opts, agentType: r.type })
  } catch (e) {
    log(`agent type ${r.type} did not load: general-purpose with the role card`)
    return agent(`Act as the ${r.type} plugin agent. Follow its card.\n\n${prompt}`, { ...opts, agentType: 'general-purpose' })
  }
}

const sharesFile = (a, b) => a.files.some(f => b.files.includes(f))

function packWaves(cards, maxPods, doneIds) {
  const pending = cards.filter(c => !doneIds.has(c.id))
  const placed = new Map()
  const waves = []
  for (let pass = 0; pass <= pending.length; pass++) {
    for (const c of pending) {
      if (placed.has(c.id)) continue
      const deps = (c.deps || []).filter(d => !doneIds.has(d))
      if (deps.some(d => !placed.has(d))) continue
      let w = deps.length ? Math.max(...deps.map(d => placed.get(d))) + 1 : 0
      while (waves[w] && (waves[w].length >= maxPods || waves[w].some(o => sharesFile(o, c)))) w++
      waves[w] = [...(waves[w] || []), c]
      placed.set(c.id, w)
    }
  }
  return { waves: waves.filter(Boolean), unplaced: pending.filter(c => !placed.has(c.id)).map(c => c.id) }
}

function assertWave(wave) {
  wave.forEach((a, i) => wave.slice(i + 1).forEach(b => {
    if (sharesFile(a, b)) throw new Error(`cards ${a.id} and ${b.id} share a file in one wave`)
  }))
}

function validCards(cards, known) {
  const ids = new Set()
  return (cards || []).filter(c => {
    const ok = c && c.id && !ids.has(c.id) && !known[c.id] && Array.isArray(c.files) && c.files.length > 0
    if (ok) ids.add(c.id)
    else log(`card dropped: ${c && c.id ? c.id : '(no id)'} has no files, a repeated id, or no id`)
    return ok
  })
}

const freshState = () => ({ version: 1, stage: 1, waves_run: 0, cards: {}, done: {}, blocked: {}, cut: [], cut_level: 0, stages_done: [], timings: {}, wave_log: [], handovers: [], next: 'start stage 1' })

function renderProgress(s) {
  const ids = Object.keys(s.cards)
  const open = ids.filter(id => !s.done[id] && !s.blocked[id] && !s.cut.includes(id))
  const lines = [
    '# PROGRESS', '',
    'Code writes this file. Do not edit it by hand. A new orchestrator reads it and TASKS.md only.', '',
    `- Stage: ${s.stage}. Waves run: ${s.waves_run}. Stages done: ${s.stages_done.join(', ') || 'none'}.`,
    `- Done: ${Object.entries(s.done).map(([id, d]) => `${id}${d.pr ? ` (PR ${d.pr})` : ''}`).join(', ') || 'none'}.`,
    `- Open: ${open.join(', ') || 'none'}. Blocked: ${Object.keys(s.blocked).join(', ') || 'none'}. Cut: ${s.cut.join(', ') || 'none'}.`,
    `- Time per stage (min): ${Object.entries(s.timings).map(([n, t]) => `${n}=${t.minutes ?? 'open'}`).join(', ') || 'none'}.`,
    `- Next action: ${s.next}.`,
    `- Handovers: ${s.handovers.length}.${s.handovers.length ? ` Last note: ${s.handovers[s.handovers.length - 1].note}` : ''}`,
    '', '## State', '', `${FENCE}json`, JSON.stringify(s), FENCE, '',
  ]
  return lines.join('\n')
}

function parseProgress(text) {
  const m = String(text || '').match(/## State\s*```json\n([\s\S]*?)\n```/)
  if (!m) return null
  try {
    const s = JSON.parse(m[1])
    return s && s.version === 1 ? s : null
  } catch (e) {
    return null
  }
}

function renderTasks(s) {
  const rows = Object.values(s.cards).map(c => {
    const st = s.done[c.id] ? 'done' : s.blocked[c.id] ? 'blocked' : s.cut.includes(c.id) ? 'cut' : 'open'
    return `| ${c.id} | ${c.stage} | ${c.kind} | ${c.req} | ${st} | ${c.files.join(', ')} | ${(c.deps || []).join(', ')} |`
  })
  return ['# TASKS', '', 'Code writes this file from PROGRESS.md.', '', '| Card | Stage | Kind | Req | Status | Files | Deps |', '|---|---|---|---|---|---|---|', ...rows, ''].join('\n')
}

const writeFile = (path, text, ph) => call('scribe', 'write', `Write the text between TEXT-BEGIN and TEXT-END to the file. Use the Write tool. Change nothing.\nPATH: ${path}\nTEXT-BEGIN\n${text}\nTEXT-END`, null, ph)

const ledger = { generation: 1, chars: 0, notes: [], handovers: [] }
const run = { waves: 0 }
const withLedger = s => ({ ...s, handovers: ledger.handovers })
const saveState = async (s, ph) => { await writeFile(PROGRESS, renderProgress(withLedger(s)), ph); await writeFile(TASKS, renderTasks(s), ph) }

async function ask(state, kind, task, schema, ph) {
  const prompt = [
    `You are orchestrator generation ${ledger.generation}. Repo: ${REPO}. Input pack: ${PACK}. You never write code. Return JSON only.`,
    `${PROGRESS} now holds:`, renderProgress(withLedger(state)), `The card list is in ${TASKS}.`,
    ledger.notes.length ? `Your notes so far:\n${ledger.notes.join('\n')}` : 'You have no notes. Start from PROGRESS.md and TASKS.md.',
    `Task: ${task}`,
  ].join('\n\n')
  ledger.chars += prompt.length
  const out = await call('orchestrator', `g${ledger.generation}:${kind}:s${state.stage}`, prompt, schema, ph)
  const answer = JSON.stringify(out || {})
  ledger.chars += answer.length
  ledger.notes = [...ledger.notes, `- ${kind} s${state.stage}: ${answer.slice(0, 160)}`]
  return out
}

async function orchestrate(state, kind, task, schema, ph) {
  const out = await ask(state, kind, task, schema, ph)
  if (ledger.chars < HANDOVER_CHARS) return out
  const at = ledger.chars
  const h = await ask(state, 'handover', 'Your context is at 40 %. Write your hand-over note: what you were doing, what is next, what to watch. 5 lines at most.', NOTE, ph)
  ledger.handovers = [...ledger.handovers, { generation: ledger.generation, at_chars: at, threshold_chars: HANDOVER_CHARS, note: (h && h.note) || '(no note)' }]
  log(`handover: generation ${ledger.generation} at ${at} chars >= ${HANDOVER_CHARS} (40 % of ${WINDOW_TOKENS} tokens x ${CHARS_PER_TOKEN})`)
  await saveState(state, ph)
  ledger.generation += 1
  ledger.chars = 0
  ledger.notes = []
  return out
}

const cardText = (c, stage) => `Card ${c.id} (${c.kind}, ${c.req}): ${c.title}\nStage spec: ${PACK}/${stage.spec}\nRepo: ${REPO}. Work only in the worktree ${REPO}-wt/${c.id} on branch card/${c.id}. Touch only these files: ${c.files.join(', ')}\nAcceptance commands:\n- ${c.ac.join('\n- ')}`

function gateProblems(g, card) {
  if (!g) return ['qa returned nothing']
  const bad = (g.exits || []).filter(e => e.exit !== 0).map(e => `${e.cmd} exit ${e.exit}: ${e.tail || ''}`)
  const extra = (g.changed_files || []).filter(f => !card.files.includes(f)).map(f => `file outside the card: ${f}`)
  return [...bad, ...extra, ...((g.exits || []).length ? [] : ['qa ran no command'])]
}

async function reviewProblems(card, pr, stage, ph) {
  const ctx = cardText(card, stage)
  const [ci, rev, comp] = await parallel([
    () => call('qa', `${card.id}:ci`, `${ctx}\nRun: gh pr checks ${pr} --watch. Return the exit code and the tail.`, RUN, ph),
    () => call('reviewer', card.id, `${ctx}\nRead the diff of PR ${pr} (gh pr diff ${pr}). Return one verdict.`, VERDICT, ph),
    () => call('compliance', card.id, `${ctx}\nRun the regulation checks on the diff of PR ${pr}. Return verdict and the FAIL count.`, VERDICT, ph),
  ])
  const out = []
  if (!ci || ci.exit !== 0) out.push(`CI failed: ${(ci && ci.tail) || 'no result'}`)
  if (!rev || rev.verdict !== 'approve') out.push(`reviewer: ${((rev && rev.findings) || ['no verdict']).join('; ')}`)
  if (!comp || comp.verdict !== 'approve' || (comp.fail || 0) > 0) out.push(`compliance: ${((comp && comp.findings) || ['no verdict']).join('; ')}`)
  return out
}

async function runPod(card, stage) {
  const ph = `Stage ${stage.n}`
  const builder = card.kind === 'doc' ? 'author' : 'developer'
  const ctx = cardText(card, stage)
  let feedback = []
  let round = 0
  if (card.kind === 'code') {
    const t = await call(builder, `${card.id}:test`, `${ctx}\nStep 1: make the worktree. Write the failing outcome test only, marked with ${card.req}.`, BUILT, ph)
    if (t && t.signing_failed) return { id: card.id, status: 'stopped', reason: 'signing failed' }
    const red = await call('qa', `${card.id}:red`, `${ctx}\nRun: ${card.test_cmd || 'make test-fast'}. Return the exit code and the last 20 lines.`, RUN, ph)
    if (!red || red.exit === 0) { feedback = ['the new test did not fail first: make it test the missing behaviour'], round = 1 }
  }
  for (; round <= MAX_FIX_ROUNDS; round++) {
    const step = round === 0 ? 'Build the card. Commit signed.' : `Fix round ${round}. Fix each problem:\n- ${feedback.join('\n- ')}`
    const pr = stage.prs ? ' Then push the branch and open or update the PR. The PR body is in STE with the sections What, Intent and How to check.' : ''
    const b = await call(builder, `${card.id}:build${round}`, `${ctx}\n${step}${pr}`, BUILT, ph)
    if (b && b.signing_failed) return { id: card.id, status: 'stopped', reason: 'signing failed' }
    const g = await call('qa', `${card.id}:gate${round}`, `${ctx}\nIn the worktree run make check and each acceptance command. Also run git diff --name-only main...HEAD. Return each exit code, its tail and the changed files.`, GATE, ph)
    feedback = gateProblems(g, card)
    if (!feedback.length && stage.prs) feedback = await reviewProblems(card, b && b.pr, stage, ph)
    if (!feedback.length) return { id: card.id, status: 'ready', pr: b && b.pr }
  }
  return { id: card.id, status: 'blocked', reason: feedback.join(' | ') }
}

async function mergeCard(res, card, stage) {
  const ph = `Stage ${stage.n}`
  const row = stage.n >= 6 ? ` Then run: uv run python scripts/timelog.py card-end --card ${card.id}, and make worklog-add with REF=${card.id} and its minutes.` : ''
  const prompt = stage.prs
    ? `Run: gh pr merge ${res.pr} --squash --delete-branch.${row} Return the exit code.`
    : `In ${REPO} on main run: git merge --squash card/${card.id} && git commit -S -m "<type>: ${card.title}". Return the exit code. Set signing_failed if git says the signature failed.`
  return call(stage.prs ? 'qa' : builderFor(card), `${card.id}:merge`, `${cardText(card, stage)}\n${prompt}`, RUN, ph)
}
const builderFor = card => (card.kind === 'doc' ? 'author' : 'developer')

async function stamp(stage, event, ph) {
  const cmd = stage.n >= 5 ? `uv run python scripts/timelog.py stage-${event} --stage ${stage.n}` : 'date -u +%Y-%m-%dT%H:%M:%SZ'
  return call('qa', `stamp:s${stage.n}:${event}`, `In ${REPO} run: ${cmd}. Return the exit code, the timestamp and clock_minutes if the output has them.`, RUN, ph)
}

const stageCards = (s, n) => Object.values(s.cards).filter(c => c.stage === n)
const isOpen = (s, c) => !s.done[c.id] && !s.blocked[c.id] && !s.cut.includes(c.id)
const usageHigh = () => typeof budget !== 'undefined' && budget.total && budget.spent() >= USAGE_STOP_SHARE * budget.total

async function planStage(state, stage, ph) {
  const plan = await orchestrate(state, 'plan', `Read ${PACK}/${stage.spec}. Split stage ${stage.n} into cards: one requirement ID or one doc each, 300 changed lines at most, every file that a card touches in its files list (Makefile, AGENTS.md too), deps by card id. Prefix ids with S${stage.n}-.`, PLAN, ph)
  let cards = validCards(plan && plan.cards, state.cards)
  const checks = await parallel(['pm', 'em'].map(r => () => call(r, `cards:s${stage.n}`, `Check these cards of stage ${stage.n} against ${PACK}/${stage.spec}, the requirement IDs and the brief. Accept, or list issues.\n${JSON.stringify(cards)}`, CHECK, ph)))
  const issues = checks.filter(c => c && !c.accept).flatMap(c => c.issues)
  if (issues.length) {
    const again = await orchestrate(state, 'revise', `PM and EM issues. Return the full revised card list once.\n- ${issues.join('\n- ')}`, PLAN, ph)
    cards = validCards(again && again.cards, state.cards).length ? validCards(again.cards, state.cards) : cards
  }
  return { ...state, cards: { ...state.cards, ...Object.fromEntries(cards.map(c => [c.id, { ...c, stage: stage.n }])) } }
}

async function runWaves(state, stage, ph) {
  let s = state
  for (;;) {
    const cutTags = CUT_ORDER.slice(0, s.cut_level)
    const newCut = stageCards(s, stage.n).filter(c => isOpen(s, c) && c.cut && cutTags.includes(c.cut)).map(c => c.id)
    if (newCut.length) { log(`cut by the cut order: ${newCut.join(', ')}`); s = { ...s, cut: [...s.cut, ...newCut] } }
    const doneIds = new Set(Object.keys(s.done))
    const open = stageCards(s, stage.n).filter(c => isOpen(s, c))
    const { waves, unplaced } = packWaves(open, stage.pods, doneIds)
    if (unplaced.length) s = { ...s, blocked: { ...s.blocked, ...Object.fromEntries(unplaced.map(id => [id, 'a dependency is blocked, cut or unknown'])) } }
    if (!waves.length) return { state: s, status: 'stage-open-done' }
    if (usageHigh()) return { state: { ...s, next: 'usage at 96 %: resume with the run id' }, status: 'paused-usage' }
    if (STOP_AFTER_WAVES && run.waves >= STOP_AFTER_WAVES) return { state: { ...s, next: `resume at stage ${stage.n}` }, status: 'paused' }
    const wave = waves[0]
    assertWave(wave)
    const results = (await parallel(wave.map(c => () => runPod(c, stage)))).map((r, i) => r || { id: wave[i].id, status: 'blocked', reason: 'pod returned nothing' })
    const stop = results.find(r => r.status === 'stopped')
    if (stop) return { state: { ...s, next: `signing failed on ${stop.id}: unlock 1Password, run 'op signin', then resume` }, status: 'stopped' }
    for (const r of results) {
      if (r.status !== 'ready') { s = { ...s, blocked: { ...s.blocked, [r.id]: r.reason } }; continue }
      const m = await mergeCard(r, s.cards[r.id], stage)
      if (m && m.signing_failed) return { state: { ...s, next: `signing failed on merge of ${r.id}: unlock 1Password, then resume` }, status: 'stopped' }
      s = m && m.exit === 0 ? { ...s, done: { ...s.done, [r.id]: { pr: r.pr || null } } } : { ...s, blocked: { ...s.blocked, [r.id]: 'merge failed' } }
    }
    run.waves += 1
    s = { ...s, waves_run: s.waves_run + 1, wave_log: [...s.wave_log, { stage: stage.n, cards: wave.map(c => c.id) }] }
    const nx = await orchestrate(s, 'wave', `Wave done: ${JSON.stringify(results.map(r => ({ id: r.id, status: r.status, pr: r.pr })))}. Give the next action in one line.`, NEXT, ph)
    s = { ...s, next: (nx && nx.next) || s.next }
    await saveState(s, ph)
  }
}

function applyStopPoint(s, stage, minutes) {
  if (!stage.stopPoint || typeof minutes !== 'number' || minutes <= stage.stopPoint.minute) return s
  const level = Math.min(s.cut_level + 1, CUT_ORDER.length)
  log(`stop point missed: ${stage.stopPoint.check} at minute ${minutes} > ${stage.stopPoint.minute}. Cut from now on: ${CUT_ORDER.slice(0, level).join(', ')}`)
  return { ...s, cut_level: level }
}

phase('Resume')
const read = await call('scribe', 'read', `Read the file. Return exists and its full text without a change.\nPATH: ${PROGRESS}`, READ, 'Resume')
let state = read && read.exists ? parseProgress(read.text) : freshState()
if (!state) return { status: 'stopped', reason: 'PROGRESS.md has no valid state block. Fix or remove it.' }
ledger.handovers = state.handovers
ledger.generation = state.handovers.length + 1
const pre = await call('qa', 'preflight', `Run each check and return its exit code: gh auth status; ollama list | grep -q gemma4:e4b-mlx; test -f ${PACK}/MANIFEST.sha256 && (cd ${PACK} && shasum -a 256 -c MANIFEST.sha256 --quiet); git -C ${REPO} commit --allow-empty --dry-run -S -m preflight.`, GATE, 'Resume')
const preBad = gateProblems(pre, { files: [] })
if (preBad.length) return { status: 'stopped', reason: `preflight failed: ${preBad.join(' | ')}` }

for (const stage of STAGES) {
  if (state.stages_done.includes(stage.n)) continue
  const ph = `Stage ${stage.n}`
  phase(ph)
  state = { ...state, stage: stage.n }
  if (!state.timings[stage.n]) {
    if (stage.clockStart) await call('qa', `clock:s${stage.n}`, `In ${REPO} run: make worklog-start. Return the exit code.`, RUN, ph)
    const t = await stamp(stage, 'start', ph)
    state = { ...state, timings: { ...state.timings, [stage.n]: { start: (t && t.timestamp) || null } } }
  }
  if (!stageCards(state, stage.n).length) state = await planStage(state, stage, ph)
  await saveState(state, ph)
  for (let review = 0; review < 2; review++) {
    const res = await runWaves(state, stage, ph)
    state = res.state
    if (res.status !== 'stage-open-done') { await saveState(state, ph); return { status: res.status, next: state.next, handovers: ledger.handovers.length, wave_log: state.wave_log } }
    if (review === 1) break
    const checks = await parallel(['pm', 'em'].map(r => () => call(r, `accept:s${stage.n}`, `Stage ${stage.n} is built. Accept it against ${PACK}/${stage.spec} and the system design, or list issues.`, CHECK, ph)))
    const issues = checks.filter(c => c && !c.accept).flatMap(c => c.issues)
    if (!issues.length) break
    const fix = await orchestrate(state, 'followup', `PM and EM reject stage ${stage.n}. Return fix cards (one round only).\n- ${issues.join('\n- ')}`, PLAN, ph)
    const cards = validCards(fix && fix.cards, state.cards)
    state = { ...state, cards: { ...state.cards, ...Object.fromEntries(cards.map(c => [c.id, { ...c, stage: stage.n }])) } }
  }
  const end = await stamp(stage, 'end', ph)
  state = applyStopPoint(state, stage, end && end.clock_minutes)
  state = { ...state, stages_done: [...state.stages_done, stage.n], timings: { ...state.timings, [stage.n]: { ...state.timings[stage.n], end: (end && end.timestamp) || null, minutes: end && typeof end.clock_minutes === 'number' ? end.clock_minutes : null } }, next: `start stage ${stage.n + 1}` }
  await saveState(state, ph)
}

return { status: 'done', done: Object.keys(state.done).length, blocked: state.blocked, cut: state.cut, handovers: ledger.handovers, wave_log: state.wave_log }
