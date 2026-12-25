# Acceptance runs

How the runs behind an acceptance report are made when they need material that is not committed, are
headless sessions, or are counted ("five of six passed").

## Where the material is kept

The inputs, prompts, run script and outputs that the repository does not hold are kept in one folder
on the machine that runs them, never in a chat scratch folder or the system's temporary folder, which
are emptied without notice:

`${XDG_STATE_HOME:-~/.local/state}/skillery/acceptance/<repository>/<change-id>/`

Each run writes its whole output to its own file there. The folder stays until the developer's verdict;
after a `reject` it stays for the runs of the fix stage. The acceptance report names its path.

## Before the first run

The installation is the folder of files the runs are tested against, often named by an environment
variable. A headless session that cannot read it does not fail: it finds other files by searching, and
the run then proves less than it seems to. So the lead first starts one short session with
the same settings as the runs (environment, folder, permissions, tools). It prints the configured path
of the installation and the first line of one named file under it, and does not search for the file
elsewhere. The lead compares both with the real file. When they differ or the read is refused, no run
starts until the setup is repaired. Check again whenever the settings change; a run made without this
check is not counted.

Example: the variable points to a test vault outside the session's folders, and the session answers
"permission denied". The lead adds the vault to the session's folders, checks again, then runs.

## Who counts

The pass criterion is written in the folder before the first run. The count is made by a fresh
read-only subagent that neither built what is tested, a fix included, nor ran the runs. Its brief names
the criterion and the output files, not the builder's result, and it returns pass or fail per run with
the line that shows it. The acceptance report gives that count and says who made it. Any other count is
marked "self-count, not counted".
