## MODIFIED Requirements

### Requirement: Generated roadmap pages merge without conflict
A merge that touches `docs/development/roadmap.html` on both sides SHALL take the generator's output on
the merged inputs. A merge driver that `make worktree-setup` installs SHALL keep the current side so the
merge raises no conflict, and the hooks it installs SHALL put the regenerated page into the merge commit
once every input is merged: `post-merge` for a merge `git merge` completes, `pre-commit` for a merge
concluded by `git commit`, and `pre-merge-commit` to stop a merge whose generator fails. When the driver
or the hooks are not installed, or the generator fails, the merge SHALL leave a normal conflict or stop
before the commit.

#### Scenario: Two EPICs change the roadmap
- **WHEN** two branches each change a change folder and regenerate the roadmap, and one is merged
  into the other
- **THEN** the merge completes without a conflict and the page equals the generator's output

#### Scenario: The generator fails
- **WHEN** the generator exits non-zero while the merge commit is being prepared
- **THEN** the merge commit is not made and the output names the generator's error

#### Scenario: The driver is not installed
- **WHEN** two branches change the roadmap page and `make worktree-setup` was never run
- **THEN** the merge leaves a normal conflict on the page
