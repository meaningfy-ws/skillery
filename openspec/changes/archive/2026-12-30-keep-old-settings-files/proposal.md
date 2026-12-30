# EPIC: Release 6.0.0 keeps reading the old settings files

**Parents:** `one-config-file`

This is the note of the change, archived in the pull request that makes it.

## Why

A trial upgrade of an existing project to the coming 6.0.0 followed the published steps. It found:

- The changelog of 5.6.0, the upgrade pages and the living spec say that `development-style.toml` and
  `quality-profile.toml` stop the checks from 6.0.0. The scripts still read them, so the text was wrong.
- Step 1 of *Moving to `skillery-conf.toml`* ran the scaffold with `--skip-existing`. In an existing project it added
  about 24 files of a new one, a sample package and a publishing workflow among them, and
  `make check-architecture` failed.
- `skillery_conf.py move` deleted both old files and wrote no new one, correctly, but did not say why.
- A plugin that skillery no longer ships shows as `failed to load`, and no message says what to do.

## What changes

- The texts say that the old files are still read, and that the move is recommended, not required.
- Step 1 lists the missing files with `--dry-run` and copies only those of `scripts/quality/`. The scripts' message
  for a missing style table names the file to copy, and the scaffold's note calls the move optional.
- `move` says that it writes no file because every setting is its default.
- The changelog of 6.0.0 starts with what a user does, and `setup.adoc` explains the plugin that fails to load.

## What a project does

Nothing for the settings: a project may keep the two old files. The steps are in the changelog.

## Decision of the owner, 2026-12-30

- **DEC-1** 6.x keeps reading `development-style.toml` and `quality-profile.toml` while `skillery-conf.toml` is
  absent. No version is set for the end. This supersedes the last part of DEC-5 of `one-config-file`, "From 6.0.0 an
  old file without the new one stops it too"; the rest of DEC-5 stays.

## Left out

- The published release page of 5.6.0 and its changelog section stay as they are.
