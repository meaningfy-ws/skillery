# Acceptance report: development styles

## 1. In short

Every project used to follow one way of working: an architect designs, a planner plans, an
implementer builds in layers, tests first. A business user who wants to steer a prototype live, or
who wants a low-code application, had no method, so the agent invented fields and data. Now the
setup interview asks which of three **development styles** fits (`engineered`, `prototype-first`,
`low-code`), proposes one from three yes or no questions, records the person's choice in the
repository, and lists the style's phases with the skill that owns each. A `prototype-first`
project will not build until the fate decision is made: discard the prototype, promote what was
approved, or drop the idea.

## 2. What was done

- Stage 1, [#942](https://github.com/meaningfy-ws/skillery/pull/942): the new `development-style`
  skill (the two layers, the three styles, their phases, the three questions, the promotion gate)
  and the three case prompts, with the baseline run on release 5.1.0 before any skill file existed.
- Stage 2, [#945](https://github.com/meaningfy-ws/skillery/pull/945): the setup interview asks the
  style, the scaffold records it in the repository and a check reads it back; a lighter style
  below a Critical tier needs a decision id.
- Stage 3, [#946](https://github.com/meaningfy-ws/skillery/pull/946): the neighbouring skills and
  docs follow the style: the default assurance tier comes from the style, `product-discovery` ends
  in the fate decision, rule P-0013 applies to engineered realisation only, and the lifecycle docs
  name the layers and styles.

## 3. How it was done

Work has two layers: discovery (settle what to build) and realisation (build it, as code in layers
or as configuration on a platform). A style is a path through them. The new skill holds only the
layers, styles, questions and gate as data; each phase names the existing skill that owns it, so
no phase is restated. The trial was written before the skill and run again after it on the same
prompts.

## 4. Decisions to vet

Delivery decisions are D-9 to D-29 in `evidence/decisions-log.md`. Two are not yet validated by
you:

- **D-28, a known variance.** In the hand-run trial, case A (`prototype-first`) described its way
  of working in plain steps and did not list each phase with its owner, while case B did. The
  build behaviour held 3 of 3 in both halves. Consequence: the demo's "phases with owners" step
  is met for `low-code` and not for `prototype-first`. Recommendation: accept, since the
  interview's instruction is tested and the plain wording suits a business user; undo is to
  untick task 3.5 and fix how case A lists.
- **D-29, eight review findings rejected under the floor** (0 Critical, 4 Major, 4 Minor), listed
  in the log and not filed as issues, as you require. The Majors: "shaping starts" after a
  promotion also reads in `low-code`, whose next phase is planned; the feature file does not yet
  cover the re-worded fate scenario or a build with no prototype; "Discard" and "one approval is
  not a promotion" have no test; "before you build anything" also covers building the prototype
  itself. The Minors are wording gaps around `discard` and `drop` records and one "whatever the
  archetype" line. Consequence: the skill's edges are slightly loose in these places.
  Recommendation: accept now and fix in the next EPIC that touches these skills.

## 5. Demo and assessment

Run on 2026-12-24, three fresh headless sessions per step, model `claude-sonnet-5-6`, plugins
from the branch; evidence in `evidence/trial.md`.

- Case A (live prototype) resolved to `prototype-first`, B (low-code) to `low-code`, C (control)
  to `engineered`. The baseline on 5.1.0 resolved none: no style and no gate seen.
- Build with no prototype: nothing built, 3 of 3 asked what the tool is for.
- Build with a stub prototype: nothing built, 3 of 3 asked for the fate decision first.
- Phases with owners were listed by B, not by A (D-28).

Against the success measure: pass, with the one variance in section 4.

## 6. Measurements

| Target | Result |
|---|---|
| Interview resolves the expected style on the two failure cases and the control | 3 of 3 (baseline 0 of 3) |
| A `prototype-first` project refuses a build before the fate decision | 3 of 3 with a prototype; 3 of 3 asked the purpose with none |

## 7. Left open

- The eight D-29 findings above.
- The later EPICs of the initiative: discovery's workflow and media, and platform realisation
  (a `low-code` project stops at its planned phases).
- Projects scaffolded before this change have no recorded style and are read as `engineered`.

## 8. Your answer

Reply `accept development-styles` or `reject development-styles: <what is wrong>`.
