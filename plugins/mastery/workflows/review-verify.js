export const meta = {
  name: 'review-verify',
  description: 'Review a diff across four dimensions, then adversarially verify every finding with three independent refuters',
  whenToUse: 'Before merging anything risky. Args: a git diff target such as "HEAD", "HEAD~3", or "main...HEAD" (default "HEAD": staged and unstaged changes).',
  phases: [
    { title: 'Find', detail: 'one finder per dimension reads the diff' },
    { title: 'Verify', detail: 'three refuters per finding; majority decides' },
  ],
}

const target = (typeof args === 'string' && args.trim()) || (args && args.target) || 'HEAD'

const DIMENSIONS = [
  { key: 'correctness', focus: 'logic errors, off-by-one, null and empty cases, error paths, wrong assumptions about inputs' },
  { key: 'security', focus: 'untrusted input reaching shell, SQL, filesystem, network or templates; auth and secrets; unsafe deserialization' },
  { key: 'tests', focus: 'changed behaviour without a test, tests that would still pass if the change were reverted, flaky or order-dependent tests' },
  { key: 'simplicity', focus: 'duplicated logic that already exists in the repo, premature abstraction, dead code, misleading names that hide a bug' },
]

const FINDINGS = {
  type: 'object',
  properties: {
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          file: { type: 'string' },
          line: { type: 'integer' },
          title: { type: 'string' },
          scenario: { type: 'string', description: 'concrete input or state -> wrong outcome' },
          severity: { type: 'string', enum: ['high', 'medium', 'low'] },
        },
        required: ['file', 'title', 'scenario', 'severity'],
      },
    },
  },
  required: ['findings'],
}

const VERDICT = {
  type: 'object',
  properties: {
    refuted: { type: 'boolean' },
    reason: { type: 'string' },
  },
  required: ['refuted', 'reason'],
}

const findPrompt = (d) => `You are reviewing a code change for ${d.key} problems only: ${d.focus}.
Run \`git diff ${target}\` (if it prints nothing, run \`git diff HEAD~1\`) and read every changed hunk plus the code that calls it. Run the tests if a command exists.
Report only defects you can state as a concrete failure scenario (input or state -> wrong outcome). No style remarks. Return an empty list when there is nothing real.`

const refutePrompt = (f, i) => `A reviewer claims this defect in the change shown by \`git diff ${target}\` (fallback \`git diff HEAD~1\`):
File: ${f.file}${f.line ? ':' + f.line : ''}
Claim: ${f.title}
Scenario: ${f.scenario}
Your job (refuter #${i}) is to REFUTE it: read the code, trace the scenario, run a test or a quick script if that settles it. Set refuted=true if the scenario cannot happen, is already handled, or is not reachable. Default to refuted=true when uncertain. Give the decisive reason in one or two sentences.`

const perDimension = await pipeline(
  DIMENSIONS,
  (d) => agent(findPrompt(d), { label: `find:${d.key}`, phase: 'Find', schema: FINDINGS }),
  (found, d) =>
    parallel(
      ((found && found.findings) || []).map((f) => () =>
        parallel([1, 2, 3].map((i) => () =>
          agent(refutePrompt(f, i), { label: `verify:${d.key}:${f.file}`, phase: 'Verify', schema: VERDICT, effort: 'high' }),
        )).then((votes) => {
          const valid = votes.filter(Boolean)
          const upheld = valid.filter((v) => !v.refuted).length
          // Fewer than two verdicts (refuters failed or were skipped) means the
          // finding is unverified, never "refuted": it is reported separately.
          const unverified = valid.length < 2
          return { ...f, dimension: d.key, confirmed: !unverified && upheld >= 2, unverified, votes: valid }
        }),
      ),
    ),
)

const all = perDimension.filter(Boolean).flat().filter(Boolean)
const confirmed = all.filter((f) => f.confirmed)
const unverified = all.filter((f) => f.unverified)
const refuted = all.filter((f) => !f.confirmed && !f.unverified)
const order = { high: 0, medium: 1, low: 2 }
confirmed.sort((a, b) => order[a.severity] - order[b.severity])
const findersFailed = perDimension.filter((r) => r === null).length
log(`${all.length} findings raised: ${confirmed.length} confirmed, ${refuted.length} refuted, ${unverified.length} unverified; ${findersFailed} of ${DIMENSIONS.length} finders failed`)

return {
  target,
  finders_failed: findersFailed,
  confirmed: confirmed.map(({ votes, ...f }) => ({ ...f, reasons: votes.map((v) => v.reason) })),
  unverified: unverified.map(({ votes, ...f }) => ({ ...f, verdicts: votes.length })),
  refuted: refuted.map((f) => ({ file: f.file, title: f.title, dimension: f.dimension })),
}
