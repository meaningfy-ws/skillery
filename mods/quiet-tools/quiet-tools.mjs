// Warns, never denies, when a Bash command is a noisy form of a tool call (skillery-performance-
// improvement D-10): a file read through sed -n/cat/head/tail, a search through grep/rg/ugrep with a
// path, or a verbose test run. The warning reaches the model as `additionalContext` at exit 0.
// Dependency-free; `check` is pure.
import { readFileSync, realpathSync } from "node:fs";
import { fileURLToPath } from "node:url";

export const READ_FILE =
  "quiet-tools: `sed -n`/`cat`/`head`/`tail` on a file reads it into the context; " +
  "use the Read tool (a range) instead.";
export const USE_GREP = "quiet-tools: `grep`/`rg` on a path; use the Grep tool instead.";
export const NO_VERBOSE = "quiet-tools: `-v` prints every test; use `-q -rfE`.";
export const RUN_GATE =
  "quiet-tools: a gate or test run prints its whole output into the context; run it as " +
  "`skills/epic-delivery/scripts/quiet-gate.sh <log> <cmd>` or redirect it to a file.";

// shortcut: input beyond 64 KB is not checked; raise it only if a real command is that long.
const MAX_INPUT = 64 * 1024;
// shortcut: a heredoc ends at the first line equal to its word once trimmed; `<<` inside a quoted
// string is read as a heredoc. Both only matter for adversarial input.
const SEPARATORS = new Set([";", "&", "|", "(", ")", "`"]);
const QUOTED = "\0"; // stands for quoted text, so a quoted word is never a command name
const SKIPPED = new Set(["then", "else", "elif", "if", "do", "while", "until", "{", "!", "time", "exec", "command", "nohup"]);
// Wrapper words skipped before the command word, with the flags that take a value.
const WRAPPERS = { sudo: ["-u", "-g"], env: ["-u"], xargs: ["-n", "-I", "-P", "-L", "-d"], timeout: ["-s", "-k"], nice: ["-n"] };
const REDIRECT = /^\d*(>>?|<|>&|&>)$/; // an operator whose target is the next word
const STDOUT_TO_FILE = /^(1?>>?|&>>?)([^&]|$)/; // `> f`, `>> f`, `&> f`, `>f`; not `2>`, not `>&1`
const GREP_VALUE_FLAGS = new Set(["-e", "-f", "-m", "-A", "-B", "-C", "-d", "-D", "-g", "-t", "-T", "-j"]);
const GREP_PATTERN_FLAGS = new Set(["-e", "-f", "--regexp", "--file"]);
// A command that passes what it is fed on to the context; any other command ends the read.
const READING = new Set(["cat", "head", "tail", "sed", "grep", "rg", "ugrep", "awk", "tee"]);

/** Split a command into simple commands: `{ words, piped }`, `piped` when a `|` feeds it. Quoted
 * text becomes one QUOTED mark; heredoc bodies and comments are dropped. One pass, linear cost. */
function tokenise(src) {
  const commands = [];
  let words = [];
  let word = "";
  let piped = false;
  const heredocs = [];
  const endWord = () => {
    if (word) words.push(word);
    word = "";
  };
  const endCommand = () => {
    endWord();
    if (words.length) commands.push({ words, piped });
    words = [];
    piped = false;
  };
  let i = 0;
  while (i < src.length) {
    const c = src[i];
    if (c === "'" || c === '"') {
      i++;
      while (i < src.length && src[i] !== c) i += c === '"' && src[i] === "\\" ? 2 : 1;
      i++;
      word += QUOTED;
    } else if (c === "\\") {
      i += 2;
      if (src[i - 1] !== "\n") word += QUOTED;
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
      endCommand();
      piped = true; // the next command reads this one's output
      i += src[i + 1] === "&" ? 2 : 1;
    } else if (c === "&" && (/[<>]$/.test(word) || src[i + 1] === ">")) {
      word += c; // `2>&1` and `&>` are redirections, not a command separator
      i++;
    } else if (SEPARATORS.has(c)) {
      endCommand();
      piped = false;
      i += c === "|" || (c === "&" && src[i + 1] === "&") ? 2 : 1;
    } else if (c === " " || c === "\t" || c === "\r") {
      endWord();
      i++;
    } else {
      word += c;
      i++;
    }
  }
  endCommand();
  return commands;
}

/** The command word's index and the operands after it, redirections removed. `fed` is true when
 * a `<` redirection supplies stdin. */
function split(words) {
  let start = 0;
  while (start < words.length) {
    const w = words[start];
    const wrapper = w.slice(w.lastIndexOf("/") + 1);
    if (SKIPPED.has(w) || /^\w+=/.test(w)) start++;
    else if (Object.hasOwn(WRAPPERS, wrapper)) {
      start++;
      while (words[start]?.startsWith("-")) start += WRAPPERS[wrapper].includes(words[start]) ? 2 : 1;
      if (wrapper === "timeout") start++; // the duration
    } else break;
  }
  const args = [];
  let fed = false;
  let toFile = false;
  for (let i = start + 1; i < words.length; i++) {
    const w = words[i];
    if (STDOUT_TO_FILE.test(w)) toFile = true;
    if (REDIRECT.test(w)) {
      if (w.endsWith("<")) fed = true;
      i++;
    } else if (/^\d*[<>]/.test(w) || w.startsWith("&>")) {
      if (w.startsWith("<")) fed = true;
    } else args.push(w);
  }
  const name = words[start]?.slice(words[start].lastIndexOf("/") + 1);
  return { name, args, fed, toFile };
}

/** The arguments of a pytest run when the command is one (by position), else null. */
function pytestArgs(name, args) {
  if (name === "pytest") return args;
  if (/^python[\d.]*$/.test(name ?? "") && args[0] === "-m" && args[1] === "pytest") return args.slice(2);
  if (name === "uv" && args[0] === "run") {
    const rest = args.slice(1);
    while (rest[0]?.startsWith("-")) rest.shift();
    return rest.length ? pytestArgs(rest[0], rest.slice(1)) : null;
  }
  return null;
}

const MAKE_GATES = new Set(["validate", "test", "check-all"]);
const MAKE_VALUE_FLAGS = new Set(["-C", "-f", "-j", "-I", "-o", "-W"]);
const NODE_RUNNERS = new Set(["npm", "pnpm", "yarn", "bun"]);
// shortcut: only the command line is seen; a Makefile target that runs tests under another name is not.

/** True when the command is a gate or test run (by position): pytest, vitest, `make validate|test|
 * check-all`, `npm|pnpm|yarn|bun test` (or `run test*`), also behind `uv run`, `npx` and `pnpm exec`. */
function isGateRun(name, args) {
  if (pytestArgs(name, args)) return true;
  if (name === "vitest") return true;
  if (name === "make") return operands(args, MAKE_VALUE_FLAGS).some((t) => MAKE_GATES.has(t));
  if (NODE_RUNNERS.has(name ?? "")) {
    const [first, second] = operands(args);
    if (first === "test" || (first === "run" && /^test(:|$)/.test(second ?? ""))) return true;
    if (first === "exec" || first === "x") return isGateRun(operands(args).at(1), operands(args).slice(2));
    return false;
  }
  if (name === "npx" || name === "pnpx" || name === "bunx" || (name === "uv" && args[0] === "run")) {
    const rest = operands(args.slice(name === "uv" ? 1 : 0));
    return rest.length ? isGateRun(rest[0], args.slice(args.indexOf(rest[0]) + 1)) : false;
  }
  return false;
}

/** Net verbosity of pytest arguments: each `v` adds one, each `q` takes one off. */
function verbosity(args) {
  let level = 0;
  for (const a of args) {
    if (a === "--verbose") level++;
    else if (a === "--quiet") level--;
    else if (/^-[A-Za-z]+$/.test(a)) for (const ch of a) level += ch === "v" ? 1 : ch === "q" ? -1 : 0;
  }
  return level;
}

const isOption = (arg) => arg.startsWith("-") && arg.length > 1;

/** Operands (non-options) of a command, skipping the value of the flags in `valued`. */
function operands(args, valued = new Set()) {
  const found = [];
  for (let i = 0; i < args.length; i++) {
    if (args[i] === "--") {
      found.push(...args.slice(i + 1));
      break;
    }
    if (isOption(args[i])) {
      if (valued.has(args[i])) i++;
    } else found.push(args[i]);
  }
  return found;
}

/** The warning for one simple command, else null. */
function checkCommand({ words, piped }, reads, feeds) {
  const { name, args, fed, toFile } = split(words);
  if (toFile || !reads) return null; // the output goes to a file or a command that does not print it
  const testArgs = pytestArgs(name, args);
  if (testArgs && verbosity(testArgs) > 0) return NO_VERBOSE;
  // a pipe (tee, tail, grep...) already filters or saves the output; quiet-gate.sh is never a gate name
  if (!feeds && isGateRun(name, args)) return RUN_GATE;
  if (piped || fed) return null; // reads stdin: no file is read into the context
  const files = (valued) => operands(args, valued).filter((a) => a !== "-"); // `-` is stdin
  if (name === "cat") return files().length ? READ_FILE : null;
  if (name === "head" || name === "tail") {
    return files(new Set(["-n", "-c"])).length ? READ_FILE : null;
  }
  if (name === "sed") {
    const quiet = args.some((a) => a === "--quiet" || a === "--silent" || /^-[A-Za-z]*n/.test(a));
    const scripted = args.some((a) => a === "-e" || a === "-f");
    return quiet && files(new Set(["-e", "-f"])).length >= (scripted ? 1 : 2) ? READ_FILE : null;
  }
  if (name === "grep" || name === "rg" || name === "ugrep") {
    if (name === "grep" && args.some((a) => /^-[A-Za-z]*[qc]/.test(a) || /^--(quiet|silent|count)$/.test(a))) return null;
    const patterned = args.some((a) => GREP_PATTERN_FLAGS.has(a) || /^--(regexp|file)=/.test(a));
    // rg and ugrep, and grep -r, search the working tree when no path is given
    const tree = name !== "grep" || args.some((a) => /^-[A-Za-z]*[rR]/.test(a) || /^--(recursive|dereference-recursive)$/.test(a));
    const needed = (patterned ? 0 : 1) + (tree ? 0 : 1);
    const found = files(GREP_VALUE_FLAGS).length;
    return found >= needed && (found > 0 || patterned) ? USE_GREP : null;
  }
  return null;
}

/** Warning text for a command in a noisy form, else null; one message, the first form found. */
export function check(command) {
  const src = String(command);
  if (src.length > MAX_INPUT) return null;
  const commands = tokenise(src);
  for (const [i, simple] of commands.entries()) {
    // the output is read only when every later command of the pipeline passes it on
    let reads = true;
    for (let j = i + 1; j < commands.length && commands[j].piped; j++) {
      if (!READING.has(split(commands[j].words).name)) reads = false;
    }
    const message = checkCommand(simple, reads, Boolean(commands[i + 1]?.piped));
    if (message) return message;
  }
  return null;
}

function main() {
  try {
    const command = JSON.parse(readFileSync(0, "utf8"))?.tool_input?.command;
    const message = typeof command === "string" ? check(command) : null;
    if (message) {
      process.stdout.write(
        `${JSON.stringify({ hookSpecificOutput: { hookEventName: "PreToolUse", additionalContext: message } })}\n`,
      );
    }
  } catch {
    // fail open: any error lets the command run unwarned
  }
}

// The real paths, so a hook started through a symlink still runs; no argv[1] means imported (node -e).
if (process.argv[1] && realpathSync(process.argv[1]) === realpathSync(fileURLToPath(import.meta.url))) main();
