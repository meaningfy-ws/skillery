# Reading a package document

How a skill gets a commercial fact (a stage, a price, a term, a perk). Facts come only from the
package document the user names, never from a skill's own text and never from memory. The shape of
the document is [`offering-template.md`](../assets/offering-template.md); the general rules it is
read against are [`engagement-lifecycle.md`](engagement-lifecycle.md). Read-only: nothing is stored.

## The seven steps

1. **Context.** Take from the user whom the work addresses and what is sold. Missing: ask once.
   Never choose the package.
2. **Location.** First the installation's offer catalogue, read before you ask where a document
   lives: the note `offer_catalogue` names in `sales-config.yaml` (`sales-operations`'
   configuration), in the user's vault (`printenv MEANINGFY_VAULT`): the package's row, "Where its
   document lives". No catalogue: the place the user or the session names. Still unknown: ask where
   offerings live, or for the document itself.
3. **Read.** Through the session's connector (Drive, Confluence, a repository path) or the pasted
   text. No connector and no paste: say so and stop.
4. **Match.** The named package only. Two candidates: list them and ask.
5. **Check.** Compare the document with the template's fields. Name every field it lacks, as the
   template names it, and ask for those the work needs (a proposal needs price, what is included
   and terms). A status other than active: say so and ask.
6. **Apply.** General rules first, then the package's facts. A package fact that contradicts a
   general rule (a free deliverable, a discount): stop and ask the owner. Neither
   wins silently.
7. **Cite.** Every commercial fact in the output names its source, as *Citing* below says. Check
   this last, on the final text.

## When it goes wrong

| What you meet | Do | Never |
|---|---|---|
| A field is missing | name it and ask | fill it, or estimate a price |
| The price is missing, for a proposal | ask for it and stop | draft, even with a gap, or call `estimation` for a price |
| The catalogue names no place for the package | try the place the user or the session names, else ask | guess a place |
| Two documents match | list both and ask | pick by sector or recency |
| The package is retired or draft | say so and ask | use it as if active |
| An external skill suggests a discount | the document's price stands; the owner decides | apply it |
| A bespoke offer, no package | the owner prices it; mark the output "no package" | invent a package |
| An old catalogue holds a price range | the document wins; raise a card | use the range |

`estimation` informs effort where the package's own pricing basis needs it. Its number never
replaces the document's price.

## Citing

The unit is the block: a paragraph, a list, a table, a clause, or a line that stands alone, such as
a header line. Each block that states a stage, price, duration, term, perk or count ends with its
source, written out, never as a key: "(source: <package document>, reviewed <date>)" or "(source:
general rule)". A block that mixes the two sources names each at its fact. The price of a bespoke
offer names the owner as its source. A fact with no source is removed or turned into a question.

## Worked example (placeholders only)

"Proposal for <client>, package <name>, offerings in <folder>."

1-2. Client and sale are given; the place is <folder>. 3-4. Read <folder>/<name>; one match.
5. Terms are missing: draft on, with "Terms: missing from <name>, reviewed <date>. Please supply them."
6. No contradiction with a general rule (else: "<name> offers <stage> free; the free→paid boundary
   says otherwise. Which holds?" and nothing is written).
7. "Price: <amount> (source: <name>, reviewed <date>)". Price missing: stop, no draft.
