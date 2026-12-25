// The $.state contract of the navigator mod (design §3): one session atom holding NavState.
// Self-contained by the engine's rule: lib/state.ts imports these types from here.

export type Group = { title: string; done: number; total: number }

export type Change = {
  id: string
  appetite: string | null
  done: number
  total: number
  groups: Group[]
  planHash: string // hash of design.md without its Delivery decisions (D-15); '' if none
  designMtime?: number // design.md's mtime in ms (D-29); absent in a change stored by an older version
  hasDesign: boolean
  hasTasks: boolean
  archived: boolean // the change just archived, still followed (D-3)
}

// ---- workflow files (design §4.1); lib/workflow.ts is their one validator
export type ChangePredicate =
  'none' | 'proposal' | 'plan' | 'tasks-no-design' | 'tasks-open' | 'tasks-partial' | 'tasks-done' | 'archived' | 'merged'

export type Activate = {
  skills?: string[]
  agents?: string[]
  commands?: string[] // regexes; a command that matches activates the workflow (D-7)
  unlessTicked?: string[] // skills of `skills` that do not activate it while the change has a ticked task (D-9)
  openChange?: boolean
  change?: ChangePredicate
  interactive?: boolean
}

export type Phase = {
  id: string
  owner: string
  expect: { skill: string; by: 'commit' | 'exit' }[]
  allow?: string[]
  gates?: string[]
  criteria?: { succeeds: string; fails: string }
  deny?: DenyRule[] // tools the model may not use on these paths while in the phase (D-9)
  // workflow-contract D-2: validated here, read by no navigator module
  loads?: string[] // skill names or `<skill>/<path>` files
  proponent?: string // a role id
  opponent?: { role: string } | { human: string } | { none_yet: string }
  model?: 'fable' | 'opus' | 'sonnet' | 'haiku'
  next?: { trigger: 'continue' | 'developer' | 'merge' | 'ci' | 'schedule' | 'webhook' | 'none'; phase?: string; when?: string }[]
  enter: { skills?: string[]; agents?: string[]; change?: ChangePredicate | ChangePredicate[] }
}

/** A phase's tool limit: `tools` on `paths` inside the repository, but not on `except` (D-9). */
export type DenyRule = { tools: string[]; paths: string[]; except?: string[] }

/** The actions a gate can guard (D-5). */
export type GuardAction = 'ship' | 'merge' | 'publish' | 'archive'

export type Gate =
  | { kind: 'command'; match: string; run?: string }
  | { kind: 'check'; run: string; inline?: boolean; timeout?: number; guards?: GuardAction[] } // D-3
  | { kind: 'skill'; skill: string }
  | { kind: 'consent'; shown: string; before: string }
  | { kind: 'file'; glob: string; guards?: GuardAction[] }

/** A review entry in a file may instead be `{same_as: <key>}` (DEC-10); `expandReviews` copies the target in, so a parsed
 *  workflow holds only full entries. */
export type Review = {
  challenge: string
  reviewers: number
  lenses?: string[] | string[][] // one pass's lenses, or the grouped runs' lenses (D-4)
  risk_reviewers?: number // the ceiling when the stage's mark recorded a risk (D-4); absent: `reviewers` stands
  epic_end?: string[][] // the last build stage's Challenge, in place of its run: lens groups (D-3)
  /** D-12, D-2: a stage adding at most `max_added_lines` outside `exclude` needs `reviewers` runs (0: none). */
  small_stage?: { max_added_lines: number; reviewers: number; lenses: string[][]; exclude?: string[] }
  ux: null | { wording: string; extra_reviewers: number }
  check: string
  checker: boolean
  tester: null | string
}

export type Workflow = {
  name: string
  title: string
  owner: string
  provisional?: boolean
  mode?: 'loose' | 'strict'
  /** DD-32: a building workflow's commit, ship and archive checks warn and never block, and it asks no consent;
   *  shaping and operating keep today's denials. Absent: building. */
  stage?: 'shaping' | 'building' | 'operating'
  extends?: string
  activate: Activate
  variants?: { name: string; phases: string[]; activate: Activate }[]
  phases: Phase[]
  gates?: Record<string, Gate>
  reviews?: Record<string, Review>
  roles?: Partial<Record<'reviewer' | 'checker' | 'tester', { agents?: string[]; describe?: string }>> & {
    matrix?: Record<string, string> // review lens or run kind → role-inventory role (D-45 C1)
  }
  replaces?: Record<string, string>
  planDrift?: { ignore: string[] }
  decisions?: { escalate: string[] } // what waits for the owner (workflow-contract DEC-9)
  source?: string // the file it was read from; set by resolveWorkflows, never written in a file
}

export type Role = 'reviewer' | 'checker' | 'tester' | 'other'
export type HygieneEvent = 'commit' | 'phase-left' | 'task-group-done' | 'pr-merged' | 'archived'

export type Warning = { key: string; message: string; remedy: string | null; owner: string }

export type Subagent = {
  agentId: string
  toolUseId: string
  type: string
  model: string
  description: string
  startedAt: number
  tokens: number
  done: boolean
  rootPath: string | null // the working tree it writes in; null until its first tool call (D-2)
  skills: string[] // the skills loaded in it, by name (D-4)
}

/** The working tree the lead follows; `common` is `git rev-parse --git-common-dir`, absolute (D-1). */
export type Root = { path: string; common: string; branch: string }
/** A `Skill` tool call in flight; `agentId` is null for the lead (D-4). */
export type SkillCall = { toolUseId: string; name: string; agentId: string | null; at: number; loaded: boolean }
/** An `agent.spawn` not yet resolved, keyed by its tool_use_id (D-4). */
export type PendingSpawn = { toolUseId: string; type: string; at: number; skills: string[] }

export type SkillUse = { name: string; at: number; phase: string | null }

export type GateState = { state: 'ok' | 'fail' | 'stale' | 'none'; at: number; detail: string }

export type NavState = {
  version: 1
  sessionId: string
  change: Change | null
  openChanges: number
  root: Root | null // the lead's working tree (D-1, D-2)
  lastChangeId: string | null // the change last followed; an archived one is still followed while it names the branch (D-3, D-8)
  mergedBranches: string[] // branches seen merged (D-5)
  skillCalls: SkillCall[]
  pendingSpawns: PendingSpawn[]
  workflows: Workflow[]
  interactive: boolean
  workflow: string | null
  variant: string | null
  phase: string | null
  phaseAt: number // when the phase was entered; skills and commands after it count for it
  signalPhase: string | null // the phase the latest skill, agent or command entered
  consent: Record<string, boolean> // consent gate id → answered since its last `before` command
  consentShown: boolean // an answer matched a consent gate's `shown`; the next prompt answers it
  // `session` is the Mode switch for this session only (DD-35); null follows the repo.
  mode: { repo: 'loose' | 'strict'; session: 'loose' | 'strict' | null }
  skills: SkillUse[]
  subagents: Subagent[]
  gates: Record<string, GateState>
  /** The passed gates of a change the session left, with the design hash they were read against; returning to it restores them (#207). */
  gatesByChange: Record<string, { gates: Record<string, GateState>; planHash: string }>
  warnings: Warning[]
  planTruncated: boolean // the last plan-drift read saw more than the diff cap
  planAdded: number | null // added lines the last plan-drift read counted (D-12); null before a read and after a change switch (D-22)
  smallAdded: number | null // the last read's uncapped `--numstat` count outside `small_stage.exclude` (D-2); null as `planAdded`
  accepted: string[] // warning keys recorded as deviations (deviations.md, or this session outside a change)
  // ---- subagent rules and hygiene (design §6.3, §6.5); thresholds are the guardrails file, unparsed
  thresholds: unknown
  parentModel: string
  lastPromptAt: number // the time of the person's last prompt, from the acts log and the transcript; the `Stop` check's boundary (D-10)
  turnId: string // the current main turn; PD-8 counts reviewer spawns per turn
  turnRoles: Role[]
  marked: boolean // a mark line was shown in this session (D-9)
  markWarned: boolean // the missing-mark warning was given once
  mark: null | { change: string; stage: string; risk: boolean } // the last mark line: its change and stage, and whether it recorded a risk (D-4)
  workerThisTurn: boolean // the lead spawned an implementer or code-reviewer in this turn
  turnEvents: ({ kind: 'skill'; name: string; agent: string } | { kind: 'tool' | 'spawn'; agent: string })[]
  agentCalls: Record<string, number> // tool calls per subagent (PD-6)
  gateRuns: Record<string, number> // full-gates runs per subagent (D-5)
  shipLog: ({ kind: 'spawn'; role: Role } | { kind: 'ship' })[] // per change (PD-9)
  hygieneEvents: HygieneEvent[] // since the last safe point or task boundary
  offer: 'compact' | 'fresh' | null
  sessionTokens: number // main turns' usage summed; subagents carry their own
  usd: number | null // the session's cost as Claude Code reports it
  seen: string[]
}

declare module 'claude-code' {
  interface PluginState {
    'meaningfy-navigator': { state: NavState }
  }
}
