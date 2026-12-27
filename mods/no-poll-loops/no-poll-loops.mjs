// Denies a Bash command that polls with a sleep loop (lean-delivery D-5). Dependency-free; the Claude
// Code command hook (CLI below) calls `check`.
import { readFileSync, realpathSync } from "node:fs";
import { fileURLToPath } from "node:url";

const LOOP = "Sleep loops are denied, in any form. ";
const JOB =
  "Run a command that fits the tool's timeout in the foreground; run a longer one once in the background, " +
  "then do other work or end your turn: its notice wakes you, so nothing has to wait for it.";

export const MESSAGE = LOOP + JOB;
export const TAIL_MESSAGE = `A wait built from tail is denied. ${JOB}`;
export const GITHUB_MESSAGE =
  `${LOOP}For GitHub run one blocking command, in the foreground if it fits the tool's timeout, else in the background: ` +
  "`gh pr checks <n> --watch` for a pull request, `gh run watch <id> --exit-status` for a run. Just after a push no check " +
  "may be reported yet: `gh pr checks <n> --watch || { sleep 20; gh pr checks <n> --watch; }`.";
export const SERVER_MESSAGE =
  `${LOOP}For a server that is starting run one blocking command in the foreground. For an HTTP server: ` +
  "`curl -sf -o /dev/null --max-time 5 --retry 30 --retry-delay 1 --retry-all-errors <url>`. For a database or another port: " +
  "give the container a healthcheck in its compose file (Postgres: `pg_isready -h 127.0.0.1`), then `docker compose up -d --wait`.";

// What a denied loop waits for, read from its own text; anything else is a job.
const GITHUB_WAIT = /\bgh( -\S+( [^-\s]\S*)?)* (pr|run|api|workflow|release|issue|repo)\b/;
const SERVER_WAIT = /(?<![\w.-])(curl|wget|nc|pg_isready)(?![\w.-])|\/dev\/tcp\/|\bdocker (exec|inspect|ps)\b/;
const loopMessage = (text) => (GITHUB_WAIT.test(text) ? GITHUB_MESSAGE : SERVER_WAIT.test(text) ? SERVER_MESSAGE : MESSAGE);

// shortcut: input beyond 64 KB is allowed unchecked; raise it only if a real command is that long.
const MAX_INPUT = 64 * 1024;
// shortcut: a heredoc ends at the first line equal to its word once trimmed; `<<` inside a quoted
// string is read as a heredoc. Both only matter for adversarial input.
const SEPARATORS = new Set([";", "&", "|", "(", ")", "`"]);
const QUOTED = "\0"; // stands for quoted text, so a quoted word is never a command name
const SKIPPED = new Set(["then", "else", "elif", "if", "{", "!", "time", "exec", "command", "nohup"]);
const LOOP_OPENERS = new Set(["while", "until", "for"]);
const SHELLS = new Set(["bash", "sh", "zsh"]);
// ponytail: a `-c` script is checked as a command of its own up to 4 nested levels; deeper is allowed unchecked.
const MAX_NESTING = 4;

/** Split a command into simple commands (arrays of words), dropping quoted text, heredoc bodies
 * and comments. One pass over the characters, so the cost is linear. Each command also carries
 * `raw`, the same words with their quotes removed, for the `-c` argument of a shell. */
function tokenise(src) {
  const commands = [];
  let words = [];
  let raws = [];
  let word = "";
  let raw = "";
  const heredocs = [];
  const endWord = () => {
    if (word) {
      words.push(word);
      raws.push(raw);
    }
    word = "";
    raw = "";
  };
  const endCommand = (piped = false) => {
    endWord();
    if (words.length) commands.push(Object.assign(words, { raw: raws, piped }));
    words = [];
    raws = [];
  };
  let i = 0;
  while (i < src.length) {
    const c = src[i];
    if (c === "'" || c === '"') {
      const start = ++i;
      while (i < src.length && src[i] !== c) i += c === '"' && src[i] === "\\" ? 2 : 1;
      const inner = src.slice(start, i);
      raw += c === '"' ? inner.replace(/\\(["\\$`])/g, "$1") : inner;
      i++;
      word += QUOTED;
    } else if (c === "\\") {
      i += 2;
      if (src[i - 1] !== "\n") {
        word += QUOTED;
        raw += src[i - 1] ?? "";
      }
    } else if (c === "#" && !word) {
      const eol = src.indexOf("\n", i);
      i = eol < 0 ? src.length : eol;
    } else if (c === "<" && src[i + 1] === "<" && src[i + 2] !== "<") {
      const m = /^<<(-?)[ \t]*(['"]?)([^\s;&|()<>'"]+)\2/.exec(src.slice(i, i + 200));
      if (m) {
        heredocs.push(m[3]);
        i += m[0].length;
      } else i += 2;
    } else if (c === "\n") {
      endCommand();
      i++;
      for (const terminator of heredocs.splice(0)) {
        while (i < src.length) {
          const eol = src.indexOf("\n", i);
          const line = src.slice(i, eol < 0 ? src.length : eol).trim();
          i = eol < 0 ? src.length : eol + 1;
          if (line === terminator) break;
        }
      }
    } else if (c === "|" && src[i + 1] !== "|") {
      endCommand(true); // `|` or `|&`: this command is piped into the next
      i += src[i + 1] === "&" ? 2 : 1;
    } else if (c === "|" && src[i + 1] === "|") {
      endCommand();
      i += 2;
    } else if (SEPARATORS.has(c)) {
      endCommand();
      i++;
    } else if (c === " " || c === "\t" || c === "\r") {
      endWord();
      i++;
    } else {
      word += c;
      raw += c;
      i++;
    }
  }
  endCommand();
  return commands;
}

/** True when `watch`'s own options (before its first non-option word) set an interval. */
function watchHasInterval(args) {
  for (const arg of args) {
    if (!arg.startsWith("-") || arg === "--") return false;
    if (arg === "--interval" || arg.startsWith("--interval=")) return true;
    if (/^-[A-Za-z]*n/.test(arg)) return true;
  }
  return false;
}

/** The script of `bash -c`, `sh -c`, `zsh -c` (also `-lc`), unquoted, from the words after the shell; else null. */
function shellScript(words, from) {
  for (let j = from; words[j]?.startsWith("-") || words[j]?.startsWith("+"); j++) {
    if (/^[-+][oO]$|^--(rcfile|init-file)$/.test(words[j])) j++; // option with its own argument word
    else if (/^-[A-Za-z]*c[A-Za-z]*$/.test(words[j])) return words.raw[words[j + 1] === "--" ? j + 2 : j + 1] ?? null;
  }
  return null;
}

/** True for `tail` arguments that follow a file or wait for a process. */
const tailFollows = (args) => args.some((a) => a === "--follow" || a.startsWith("--follow=") || /^-[A-Za-z0-9]*[fF][A-Za-z0-9]*$/.test(a));
/** True for `grep` arguments that stop at a match. */
const grepStops = (args) => args.some((a) => /^--(max-count|quiet|silent)\b/.test(a) || /^-[A-Za-z0-9]*[mq]/.test(a));

/** Deny message for a polling command, else null. */
export function check(command) {
  const src = String(command);
  return src.length > MAX_INPUT ? null : scan(src, 0, 0, false);
}

/** `depth0`: loops already open around this script; `level`: how many `-c` scripts enclose it; `timed`: a `timeout` encloses it. */
function scan(src, depth0, level, timed) {
  let pending = 0; // loops opened by while/until/for whose `do` has not come yet
  let depth = depth0; // loops whose body is open
  let followTail = false; // a following `tail` earlier in the current pipeline
  let prevPiped = false;
  let loopStart = 0; // the command that opened the outermost open loop (0 when it is open around this script)
  const commands = tokenise(src);
  /** The text of the open loop around command `at`: from its opener to the first `done` after `at`. */
  const loopText = (at) => {
    const end = commands.findIndex((c, n) => n > at && c[0] === "done");
    return commands.slice(loopStart, end < 0 ? undefined : end).map((c) => c.raw.join(" ")).join("\n");
  };
  for (const [at, words] of commands.entries()) {
    if (!prevPiped) followTail = false;
    prevPiped = words.piped;
    let viaTimeout = timed;
    for (let i = 0; i < words.length; i++) {
      const word = words[i].slice(words[i].lastIndexOf("/") + 1);
      if (word === "do") {
        if (pending > 0) {
          pending--;
          depth++;
        }
      } else if (word === "done") {
        depth = Math.max(0, depth - 1);
        break;
      } else if (LOOP_OPENERS.has(word)) {
        if (depth + pending === 0) loopStart = at;
        pending++;
        break;
      } else if (word === "timeout" || word === "nice") {
        if (word === "timeout") viaTimeout = true;
        while (words[i + 1]?.startsWith("-")) {
          i++;
          if (word === "timeout" && /^(-[ks]|--(kill-after|signal))$/.test(words[i])) i++; // option with its own argument word
        }
        if (word === "timeout" || words[i] === "-n") i++;
      } else if (word === "env" || word === "sudo") {
        const withArg = word === "env" ? /^(-[uCS]|--(unset|chdir|split-string))$/
          : /^(-[A-Za-z]*[ughpCDrtUT]|--(user|group|host|prompt))$/;
        while (words[i + 1]?.startsWith("-")) if (withArg.test(words[++i])) i++;
      } else if (!SKIPPED.has(word) && !/^\w+=/.test(word)) {
        if (SHELLS.has(word) && level < MAX_NESTING) {
          const script = shellScript(words, i + 1);
          const found = script && scan(script, depth, level + 1, viaTimeout);
          if (found) return found !== TAIL_MESSAGE && depth > 0 ? loopMessage(loopText(at)) : found;
        }
        const args = words.slice(i + 1);
        if (word === "tail") {
          const follows = tailFollows(args);
          if (args.some((a) => a.startsWith("--pid"))) return TAIL_MESSAGE;
          if (follows && viaTimeout) return TAIL_MESSAGE;
          if (follows) followTail = true;
        }
        if (word === "grep" && followTail && grepStops(args)) return TAIL_MESSAGE;
        if (word === "sleep" && depth > 0) return loopMessage(loopText(at));
        if (word === "watch" && watchHasInterval(words.slice(i + 1))) return loopMessage(words.raw.join(" "));
        break;
      }
    }
  }
  return null;
}

function main() {
  try {
    const command = JSON.parse(readFileSync(0, "utf8"))?.tool_input?.command;
    const message = typeof command === "string" ? check(command) : null;
    if (message) {
      process.stderr.write(`${message}\n`);
      process.exit(2);
    }
  } catch {
    // fail open: any error lets the command run
  }
}

// The real paths, so a hook started through a symlink still runs; no argv[1] means imported (node -e).
if (process.argv[1] && realpathSync(process.argv[1]) === realpathSync(fileURLToPath(import.meta.url))) main();
