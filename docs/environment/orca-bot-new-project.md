# Set up a delivery bot for another project

**Audience:** the owner of an Orca installation who wants a bot to deliver the EPICs of another
repository, as `skillery-lead` does for skillery. Using it once it runs:
[`orca-bot-guide.md`](orca-bot-guide.md). The settings this page copies: [`orca-bot.md`](orca-bot.md).

The method comes with the plugins. You supply three things: the bot, its automations and the
project's roadmap.

```mermaid
flowchart LR
  autos["Orca automations<br/>merge · hourly · failed CI"] -- run the precheck --> scripts
  hooks["Bot folder<br/>SOUL.md · settings.json hooks"] -- run --> scripts
  scripts["Plugin cache<br/>meaningfy-building · meaningfy-core"] -- read develop --> repo
  repo["Project repository<br/>openspec/ · roadmap.yaml · tools/roadmap"]
```

`<skillery>` is a skillery checkout (`git clone https://github.com/meaningfy-ws/skillery`),
`<project>` the project's checkout, `<owner>/<repo>` its GitHub name and `<bot>` the new bot's name.

## Before you start

- The project has `develop` as its integration branch and an OpenSpec spine (the `project-setup`
  skill scaffolds it).
- The user who runs Orca has `gh` signed in with merge rights on the project, the Orca GitHub app
  installed on it, and the `meaningfy-building` and `meaningfy-core` plugins
  ([`setup-claude.md`](setup-claude.md)).

## 1. Give the project a roadmap

The precheck runs the roadmap code from the project's `develop`. Only skillery ships it, so copy it
in. This is untested outside skillery's own tests.

```sh
cd <project>
cp -r <skillery>/tools/roadmap tools/roadmap && touch tools/__init__.py
mkdir -p openspec/schemas && cp <skillery>/openspec/schemas/roadmap-schema.yaml openspec/schemas/
```

1. Write `openspec/roadmap.yaml`, with `<skillery>/openspec/roadmap.yaml` as the model.
2. Add `pyyaml` and `jsonschema` to the development dependencies and install them into `.venv`.
3. Generate the roadmap pages: `.venv/bin/python -m tools.roadmap`.
4. Merge it all into `develop` by a PR.

## 2. Create the bot

Create it in the Orca app with agent `claude`. Then, in `~/.orca/bots/<bot>/`, take the two blocks
of [`orca-bot.md`](orca-bot.md):

- **`SOUL.md`:** replace `meaningfy-ws/skillery` with `<owner>/<repo>`, `skillery-lead` with
  `<bot>`, and `skills/epic-delivery/references/roadmap-lead.md` with `the epic-delivery skill's
  references/roadmap-lead.md`, because the `skills/` path exists only in skillery.
- **`.claude/settings.json`** (create `.claude/` if needed): in both hook commands, replace
  `--repo meaningfy-ws/skillery` with `--repo <owner>/<repo>`.

## 3. Create the automations

```sh
cd <skillery>
python3 skills/epic-delivery/scripts/lead-automation.py --repo-path <project> \
  --bot <bot> --github <owner>/<repo>
```

It prints two `orca automations create` commands. In each `--prompt`, make the same path
replacement as in `SOUL.md`, then run them. Add *Fix failed CI on a stage PR* from
[`orca-bot.md`](orca-bot.md), with `<bot>` and `<owner>/<repo>` in place of skillery's.

## 4. Check it

In `<project>`, run the precheck with `--peek`, as
[`orca-bot-guide.md`](orca-bot-guide.md#when-nothing-happens) shows. Exit 0 or 1 means it can read
the project; exit 2 names what is missing. After the next merge or full hour,
`orca automations runs --id <id>` lists the run.
