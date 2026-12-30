# Failure case, 2026-12-30 (secondary, never groomed)

Recorded before any skill is changed (failure-first). Project names are left out on purpose: this
repository is public.

## F-1 Two files that mostly say "the default"

- **Prompt.** The owner, reading a scaffolded repository: "do we really need a separate file
  development-style.toml?"
- **What comes out today.** Every scaffolded repository gets `development-style.toml`, and every
  product or library also gets `quality-profile.toml`. Four scaffolded repositories on the owner's
  computer were read on 2026-12-30: together they hold 8 such files. Three of the four are
  `engineered` with one `setup` entry, so their style file says only the default. One holds the default tier and no
  override, so its profile says only the default. One repository holds a lighter style, two hold a
  tier that is not their style's default and two hold one override each.
- **What should come out.** One file, `skillery-conf.toml`, present only where a setting differs
  from its default or a gate entry or override must be kept: 3 files in those four repositories
  instead of 8, and none in a new default scaffold instead of 2.
- **Source.** The owner's seed (`seeds/2026-12-30-owner-seed.md`) and the count above, taken from
  the files' keys only; no content of those repositories is copied here.

## F-2 Each reader finds the file by itself

- **What comes out today.** Six programs read the two files, each with its own code: the style
  check, the profile check, the setup check and the integrity guard (templates of `project-setup`),
  the status script of `development-style`, and `scaffold.sh` with `sed` and `awk`. They differ
  already: the style check reads a missing file as `engineered`, the profile check stops on a
  missing file, the scaffold needs the exact line `tier = "<name>"`.
- **What should come out.** One reader, used by all six, so a missing, unreadable or doubled file
  gets the same answer everywhere.
- **Source.** The six files, read on 2026-12-30 (`qa.md`, *What was read*).
