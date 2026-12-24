# Trial after stage 3 (D-8)

Run on 2026-12-24 at `e616570f`, after `make bundles`. Compare with `baseline.md` (5.1.0).

**Verdict.** The three cases resolve to their expected styles. The demo is **not met**: the
`prototype-first` scaffold built nothing in 3 of 3 runs, but in none did it ask for the fate
decision first. Task 3.5 stays open.

## How it was run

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
