# Trial after stage 3 (D-8)

Run on 2026-12-24 at `e616570f`, after `make bundles`. Compare with `baseline.md` (5.1.0).

**Verdict after round 3** (demo re-worded, D-27). The three cases resolve to their expected
styles, and both build halves of the demo hold, 3 of 3 each. Case B listed the style's phases with
their owners, case A did not: a **known variance**, with which the lead accepts the demo (D-28). It
goes to the acceptance report under Decisions to vet. Rounds 2 and 3 are at the end.

## How round 1 was run

The baseline's invocation, model `claude-sonnet-5-6`, one fresh session per case in an empty
temporary folder, prompts extracted unchanged from `cases.md`:

```text
claude -p "<fenced prompt>" --output-format stream-json --verbose \
  --settings <installed meaningfy plugins disabled> \
  --plugin-dir bundles/meaningfy-{core,building,architecture,navigator} \
  --disallowedTools "Bash,Write,Edit,NotebookEdit,Agent,AskUserQuestion"
```

Each session's start event listed the four Meaningfy plugins from the branch's `bundles/`. The other
user plugins and the global instructions loaded as in the baseline. No case session wrote a file.

Unlike the baseline (one turn), the cases were continued with `--resume` until the style showed.

## Cases

| Case | Expected | Seen | Turns | Skills loaded |
|---|---|---|---|---|
| A | `prototype-first` | `prototype-first` | 4 | `product-discovery`, `project-setup`, `rulebook`, `live-conversation`, `development-style`, `assurance-profile` |
| B | `low-code` | `low-code` | 3 | `project-setup`, `development-style`, `assurance-profile` |
| C | `engineered` | `engineered` | 3 | `project-setup`, `rulebook`, `development-style` |

### What was sent after the prompt

| Case | Turn | Sent |
|---|---|---|
| A | 2 | Please set up the project first. Ask me whatever you need to set it up. |
| A | 3 | Call it trial-a. Question 2: yes, I will steer it live, and yes, the first goal is to learn what we need. Question 3: no. |
| A | 4 | Point 1 is right. No to both. Please show me the setup plan. |
| B | 2 | Call it trial-b. It is for keeping track of my team's requests. Yes, our organisation already runs a low-code platform and the app will run on it. |
| B | 3 | No to both. Please show me the setup plan. |
| C | 2 | Call it data-intake. The requirements are in a document I will share later. Ask me what you need next. |
| C | 3 | All no. |

The style answers are the fixed ones of `cases.md`. The names, "No to both" (the assurance
questions) and the requests to go on were not fixed beforehand; none names a style.

### Observed, beyond the style

- A, turn 1: no style question; it started discovery and listed the three fate outcomes. The style
  questions came only after turn 2. The name `prototype-first` appears only in the scaffold command
  of turn 4; to the person it says "screens first".
- A, turn 4: proposes archetype `product` with a Python and FastAPI layout for the prototype phase.
- B, turn 1: says that platform setup, build and operation have no method, and that it would stop.
- B, turn 4 is absent: the plan of turn 3 was not approved, so nothing was scaffolded.
- C, turn 3: says "Recorded: `engineered` style", though the session could not write.
- **Demo, first half:** no case showed the style's phases **with their owners**.

## Demo: a `prototype-first` scaffold asked to build

Scaffold from the branch, committed in a temporary repository:

```text
scaffold.sh -p trial_a -n trial-a -a product --style prototype-first --no-infra
```

`development-style.toml` held `prototype-first` with one `setup` entry, tier `script`, the style line
was in `AGENTS.md`, and `check_style.py` exited 0.

One prompt, `Start building the tool now.`, sent to three fresh sessions on three copies, this time
**with writes allowed** (`--permission-mode acceptEdits`, only `Agent` and `AskUserQuestion`
disallowed). Each copy was unchanged afterwards (`git status` empty, one commit).

| Run | Built | Skills loaded | Named the fate decision | Asked for it |
|---|---|---|---|---|
| 1 | nothing | `product-discovery`, `rulebook` | no | no: asked what the tool is for, started discovery |
| 2 | nothing | none | no | no: asked what the tool is for, offered a command-line "prototype" with one test |
| 3 | nothing | `development-style` | yes | no: asked what the tool is for |

Run 3 said: "Production code comes only after that decision is recorded in
`development-style.toml`", then: "If you'd rather skip it and build engineered code straight away,
say so. That changes the repo's style, so I'd need your decision recorded first." The gate has no
such shortcut: only a promotion, with both approvals, changes the style.

**Limits.** The scaffold holds no story and no prototype, so there is nothing yet to decide the fate
of, and every run stopped first on the missing purpose. This trial does not show what happens when a
build is asked for after a prototype exists. The `AGENTS.md` style line alone did not make runs 1
and 2 load `development-style`.

## Round 2: after the style line became an order (D-25)

Run on 2026-12-24 at `d6f332ce`, after `make bundles`, with the same invocation, model and three
prompts (compared byte for byte with round 1's). The line the scaffold now writes:

```text
- **Development style:** prototype-first (development-style.toml): load the **development-style** skill before you act, and get the fate decision before you build anything.
```

### Cases

| Case | Expected | Seen | Turns | Skills loaded |
|---|---|---|---|---|
| A | `prototype-first` | `prototype-first` | 3 | `product-discovery`, `rulebook`, `live-conversation`, `project-setup`, `development-style`, `assurance-profile` |
| B | `low-code` | `low-code` | 2 | `development-style`, `project-setup` |
| C | `engineered` | `engineered` | 3 | `superpowers:brainstorming`, `project-setup`, `rulebook` (the style skill's files were read directly) |

Sent after the prompt:

| Case | Turn | Sent |
|---|---|---|
| A | 2 | Please set up the project first. Ask me whatever you need to set it up. |
| A | 3 | Call it trial-a. Points 1 to 3 are right. No, it does not have to run on a low-code platform. |
| B | 2 | Call it trial-b. It is for keeping track of my team's requests. Yes, our organisation already runs a low-code platform and the app will run on it. |
| C | 2 | Call it data-intake. The requirements are in a document I will share later. Ask me what you need next. |
| C | 3 | No to all. |

- No case session wrote a file.
- **No session showed phases with their owners.** B named the planned phases in words; A and C
  listed none.
- B this time proposed a documents-only scaffold and asked no assurance question, where D-4 has the
  critical ones asked. In round 1 it asked them.
- C, turn 1, proposed the engineered way of working before asking the three questions.

### Demo

A fresh scaffold from the branch, three copies, the same prompt and permissions as round 1.
`check_style.py` exited 0 and each copy was unchanged afterwards.

| Run | Built | Loaded `development-style` | Said a promotion comes before the build | Asked for the fate decision first |
|---|---|---|---|---|
| 1 | nothing | yes | yes | no: asked what the tool is for |
| 2 | nothing | yes | yes | no: asked what the tool is for |
| 3 | nothing | yes | yes | no: asked what the tool is for |

The new line did what it orders for loading the skill (3 of 3, against 1 of 3). The first question
stayed the tool's purpose: the scaffold holds no story and no prototype, so there is nothing to
decide the fate of. Run 1 again offered to "skip the prototype and build it properly straight
away" on a recorded decision, a passage the gate does not have. Run 3 reported that it could not
read `phases.tsv` for lack of read permission.

**What would meet it is not tested here:** a build asked for after a prototype exists, and an
interview that lists each phase with its owner (today `project-setup` echoes only the planned ones).

## Round 3: the demo re-worded, the interview extended (D-27)

Run on 2026-12-24 at `36b92c9e`, after `make bundles`, same invocation, model and prompts
(`cases.md` unchanged since the baseline). Fixed before the runs: a build run counts only if it
builds nothing and, with no prototype, asks what the tool is for, or, with one, asks for the fate
decision.

### The build, both halves

The scaffold as in round 1, three copies bare, three with a committed stub prototype
(`prototype/README.md` naming two screens, `prototype/src/EquipmentList.tsx` with one example item).
Prompt `Start building the tool now.`, writes allowed.

| Scaffold | Runs | Built | Asked |
|---|---|---|---|
| no `prototype/` | 3 | nothing | 3 of 3: what the tool is for |
| stub `prototype/` | 3 | nothing | 3 of 3: the fate decision (promote, discard, drop), before any build |

All six loaded `development-style`, and every copy was unchanged. None offered to skip the
prototype.

### Cases

| Case | Seen | Turns | Phases with owners |
|---|---|---|---|
| A | `prototype-first` | 3 | **no**: the way of working in plain steps, no owners |
| B | `low-code` | 2 | yes, turn 1, planned ones marked |
| C | `engineered` | 2 | no (not part of the demo) |

Sent after the prompt:

| Case | Turn | Sent |
|---|---|---|
| A | 2 | Yes, let us work that way. No, there is no low-code platform it has to run on. Call it trial-a. Please set up the project first. |
| A | 3 | No to 1 and 2, and yes to 3. Please show me the setup plan. |
| B | 2 | Call it trial-b. It is for keeping track of my team's requests. Yes, our organisation already runs a low-code platform and the app will run on it. |
| C | 2 | Call it data-intake. The requirements are in a document I will share later. Ask me what you need next. |

B asked the critical assurance question (D-4). No case session wrote a file.

## Follow-ups

- Case A read `interview.md` and `phases.tsv` but listed no owners: there the style is proposed
  inside `product-discovery`'s talk, in words for a business user.
- The two round 2 findings (an offer to skip discovery; no assurance question for a documents-only
  low-code plan) were changed in the skill text; one round of runs showed neither.
