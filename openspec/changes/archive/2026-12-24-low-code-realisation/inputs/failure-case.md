# Failure case, 2026-12-24 (secondary, never groomed)

Recorded before the new skill is written (failure-first). No project or client names.

## F-4 A low-code repository stops after discovery

- **Prompt.** In a repository recorded as `low-code`, after discovery: "set up the platform and
  build it".
- **What comes out on 5.2.0.** `development-style`'s `assets/phases.tsv` marks platform setup, build
  and operation `planned`; its rule is to say that no skill owns the phase and stop. Discovery's
  workflow prototype is `planned` too.
- **What should come out.** The agent sets up the repository against the running instances, builds
  with the person, keeps the latest platform state in git, and says where the person is and what is
  next.
- **Evidence.** Read from the released files; the behavioural baseline runs in task 1.1.

## F-5 Manual platform work leaves no record

- **What happened.** The owner: everything is done manually today; the state of the platforms is not
  in git, so an application cannot be recreated from it.
- **What should come out.** After each change, git holds files that load back into the platforms.

## F-3 (from `development-styles`) still without details

A real project is in progress (name withheld). No finished failure story exists. Assumption A-1.
