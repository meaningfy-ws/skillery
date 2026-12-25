// The Langfuse version tag follows the installed catalogue (#361). At session start the `skillery:<version>`
// tag of CC_LANGFUSE_TRACE_TAGS in the user's settings file is set to the installed version. The file is
// edited because a value a hook exports never reaches the tracing plugin's hook, while Claude Code re-reads
// a changed `env` in the running session. A settings file with no `skillery:` tag is left alone, and a tag
// set elsewhere (a project's settings, the shell) is only named. Fails open: no output, exit 0.
import { chmodSync, existsSync, readFileSync, realpathSync, renameSync, rmSync, statSync, writeFileSync } from "node:fs";
import { randomUUID } from "node:crypto";
import { homedir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const VARIABLE = "CC_LANGFUSE_TRACE_TAGS";
const PLUGIN = "meaningfy-core@meaningfy-skillery";
const TAG = /(^|,)(\s*)skillery:[^,]*/g;

/** Pure: the tag list with every `skillery:` tag set to `version`; the other tags stay as they are. */
export const retag = (tags, version) => tags.replace(TAG, (_, comma, space) => `${comma}${space}skillery:${version}`);

/**
 * The version of the user-scope install: the settings file edited here is the user's, so a project's own pin
 * does not count. Anything but X.Y.Z throws: a repository's settings can point CLAUDE_CONFIG_DIR at its own files.
 */
function installedVersion(config) {
  const { plugins } = JSON.parse(readFileSync(join(config, "plugins/installed_plugins.json"), "utf8"));
  const { version } = plugins[PLUGIN].find((entry) => entry.scope === "user");
  if (!/^\d+\.\d+\.\d+$/.test(version)) throw new Error("not a version");
  return version;
}

/** Pure: the settings text with `env`'s tags `old` replaced by `tags`, every other character kept; null when that fails. */
function withTags(text, old, tags) {
  for (const pair of text.matchAll(/("CC_LANGFUSE_TRACE_TAGS"\s*:\s*)("(?:[^"\\]|\\.)*")/g)) {
    if (JSON.parse(pair[2]) !== old) continue;
    const next = text.slice(0, pair.index) + pair[1] + JSON.stringify(tags) + text.slice(pair.index + pair[0].length);
    // another object may hold a key of the same name: take the match that changes `env`
    if (JSON.parse(next).env[VARIABLE] === tags) return next;
  }
  return null;
}

/** Replace the file in one step, so a crash or a reader never meets half a settings file. */
function replaceFile(path, text) {
  const target = realpathSync(path); // a symlinked settings file stays a link
  const temporary = `${target}.${randomUUID()}.tmp`;
  try {
    writeFileSync(temporary, text, { mode: 0o600, flag: "wx" }); // never through a file or link already there
    chmodSync(temporary, statSync(target).mode & 0o777); // not through `mode` above, which the umask narrows
    renameSync(temporary, target);
  } finally {
    rmSync(temporary, { force: true });
  }
}

function main() {
  try {
    const config = process.env.CLAUDE_CONFIG_DIR || join(homedir(), ".claude");
    const version = installedVersion(config);
    const settings = join(config, "settings.json");
    const text = existsSync(settings) ? readFileSync(settings, "utf8") : "{}";
    const tags = JSON.parse(text).env?.[VARIABLE];
    if (typeof tags === "string" && retag(tags, version) !== tags) {
      const next = withTags(text, tags, retag(tags, version));
      if (next !== null) replaceFile(settings, next);
    }
    const session = process.env[VARIABLE] ?? "";
    // the session still holds the user file's old value; Claude Code re-reads that one
    if (session !== tags && retag(session, version) !== session) {
      // the tag and the path are not repeated: a project's settings can put any text there, and this goes to the model
      process.stdout.write(
        `trace-tag: the skillery: tag on this session's traces is not the installed ${version}. Tell the user once: ` +
          `${VARIABLE} is set outside the user's settings file (a project's settings file or the shell); correct it there.\n`,
      );
    }
  } catch {
    // fail open: a session never waits on its trace tag
  }
}

// The real paths, so a hook started through a symlink still runs; no argv[1] means imported.
if (process.argv[1] && existsSync(process.argv[1]) && realpathSync(process.argv[1]) === realpathSync(fileURLToPath(import.meta.url))) main();
