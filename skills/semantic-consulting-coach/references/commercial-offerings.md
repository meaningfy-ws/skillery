# Reading a package document

How a skill gets a commercial fact (a stage, a price, a term, a perk). Facts come only from the
package document the user names, never from a skill's own text and never from memory. The shape of
the document is [`offering-template.md`](../assets/offering-template.md); the general rules it is
read against are [`engagement-lifecycle.md`](engagement-lifecycle.md). Read-only: nothing is stored.

## The seven steps

1. **Context.** Take from the user whom the work addresses and what is sold. Missing: ask once.
   Never choose the package.
2. **Location.** Use the place the user or the session names. Unknown: ask where offerings live,
   or for the document itself.
3. **Read.** Through the connector the session has (Drive, Confluence, a path in an offerings
   repository) or the pasted text. No connector and no paste: say so and stop.
4. **Match.** The named package only. Two candidates: list them and ask.
5. **Check.** Compare the document with the template's fields. Name every field it lacks, as the
   template names it, and ask for those the work needs (a proposal needs price, what is included
   and terms). A status other than active: say so and ask.
6. **Apply.** General rules first, then the package's facts. A package fact that contradicts a
   general rule (a free deliverable outside presale, a discount): stop and ask the owner. Neither
   wins silently.
7. **Cite.** Every commercial fact in the output names its source: the package document (its name
   and review date) or "general rule".

## When it goes wrong

| What you meet | Do | Never |
|---|---|---|
| A field is missing | name it and ask | fill it, or estimate a price |
| The price is missing | say so before any draft | call `estimation` for a price |
| Two documents match | list both and ask | pick by sector or recency |
| The package is retired or draft | say so and ask | use it as if active |
| An external skill suggests a discount | the document's price stands; the owner decides | apply it |
| A bespoke offer, no package | the owner prices it; mark the output "no package" | invent a package |
| An old catalogue holds a price range | the document wins; raise a card | use the range |

`estimation` informs effort where the package's own pricing basis needs it. Its number never
replaces the document's price.

## Citing

One short source per fact, at the fact: "price (source: <package document>, reviewed <date>)".
A fact with no source is removed or turned into a question.

## Examples (shape only)

- Terms missing: "Terms: missing from <package>, reviewed <date>". Stages and price are cited from
  the document.
- Price missing: "Price: missing from <package>; I need it before the proposal." No draft.
- Contradiction: "<package> offers <stage> free of charge; the general rule makes presale the only
  free stage. Which holds?" Nothing is written.
