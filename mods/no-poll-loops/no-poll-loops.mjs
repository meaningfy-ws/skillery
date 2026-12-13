// Denies a Bash command that polls with a sleep loop (lean-delivery D-5). Dependency-free; the Claude
// Code command hook (CLI below) calls `check`.
import { readFileSync, realpathSync } from "node:fs";
import { fileURLToPath } from "node:url";

export const MESSAGE =
  "Sleep loops are denied. Run the command in the foreground if it fits the tool timeout " +
  "(a subagent may never get a completion notice); otherwise run it in the background once " +
  "and wait for its notice or one blocking wait.";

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
  const endCommand = () => {
    endWord();
    if (words.length) commands.push(Object.assign(words, { raw: raws }));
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

/** Deny message for a polling command, else null. */
export function check(command) {
  const src = String(command);
  return src.length > MAX_INPUT ? null : scan(src, 0, 0);
}

/** `depth0`: loops already open around this script; `level`: how many `-c` scripts enclose it. */
function scan(src, depth0, level) {
  let pending = 0; // loops opened by while/until/for whose `do` has not come yet
  let depth = depth0; // loops whose body is open
  for (const words of tokenise(src)) {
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
        pending++;
        break;
      } else if (word === "timeout" || word === "nice") {
        while (words[i + 1]?.startsWith("-")) i++;
        if (word === "timeout" || words[i] === "-n") i++;
      } else if (word === "env" || word === "sudo") {
        const withArg = word === "env" ? /^(-[uCS]|--(unset|chdir|split-string))$/
          : /^(-[A-Za-z]*[ughpCDrtUT]|--(user|group|host|prompt))$/;
        while (words[i + 1]?.startsWith("-")) if (withArg.test(words[++i])) i++;
      } else if (!SKIPPED.has(word) && !/^\w+=/.test(word)) {
        if (SHELLS.has(word) && level < MAX_NESTING) {
          const script = shellScript(words, i + 1);
          if (script && scan(script, depth, level + 1)) return MESSAGE;
        }
        if (word === "sleep" && depth > 0) return MESSAGE;
        if (word === "watch" && watchHasInterval(words.slice(i + 1))) return MESSAGE;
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
