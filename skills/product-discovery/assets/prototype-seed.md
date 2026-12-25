# Prototype seed: <change id>

> Before shaping: if this seed and its rows are not merged, say first that they are merged first,
> in a pull request with no `proposal.md`. Shaping starts after the merge.

Medium: <static|react>

## Approved story

<the story, or its path: `inputs/seeds/story.md`>

## Needs heard

<!-- Driver ids, one line each; with no `architecture/` folder, the needs in words. Write "none"
     if the story stated none. -->

<`DR-` ids or words>

## Screens

<!-- With no `architecture/` folder: head this list "no records at this tier" and give each
     screen's name and its use case in words. -->

| Screen (`SC-` id) | What it shows and lets the user do | Use case ids |
|---|---|---|

## UX decisions

<!-- With no `architecture/` folder: head this list "no records at this tier" and give each
     decision in a sentence. -->

<`ADR-` ids, each with one line>

## Domain interfaces

<!-- The contract a backend must serve; for a static mock, written from what each screen reads
     and changes. -->

| Domain | Operation | Parameters | Returns |
|---|---|---|---|

## Model classes and example instances

<classes and instance files used; the model is the home of their patterns and value bounds>

<!-- Required when this discovery drafted the model or drafted onto it, also in an earlier session
     before a resume. When it did neither (an imported model), write "Model not drafted here". -->

Model reviewed by <technical owner> · <date>

## Fields the model lacks, sent to the fit test

<!-- Write "none" if there is none. Every field listed is sent to the fit test of
     `living-specification`, run at intake. -->

| Field | Screen | What the user said |
|---|---|---|

## Prototype commit

<!-- The pushed tag keeps the commit when the pull request is merged by squash. -->

<commit hash>, tag `prototype/<change id>`

## Fate decision

- Outcome: promote
- Decision id: <`DEC-` id>
- Content approved by: <business user> · <date>
- Promotion approved by: <technical owner> · <date>
- Kept part of `prototype/`: <paths, or "none">

## Approval

<user's name> · <date>
