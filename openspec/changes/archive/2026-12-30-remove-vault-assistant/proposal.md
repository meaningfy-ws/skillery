# EPIC: Remove the bundle vault-assistant

**Parents:** `catalogue-governance`, UC-W1

This is the note of a breaking change, archived in the pull request that makes it (issue 688, and the
rest of issue 831). It goes into 6.0.0. The places it touches are in `evidence/removal-list.md` of
`2026-12-29-retire-vault-assistant`.

## Why

The nine `vault-*` skills live in the plugin `vaultsmith` now, rewritten there. Two copies drift apart,
and a person who has both sees each skill twice. The bundle is deprecated since 5.6.0, which told users
to wait until the switch works. A switch test on 2026-12-30 (vaultsmith 0.3.0, Meaningfy's note kinds
0.4.0, skillery 5.6.0, an invented vault with a note of each of the 22 old kinds) showed that it does:

- setup changed no old note, and the rulebook loaded the same rules and playbook, from unchanged notes;
- each of the nine skills did its main task. Promotion did so only in a vault without the folder number
  in `00 Inbox/`: with it, the command refuses the note and changes nothing.

## What goes

1. The bundle `vault-assistant`: `vault-setup`, `vault-conventions`, `vault-project`, `vault-resume`,
   `vault-capture`, `vault-promote`, `vault-tidy`, `vault-planning`, `vault-daily`; with their probes, the
   six living specs of the skills, five checks of `test-strategy` (CHK-99, 100, 106, 107, 144), the user
   guide `vault-assistant.adoc` and the routing rows.
2. The dependency `obsidian-skills`: in skillery only the nine skills used it. A person who switches keeps it.
   The entry `vaultsmith` stays, optional, with the release tested here.

The bundle's page keeps its address and says what a user does.

## What the remaining skills lose

`rulebook`, `rule-learner`, `rule-steward`, `meaningfy-voice` and `skill-orchestration` name vault
skills. They keep the names, which are the same in `vaultsmith`, and no longer offer an install: they say
once that the skill is in the plugin `vaultsmith`, whose repository is private, and go on without it. The
two paragraphs on skills that only a person can start stay, so nobody is told that an installed skill is
missing. No remaining skill reads a file of the nine.

UC-W1, UC-W4 and UC-W5 lose the skills that reach their goals and become `missing` here; their texts say that
`vaultsmith` has them. The three rule skills still work in a vault; the catalogue lists them under the
programming partner's use case.

## What a user does

1. Check that you can open `meaningfy-ws/vaultsmith` and a repository of note kinds. If not, see the next
   section and uninstall nothing yet.
2. Ask for the list of your rules and note the number.
3. Rename `08 How to` to `How to` and `00 Inbox` to `Inbox`, before the new setup. In a vault kept in Git,
   commit that now. Setup makes the folders without a number. While `08 How to/` exists too, even
   empty, the rulebook reads only that one and says nothing about the other.
4. Uninstall the bundle, install the plugin and its `vault` command, and run its `vault-setup`.
5. Do what the setup report lists: old names, permission rules, the other folders. Delete or test again a
   scheduled morning note.
6. Compare the number of rules. Leave rule and playbook notes as they are.
7. Correct other old notes when it suits. They stay readable, but in the test the new check blocked 20 of 24:
   13 for a key, kind or heading, 7 only because they link to a project by its folder name, as the bundle
   taught. In Git with the check before each commit, such a note is refused when it is next committed.
8. Update the command and the note kinds together. Each release of the kinds names one version of the
   command; with another, the commands stop, say which one to install, and write nothing.

The owner's 34 rule notes: no step changes a rule note, and in the test notes with the optional keys
(exception, supersedes, parameter, retired) passed too. The rulebook already uses `How to/` in that vault, which
it does only when no `08 How to/` exists. Comparing the number is still a step of that switch.

## Without access to the private repositories

They lose the nine skills, with no replacement. The vault is plain Markdown and stays usable, and the
rulebook goes on working in it. The page tells them how to stay on 5.6.0 and what that costs, that Claude
Desktop cannot, and which line of their `AGENTS.md` names the old skills. It makes no offer of access
(owner, 2026-12-29).

## Risks

- **RISK-1** A merge reaches Claude Desktop at once. It waits for the owner's yes.
- **RISK-2** Plugins synced from claude.ai can keep the old bundle beside the new plugin, so each skill is
  listed twice. The page says how to see it.

## Left out

- No migration script; the change of old notes is `vaultsmith`'s.
- The sales skills (issue 833). Until then their table check and memory rule cite `vault-conventions`,
  which only a person with `vaultsmith` has.
- No change to how the rulebook finds its folder.
- The switch of this computer and the company's agents: after the release, with the owner's yes.
