export const meta = {
  name: 'cleanroom',
  description: 'Runs the 10 stage prompts of the clean-room rebuild in order, checks each stage by its acceptance commands, resumes from PROGRESS.md',
  whenToUse: 'After the owner did stage 0 (preflight) and make-input-pack.sh printed its manifest',
  phases: [
    { title: 'Resume', detail: 'read PROGRESS.md, run the preflight checks' },
    { title: 'Stage 1', detail: 'brief to requirements' },
    { title: 'Stage 2', detail: 'compiled spec' },
    { title: 'Stage 3', detail: 'regulations, models, timetable' },
    { title: 'Stage 4', detail: 'repo, harness, work log, CI' },
    { title: 'Stage 5', detail: 'team, design, test plan' },
    { title: 'Stage 6', detail: 'data and foundations; the clock starts' },
    { title: 'Stage 7', detail: 'core checks R-M1 to R-M10' },
    { title: 'Stage 8', detail: 'eval and one fix' },
    { title: 'Stage 9', detail: 'architecture, guardrails, slides, demo' },
    { title: 'Stage 10', detail: 'log, hours, release' },
  ],
}

// The script sends the prompts of prompts.md in order, the same text a developer types by hand.
// Code decides: a stage is done only when each acceptance command exits 0.

const A = args || {}
const MAX_FIX_ROUNDS = 2
const USAGE_STOP_SHARE = 0.96
const REPO = A.repo || '~/Git/referral-gap-check'
const PACK = A.pack || '~/Git/cleanroom-inputs/referral-gap-check'
const PROMPTS = `${PACK}/stages/prompts.md`
const PROGRESS = A.progress || '~/Git/cleanroom-runs/referral-gap-check/PROGRESS.md'
const STOP_AFTER_STAGES = A.stopAfterStages || 0
const CUT_ORDER = ['page', 'model-ladder', 'second-specialty', 'hl7']
const FENCE = '```'
const STAGES = A.stages || [
  { n: 1, spec: 'stages/01-brief-to-requirements.md' },
  { n: 2, spec: 'stages/02-compiled-spec.md' },
  { n: 3, spec: 'stages/03-regulations-models-timetable.md' },
  { n: 4, spec: 'stages/04-repo-harness-ci.md' },
  { n: 5, spec: 'stages/05-team-design-test-plan.md' },
  { n: 6, spec: 'stages/06-data-and-foundations.md', clockStart: true, stopPoint: { minute: 45, check: 'data and foundations merged' } },
  { n: 7, spec: 'stages/07-core-checks.md', stopPoint: { minute: 85, check: 'the CLI runs on one bundle' } },
  { n: 8, spec: 'stages/08-eval-and-fix.md', stopPoint: { minute: 120, check: 'the eval ran' } },
  { n: 9, spec: 'stages/09-architecture-slides-demo.md' },
  { n: 10, spec: 'stages/10-log-hours-release.md' },
]

const STR = { type: 'string' }
const NUM = { type: 'number' }
const obj = (properties, required) => ({ type: 'object', properties, required })
const DID = obj({ summary: STR, signing_failed: { type: 'boolean' } }, ['summary', 'signing_failed'])
const GATE = obj({ exits: { type: 'array', items: obj({ cmd: STR, exit: NUM, tail: STR }, ['cmd', 'exit']) } }, ['exits'])
const RUN = obj({ exit: NUM, tail: STR, timestamp: STR, clock_minutes: NUM }, ['exit'])
const READ = obj({ exists: { type: 'boolean' }, text: STR }, ['exists'])

const worker = (label, prompt, schema, ph) => agent(prompt, { label, schema, phase: ph, agentType: 'general-purpose' })
const tool = (label, prompt, schema, ph) => agent(prompt, { label, schema, phase: ph, model: 'haiku' })

const freshState = () => ({ version: 2, stages_done: [], cut_level: 0, timings: {}, rounds: {}, log: [], next: 'start stage 1' })

function renderProgress(s) {
  const t = Object.entries(s.timings).map(([n, x]) => `${n}=${x.minutes ?? 'open'}`).join(', ')
  return [
    '# PROGRESS', '',
    'The runner writes this file. Do not edit it by hand.', '',
    `- Stages done: ${s.stages_done.join(', ') || 'none'}.`,
    `- Fix rounds per stage: ${Object.entries(s.rounds).map(([n, r]) => `${n}=${r}`).join(', ') || 'none'}.`,
    `- Cut from now on: ${CUT_ORDER.slice(0, s.cut_level).join(', ') || 'nothing'}.`,
    `- Clock minutes at stage end: ${t || 'none'}.`,
    `- Next action: ${s.next}.`,
    '', '## State', '', `${FENCE}json`, JSON.stringify(s), FENCE, '',
  ].join('\n')
}

function parseProgress(text) {
  const m = String(text || '').match(/## State\s*```json\n([\s\S]*?)\n```/)
  if (!m) return null
  try {
    const s = JSON.parse(m[1])
    return s && s.version === 2 ? s : null
  } catch (e) {
    return null
  }
}

const save = (s, ph) => tool('scribe:write', `Write the text between TEXT-BEGIN and TEXT-END to the file. Make the folder if it is missing. Use the Write tool. Change nothing.\nPATH: ${PROGRESS}\nTEXT-BEGIN\n${renderProgress(s)}\nTEXT-END`, null, ph)

function failures(g) {
  if (!g || !(g.exits || []).length) return ['the check ran no command']
  return g.exits.filter(e => e.exit !== 0).map(e => `${e.cmd}: exit ${e.exit}: ${e.tail || ''}`)
}

function stagePrompt(stage, s) {
  const cut = CUT_ORDER.slice(0, s.cut_level)
  return [
    `Open ${PROMPTS}. <PACK> means ${PACK}.`,
    `Do what the section "Rules for every prompt" says, then the section "Stage ${stage.n}".`,
    cut.length ? `Cut these extras by the cut order, because a stop point was missed: ${cut.join(', ')}.` : '',
    'Return a summary of 5 lines at most. Set signing_failed if a signed commit failed.',
  ].filter(Boolean).join('\n')
}

const checkPrompt = stage => `In ${REPO}, run each command of the section "Acceptance commands" in ${PACK}/${stage.spec}. Change no file. Return each command, its exit code and its last 10 lines.`

const fixPrompt = (stage, bad) => `Open ${PROMPTS}. <PACK> means ${PACK}. Follow "Rules for every prompt", then the section "Fix prompt" with N = ${stage.n} and these failures:\n- ${bad.join('\n- ')}\nReturn a summary. Set signing_failed if a signed commit failed.`

async function stamp(stage, event, ph) {
  const cmd = stage.n >= 5 ? `uv run python scripts/timelog.py stage-${event} --stage ${stage.n}` : 'date -u +%Y-%m-%dT%H:%M:%SZ'
  return tool(`stamp:s${stage.n}:${event}`, `In ${REPO} run: ${cmd}. Return the exit code, the timestamp and clock_minutes if the output has them.`, RUN, ph)
}

function applyStopPoint(s, stage, minutes) {
  if (!stage.stopPoint || typeof minutes !== 'number' || minutes <= stage.stopPoint.minute) return s
  const level = Math.min(s.cut_level + 1, CUT_ORDER.length)
  log(`stop point missed: ${stage.stopPoint.check} at minute ${minutes} > ${stage.stopPoint.minute}. Cut from now on: ${CUT_ORDER.slice(0, level).join(', ')}`)
  return { ...s, cut_level: level }
}

const usageHigh = () => typeof budget !== 'undefined' && budget.total && budget.spent() >= USAGE_STOP_SHARE * budget.total

async function runStage(stage, s, ph) {
  const first = await worker(`stage:s${stage.n}:prompt`, stagePrompt(stage, s), DID, ph)
  if (first && first.signing_failed) return { ok: false, rounds: 0, next: `signing failed in stage ${stage.n}: unlock 1Password, then start the runner again` }
  let bad = failures(await tool(`check:s${stage.n}:0`, checkPrompt(stage), GATE, ph))
  let round = 0
  while (bad.length && round < MAX_FIX_ROUNDS) {
    round += 1
    log(`stage ${stage.n}: ${bad.length} acceptance command(s) failed, fix round ${round}`)
    const fix = await worker(`stage:s${stage.n}:fix${round}`, fixPrompt(stage, bad), DID, ph)
    if (fix && fix.signing_failed) return { ok: false, rounds: round, next: `signing failed in stage ${stage.n}: unlock 1Password, then start the runner again` }
    bad = failures(await tool(`check:s${stage.n}:${round}`, checkPrompt(stage), GATE, ph))
  }
  if (bad.length) return { ok: false, rounds: round, next: `stage ${stage.n} failed after ${round} fix rounds: ${bad.join(' | ')}. Fix it by hand, then start the runner again` }
  return { ok: true, rounds: round }
}

phase('Resume')
const read = await tool('scribe:read', `Read the file. Return exists and its full text without a change.\nPATH: ${PROGRESS}`, READ, 'Resume')
let state = read && read.exists ? parseProgress(read.text) : freshState()
if (!state) return { status: 'stopped', reason: 'PROGRESS.md has no valid state block. Fix or remove it.' }
const pre = await tool('preflight', `Run each check and return its exit code: gh auth status; ollama list | grep -q gemma4:e4b-mlx; cd ${PACK} && shasum -a 256 -c MANIFEST.sha256 --quiet; git -C ${REPO} commit --allow-empty --dry-run -S -m preflight.`, GATE, 'Resume')
const preBad = failures(pre)
if (preBad.length) return { status: 'stopped', reason: `preflight failed: ${preBad.join(' | ')}` }

let ran = 0
for (const stage of STAGES) {
  if (state.stages_done.includes(stage.n)) continue
  const ph = `Stage ${stage.n}`
  phase(ph)
  if (usageHigh()) { state = { ...state, next: `usage at 96 %: start the runner again at stage ${stage.n}` }; await save(state, ph); return { status: 'paused-usage', next: state.next } }
  if (STOP_AFTER_STAGES && ran >= STOP_AFTER_STAGES) { state = { ...state, next: `start stage ${stage.n}` }; await save(state, ph); return { status: 'paused', next: state.next } }
  if (stage.clockStart && !state.timings[stage.n]) await tool(`clock:s${stage.n}`, `In ${REPO} run: make worklog-start. Return the exit code.`, RUN, ph)
  const start = await stamp(stage, 'start', ph)
  state = { ...state, timings: { ...state.timings, [stage.n]: { start: (start && start.timestamp) || null } } }
  const res = await runStage(stage, state, ph)
  state = { ...state, rounds: { ...state.rounds, [stage.n]: res.rounds }, log: [...state.log, { stage: stage.n, ok: res.ok, rounds: res.rounds }] }
  if (!res.ok) { state = { ...state, next: res.next }; await save(state, ph); return { status: 'stopped', next: state.next, stages_done: state.stages_done } }
  const end = await stamp(stage, 'end', ph)
  const minutes = end && typeof end.clock_minutes === 'number' ? end.clock_minutes : null
  state = applyStopPoint(state, stage, minutes)
  state = { ...state, stages_done: [...state.stages_done, stage.n], timings: { ...state.timings, [stage.n]: { ...state.timings[stage.n], end: (end && end.timestamp) || null, minutes } }, next: `start stage ${stage.n + 1}` }
  await save(state, ph)
  ran += 1
}

return { status: 'done', stages_done: state.stages_done, rounds: state.rounds, cut: CUT_ORDER.slice(0, state.cut_level) }
