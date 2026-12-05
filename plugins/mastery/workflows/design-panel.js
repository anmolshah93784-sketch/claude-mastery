export const meta = {
  name: 'design-panel',
  description: 'Draft three independent designs for a brief from different angles, score each with two judges, and synthesise the winner with the best ideas of the others',
  whenToUse: 'When the design space for a feature or project is open. Args: the brief as a string, or { brief }.',
  phases: [
    { title: 'Draft', detail: 'MVP-first, risk-first, user-first' },
    { title: 'Judge', detail: 'two independent scorers per draft' },
    { title: 'Synthesize', detail: 'one plan from the ranked drafts' },
  ],
}

const brief = (typeof args === 'string' && args.trim()) || (args && args.brief) || ''
if (!brief) throw new Error('design-panel needs the brief as args, e.g. /mastery:design-panel "a CLI that ..."')

const ANGLES = [
  { key: 'mvp-first', stance: 'the smallest thing that could ship this week and teach us the most' },
  { key: 'risk-first', stance: 'what could sink this (data, security, scale, dependencies) and a design that removes those risks early' },
  { key: 'user-first', stance: 'the ideal experience for the primary user, then cut to what is buildable' },
]

const PLAN = {
  type: 'object',
  properties: {
    title: { type: 'string' },
    summary: { type: 'string' },
    stack: { type: 'string' },
    steps: { type: 'array', items: { type: 'string' } },
    risks: { type: 'array', items: { type: 'string' } },
    tradeoffs: { type: 'string' },
  },
  required: ['title', 'summary', 'stack', 'steps', 'risks'],
}

const SCORE = {
  type: 'object',
  properties: {
    score: { type: 'integer', minimum: 1, maximum: 10 },
    strengths: { type: 'array', items: { type: 'string' } },
    weaknesses: { type: 'array', items: { type: 'string' } },
  },
  required: ['score', 'strengths', 'weaknesses'],
}

const draftPrompt = (a) => `Brief: ${brief}

Design this from the ${a.key} angle: ${a.stance}. Read the repository (CLAUDE.md, docs/, existing code) so the design fits what exists. Produce a concrete plan: a stack choice with one-line justification, 4 to 8 ordered steps each with an observable acceptance check, and the main risks. Prefer boring, well-documented choices.`

const judgePrompt = (d, j) => `Brief: ${brief}

Score this design from 1 to 10 as judge #${j} (${j === 1 ? 'you weigh feasibility and time-to-first-result most' : 'you weigh correctness, maintainability and risk most'}):
${JSON.stringify(d, null, 2)}
Be specific: strengths and weaknesses must reference the brief or the repository, not generic advice.`

const judged = await pipeline(
  ANGLES,
  (a) => agent(draftPrompt(a), { label: `draft:${a.key}`, phase: 'Draft', schema: PLAN }),
  (draft, a) =>
    parallel([1, 2].map((j) => () =>
      agent(judgePrompt(draft, j), { label: `judge:${a.key}:${j}`, phase: 'Judge', schema: SCORE }),
    )).then((scores) => {
      const valid = scores.filter(Boolean)
      const avg = valid.length ? valid.reduce((s, x) => s + x.score, 0) / valid.length : 0
      return { angle: a.key, draft, scores: valid, avg }
    }),
)

const ranked = judged.filter(Boolean).sort((x, y) => y.avg - x.avg)
log(`ranked: ${ranked.map((r) => `${r.angle} ${r.avg.toFixed(1)}`).join(', ')}`)

const synthesis = await agent(
  `Brief: ${brief}

Three designs were drafted and scored (highest first):
${JSON.stringify(ranked.map((r) => ({ angle: r.angle, avg: r.avg, draft: r.draft, judges: r.scores })), null, 2)}

Write the final plan as markdown: start from the winner, graft in the specific ideas from the others that the judges praised, and drop anything a judge flagged as a real weakness. Sections: Goal, Stack, Tasks (ordered, each with an acceptance check), Risks and how each is handled, What we deliberately left out. Under 80 lines.`,
  { label: 'synthesize', phase: 'Synthesize', effort: 'xhigh' },
)

return { brief, ranking: ranked.map((r) => ({ angle: r.angle, avg: r.avg })), plan: synthesis }
