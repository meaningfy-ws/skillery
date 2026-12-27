import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdtempSync, rmSync, symlinkSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

import { check, GITHUB_MESSAGE, MESSAGE, SERVER_MESSAGE, TAIL_MESSAGE } from "./no-poll-loops.mjs";

const SCRIPT = fileURLToPath(new URL("./no-poll-loops.mjs", import.meta.url));

const DENIED = [
  "until gh run view 123 | grep -q completed; do sleep 20; done",
  "while true; do curl -s x; sleep 5; done",
  "for i in 1 2 3; do sleep 1; done",
  "while true\ndo\n  sleep 2\ndone",
  "watch -n 5 kubectl get pods",
  "watch -n5 date",
  "watch --interval 10 date",
];
const ALLOWED = [
  "sleep 5",
  "gh pr checks 7 --watch",
  "gh pr checks 7 --watch --interval 10",
  "wait",
  "for f in a b; do echo $f; done",
  'python -c "while x: time.sleep(1)"',
  "echo 'until x; do sleep 1; done'",
  "for f in a b; do echo $f; done; sleep 5",
  "watch date",
  "ls",
];

/** The message a denied loop of these lists gets: the first two wait for GitHub and for a server. */
const messageFor = (command) =>
  command === DENIED[0] ? GITHUB_MESSAGE : command === DENIED[1] ? SERVER_MESSAGE : MESSAGE;

for (const command of DENIED) {
  test(`denies: ${JSON.stringify(command)}`, () => assert.equal(check(command), messageFor(command)));
}
for (const command of ALLOWED) {
  test(`allows: ${JSON.stringify(command)}`, () => assert.equal(check(command), null));
}

// ---- the message names the replacement for the wait it caught --------------------------------------

test("the job messages offer the foreground first, then the background and the end of the turn", () => {
  for (const message of [MESSAGE, TAIL_MESSAGE]) {
    assert.match(message, /foreground.*in the background.*end your turn.*notice/);
  }
});

const GITHUB_WAITS = [
  "timeout 280 bash -c 'until gh pr checks 1118 --required 2>&1 | grep -q \"pr-trace.*pass\"; do sleep 20; done'",
  "for i in 1 2 3; do s=$(gh pr checks 1088 2>&1); echo \"$s\" | grep -q pending || break; sleep 30; done; gh pr merge 1088",
  'until [ "$(gh pr view 7 --json state -q .state)" != OPEN ]; do sleep 45; done',
  "while true; do sleep 5; gh run list --limit 1; done",
  "watch -n 5 gh pr checks 7",
  "until gh -R o/r pr checks 7; do sleep 9; done",
  "while true; do bash -c 'sleep 5; gh pr checks 7'; done",
];
const SERVER_WAITS = [
  "docker run -d --name pg postgres:17 && for i in $(seq 30); do docker exec pg pg_isready && break; sleep 1; done",
  "make up; until curl -sf http://localhost:8000/health; do sleep 1; done; make smoke",
  "until (echo > /dev/tcp/127.0.0.1/5432) 2>/dev/null; do sleep 1; done",
  "until nc -z localhost 5432; do sleep 1; done",
];
const JOB_WAITS = [
  "until [ -f .gates/validate.exit ]; do sleep 15; done; cat .gates/validate.exit",
  // GitHub or a server outside the loop does not change what the loop waits for
  "for i in 1 2; do [ -f v.exit ] && break; sleep 1; done; gh pr checks 1004 | head",
  "gh pr edit 7 --body x; while pgrep -f 'make validate' >/dev/null; do sleep 5; done; curl -s x",
  "for f in a b; do gh pr view 7; done; until [ -f x ]; do sleep 1; done",
  "while ! grep -q done curl.log; do sleep 1; done",
];
for (const [waits, message] of [[GITHUB_WAITS, () => GITHUB_MESSAGE], [SERVER_WAITS, () => SERVER_MESSAGE], [JOB_WAITS, () => MESSAGE]]) {
  for (const command of waits) {
    test(`names the replacement: ${JSON.stringify(command)}`, () => assert.equal(check(command), message()));
  }
}

test("the server message keeps curl to HTTP, bounds each try, and names a healthcheck for any other port", () => {
  assert.match(SERVER_MESSAGE, /For an HTTP server[^`]*`curl [^`]*--max-time 5 /);
  assert.match(SERVER_MESSAGE, /database or another port[^`]*healthcheck.*`docker compose up -d --wait`/);
});

test("no command a message names is itself denied", () => {
  const named = [MESSAGE, TAIL_MESSAGE, GITHUB_MESSAGE, SERVER_MESSAGE].flatMap((m) => [...m.matchAll(/`([^`]+)`/g)].map((x) => x[1]));
  assert.ok(named.some((c) => c.startsWith("gh pr checks")) && named.some((c) => c.startsWith("curl")));
  for (const command of named) assert.equal(check(command), null, command);
});

const run = (input) => spawnSync(process.execPath, [SCRIPT], { input, encoding: "utf8" });
const hookJson = (command) => JSON.stringify({ tool_name: "Bash", tool_input: { command } });

test("CLI: deny exits 2 with the message on stderr", () => {
  const r = run(hookJson("while true; do sleep 1; done"));
  assert.equal(r.status, 2);
  assert.equal(r.stderr.trim(), MESSAGE);
});

test("CLI: allow exits 0", () => assert.equal(run(hookJson("sleep 5")).status, 0));
test("CLI: bad JSON fails open", () => assert.equal(run("{not json").status, 0));
test("CLI: missing command fails open", () => assert.equal(run("{}").status, 0));

// ---- adversarial cases (stage 4 tester) -------------------------------------------------------

const MODULE = fileURLToPath(new URL("./no-poll-loops.mjs", import.meta.url));

const MORE_DENIED = [
  "while :; do date; sleep 5; done",
  "until false; do sleep 2; done &",
  "for ((i=0;i<5;i++)); do sleep 1; done",
  "while true; do x=$(sleep 1); done",
  "while true; do foo && sleep 1; done",
  "while true; do sleep 1; done # keep waiting",
  "while true; do /bin/sleep 1; done",
  "while true; do timeout 5 sleep 1; done",
  "echo \"a \\\" b\"; while true; do sleep 1; done",
  "echo \"it's\"; while true; do sleep 1; done",
  "for i in 1 2; do for j in 1 2; do sleep 1; done; done",
  "watch -n1 date",
  "watch --interval=2 date",
  "watch -d -n 1 date",
];
const MORE_ALLOWED = [
  "time sleep 3",
  "for sleepy in a b; do echo $sleepy; done",
  "while true; do echo sleepy; done",
  "while true; do nosleep; done",
  "while read l; do echo $l; done < f; sleep 3",
  "git commit -m 'x' && for f in a; do echo; done",
  "echo \"a \\\" while true; do sleep 1; done\"",
  "watch -d date",
  "git log --watch -n 5",
  "grep watch -n src/",
  "git log --grep watch -n 5",
  "gh run watch 123 --interval 10",
  "watch kubectl get pods -n kube-system",
  "",
  "   \n  ",
];
for (const command of MORE_DENIED) {
  test(`adversarial denies: ${JSON.stringify(command)}`, () => assert.equal(check(command), MESSAGE));
}
for (const command of MORE_ALLOWED) {
  test(`adversarial allows: ${JSON.stringify(command)}`, () => assert.equal(check(command), null));
}

// Defects: a legitimate command is denied (D-5: allow everything that is not a sleep loop / watch -n).
test("sleep inside a flag-like word is not a sleep command (--sleep-time)", () =>
  assert.equal(check("while true; do echo --sleep-time; done"), null));
test("sleep inside a hyphenated word is not a sleep command (my-sleep-config)", () =>
  assert.equal(check("for f in a; do echo my-sleep-config; done"), null));
test("grep for the word watch with -n is not watch -n", () =>
  assert.equal(check("grep watch -n src/"), null));
test("a loop inside a heredoc is data, not a polling command", () =>
  assert.equal(check("cat <<EOF\nwhile true; do sleep 1; done\nEOF"), null));

test("nested loop: sleep in the outer body after the inner done is denied", () =>
  assert.equal(check("for i in 1 2; do for j in 1 2; do echo; done; sleep 1; done"), MESSAGE));
// Documented: quote stripping hides a sleep in a quoted interpreter one-liner (spec allows it).
test("quoted python sleep loop in a bash loop is allowed (quote stripping)", () =>
  assert.equal(check("while true; do python -c 'import time; time.sleep(1)'; done"), null));

// Limits: check() must stay fast on large and pathological input. Run in a child so a hang fails.
// The best of three runs is timed: a quadratic scan is slow every time, a loaded machine only once.
const timeInChild = (source) => {
  const code = `import(${JSON.stringify(MODULE)}).then(({check})=>{const s=${source};const ms=[];` +
    `for(let i=0;i<3;i++){const t=performance.now();check(s);ms.push(performance.now()-t);}` +
    `process.stdout.write(String(Math.min(...ms)));})`;
  const r = spawnSync(process.execPath, ["-e", code], { encoding: "utf8", timeout: 5000 });
  return r.status === 0 ? Number(r.stdout) : Infinity;
};
for (const [name, source] of [
  ["100k plain characters", `"a".repeat(100000)`],
  ["100k of ordinary words", `"ls -la /tmp ".repeat(8400)`],
  ["100k of unterminated while loops with no sleep", `"while x; do echo; ".repeat(5600)`],
  ["100k of `while do` pairs with no sleep", `"while do ".repeat(11200)`],
  ["100k of watch words", `"watch ".repeat(16700)`],
  // under the 64 KB cap, so the scan itself is timed
  ["60k of ordinary words", `"ls -la /tmp ".repeat(5000)`],
  ["60k of unterminated while loops with no sleep", `"while x; do echo; ".repeat(3300)`],
  ["60k of `while do` pairs with no sleep", `"while do ".repeat(6600)`],
  ["60k of watch words", `"watch ".repeat(10000)`],
  ["60k of quote openers", `"'".repeat(60000)`],
]) {
  test(`limit: ${name} checks in under 200 ms`, () => {
    const ms = timeInChild(source);
    assert.ok(ms < 200, `took ${ms} ms (Infinity = timed out / crashed)`);
  });
}

// CLI: bad shapes of hook input all fail open.
for (const [name, input] of [
  ["empty stdin", ""],
  ["JSON null", "null"],
  ["JSON array", "[]"],
  ["missing tool_input", JSON.stringify({ tool_name: "Bash" })],
  ["tool_input null", JSON.stringify({ tool_input: null })],
  ["empty command", hookJson("")],
  ["numeric command", JSON.stringify({ tool_input: { command: 5 } })],
  ["array command", JSON.stringify({ tool_input: { command: ["while true; do sleep 1; done"] } })],
  ["object command", JSON.stringify({ tool_input: { command: { a: 1 } } })],
]) {
  test(`CLI fails open: ${name}`, () => {
    const r = run(input);
    assert.equal(r.status, 0);
    assert.equal(r.stderr, "");
  });
}
test("CLI: multi-line deny via JSON newline escape exits 2", () =>
  assert.equal(run(hookJson("until x\ndo\n sleep 2\ndone &")).status, 2));

test("CLI: runs and denies when started through a symlinked path", () => {
  const dir = mkdtempSync(join(tmpdir(), "no-poll-"));
  try {
    const link = join(dir, "link.mjs");
    symlinkSync(SCRIPT, link);
    const r = spawnSync(process.execPath, [link], { input: hookJson("while true; do sleep 1; done"), encoding: "utf8" });
    assert.equal(r.status, 2);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

// ---- wrappers (agent-runtime INV-2: the same verdict bare and wrapped; T-1 step 1) ---------------

const sq = (s) => `'${s.replaceAll("'", "'\\''")}'`;
const SHELLS = ["bash -c", "sh -c", "zsh -c", "bash -lc", "bash -l -c", "/bin/bash -c", "bash --norc -c",
  "bash -o pipefail -c", "bash -O extglob -c", "bash +O extglob -c", "bash --rcfile f -c", "bash --init-file f -c", "bash -c --"];
const SKIPPERS = ["timeout 120", "nice -n 5", "nice", "time", "exec", "command", "env", "env CI=1", "env -i A=b", "env -u X",
  "nohup", "sudo", "sudo -E", "sudo -u x", "sudo -u x -g y", "env CI=1 nohup", "sudo -u x timeout 9",
  "sudo --user x", "sudo --user=x", "sudo --group x --host h", "sudo --prompt p", "env --chdir /tmp", "env --chdir=/tmp",
  "env --unset X", "env --split-string x"];
const SHAPES = [...DENIED, ...MORE_DENIED];

// Every shape the mod denies bare is denied inside every shell wrapper, alone or under a skipped wrapper.
for (const shell of SHELLS) {
  for (const shape of SHAPES) {
    test(`wrapped denies: ${shell} ${JSON.stringify(shape)}`, () => assert.equal(check(`${shell} ${sq(shape)}`), messageFor(shape)));
  }
}
for (const skipper of SKIPPERS) {
  for (const shell of ["bash -c", "sh -c", "zsh -c"]) {
    test(`wrapped denies: ${skipper} ${shell} loop`, () =>
      assert.equal(check(`${skipper} ${shell} ${sq("while true; do sleep 1; done")}`), MESSAGE));
  }
  test(`wrapped denies: ${skipper} watch -n`, () => assert.equal(check(`${skipper} watch -n 5 date`), MESSAGE));
  test(`wrapped denies: loop with ${skipper} sleep`, () =>
    assert.equal(check(`while true; do ${skipper} sleep 1; done`), MESSAGE));
}
test("double-quoted -c argument is read too", () =>
  assert.equal(check('bash -c "while true; do sleep 1; done"'), MESSAGE));
test("double-quoted -c argument keeps an escaped quote", () =>
  assert.equal(check('sh -c "echo \\"x\\"; while true; do sleep 1; done"'), MESSAGE));
test("a -c script inside a loop body keeps the loop", () =>
  assert.equal(check("while true; do bash -c 'sleep 1'; done"), MESSAGE));
test("wrapped inside a pipeline or list", () =>
  assert.equal(check("ls && timeout 60 bash -c 'until x; do sleep 1; done' | tee log"), MESSAGE));

const nest = (n, inner) => (n === 0 ? inner : `bash -c ${sq(nest(n - 1, inner))}`);
for (const command of [
  "timeout 60 bash -c 'sh -c \"while true; do sleep 1; done\"'",
  "timeout 120 bash -c 'until x; do sleep 1; done'",
  "env CI=1 sh -c 'while true; do sleep 1; done'",
  "nohup bash -c 'watch -n 5 date'",
  "sudo -u x zsh -c 'while true; do sleep 1; done'",
  "bash -lc 'for i in 1 2; do sleep 1; done'",
  "sudo env A=b nohup timeout 5 bash -c 'sh -c \"watch -n1 date\"'",
]) {
  test(`nested denies: ${JSON.stringify(command)}`, () => assert.equal(check(command), MESSAGE));
}
test("nesting three -c deep is denied", () => assert.equal(check(nest(3, "while true; do sleep 1; done")), MESSAGE));
// ponytail: the recursion ceiling is 4 nested -c scripts; deeper is allowed unchecked.
test("nesting beyond the ceiling is allowed unchecked", () =>
  assert.equal(check(nest(6, "while true; do sleep 1; done")), null));

for (const command of [
  "echo 'while true; do sleep 1; done'",
  'echo "while true; do sleep 1; done"',
  "grep -n 'sleep' f",
  "grep -n 'while true; do sleep 1; done' f",
  "sudo echo 'while true; do sleep 1; done'",
  "env CI=1 grep 'watch -n 5' f",
  "timeout 5 bash -c 'echo \"while true; do sleep 1; done\"'",
  "bash -c 'sleep 5'",
  "bash -c 'ls'",
  "bash script.sh",
  "bash -l script.sh -c",
  "nohup sleep 5",
  "sudo ls",
  "env",
  "env CI=1",
  "bash -c",
  "bash -c ''",
]) {
  test(`wrapper allows: ${JSON.stringify(command)}`, () => assert.equal(check(command), null));
}

// ---- waits built from tail (role-rules D-9; tests/features/wait-hook.feature) ----------------------

// Each example of wait-hook.feature, then the variants of D-9.
const TAIL_DENIED = [
  "timeout 590 tail --pid=4711 -f /dev/null",
  "tail -f run.log | grep -m1 exit",
  "tail -F run.log | tr a b | grep -q exit",
  "tail --follow run.log | grep --max-count=1 exit",
  "timeout 590 tail -f run.log",
  "tail --pid 4711 -f /dev/null",
  "tail --pid=4711 x",
  "tail -f run.log | grep -m 1 exit",
  "tail -f run.log | grep -qE exit",
  "tail -f run.log | grep -Eq exit",
  "tail -f run.log | grep --quiet exit",
  "tail -f run.log | grep --silent exit",
  "tail -f run.log |& grep -m1 exit",
  "tail -fn 5 run.log | grep -m1 exit",
  "tail --follow=name run.log | grep -q exit",
  "tail -f run.log | nice grep -m1 exit",
  "ls && tail -f run.log | grep -m1 exit",
  "timeout 5 tail --follow run.log",
  "timeout -k 5 590 tail -F run.log",
];
const TAIL_ALLOWED = [
  "tail -n 40 run.log",
  "tail -n 40 run.log | grep -m1 FAILED",
  "tail -f run.log",
  "timeout 600 make lint",
  "echo 'tail --pid=1'",
  "timeout 600 gh run watch 1",
  "timeout 600 tail -n 40 run.log",
  "tail -f run.log | grep exit",
  "tail -f run.log || grep -m1 exit",
  "tail -f run.log; grep -m1 exit f",
  "tail -f run.log & grep -m1 exit f",
  "tail -f run.log | tee out; grep -q x f",
  "tail -f run.log | cat\ngrep -m1 exit f",
  "grep -m1 exit f | tail -f x",
  "echo 'tail -f x | grep -m1 y'",
  "tail -f run.log | grep -n exit",
];

for (const command of TAIL_DENIED) {
  test(`tail denies: ${JSON.stringify(command)}`, () => assert.equal(check(command), TAIL_MESSAGE));
}
for (const command of TAIL_ALLOWED) {
  test(`tail allows: ${JSON.stringify(command)}`, () => assert.equal(check(command), null));
}

test("tail message says to run once in the background and wait for its notice", () => {
  assert.match(TAIL_MESSAGE, /in the background/);
  assert.match(TAIL_MESSAGE, /notice/);
});
test("CLI: a tail wait exits 2 with the tail message", () => {
  const r = run(hookJson("timeout 590 tail -f run.log"));
  assert.equal(r.status, 2);
  assert.equal(r.stderr.trim(), TAIL_MESSAGE);
});

// INV-1: each denied shape is denied under every wrapper the hook reads, except timeout (itself a shape).
const NO_TIMEOUT = SKIPPERS.filter((s) => !s.includes("timeout"));
const TAIL_SHAPES = TAIL_DENIED.filter((s) => !s.includes("timeout"));
for (const shell of SHELLS) {
  for (const shape of TAIL_SHAPES) {
    test(`tail wrapped denies: ${shell} ${JSON.stringify(shape)}`, () =>
      assert.equal(check(`${shell} ${sq(shape)}`), TAIL_MESSAGE));
  }
}
for (const skipper of NO_TIMEOUT) {
  for (const shape of TAIL_SHAPES) {
    test(`tail wrapped denies: ${skipper} ${JSON.stringify(shape)}`, () =>
      assert.equal(check(`${skipper} ${shape}`), TAIL_MESSAGE));
  }
  test(`tail wrapped denies: ${skipper} bash -c timeout tail`, () =>
    assert.equal(check(`${skipper} bash -c ${sq("timeout 590 tail -f run.log")}`), TAIL_MESSAGE));
  test(`tail wrapped denies: pipeline ending in ${skipper} grep`, () =>
    assert.equal(check(`tail -f run.log | ${skipper} grep -m1 exit`), TAIL_MESSAGE));
}
for (const shell of SHELLS) {
  for (const command of TAIL_ALLOWED.filter((c) => !c.includes("\n"))) {
    test(`tail wrapped allows: ${shell} ${JSON.stringify(command)}`, () => assert.equal(check(`${shell} ${sq(command)}`), null));
  }
}

for (const command of [
  "timeout 5 bash -c 'tail -f f'",
  "timeout 5 sh -c \"tail -f f | grep -m1 x\"",
  "timeout -s KILL 5 tail -f f",
  "timeout --signal=KILL 5 tail -f f",
  "timeout --kill-after=2 5 tail -f f",
  "timeout 5 sh -c \"tail -f x\"",
]) {
  test(`timeout follow denies: ${command}`, () => assert.equal(check(command), TAIL_MESSAGE));
}
test("timeout around a non-following tail in a shell is allowed", () =>
  assert.equal(check("timeout 5 sh -c 'tail -n 5 f'"), null));

test("a command beyond the 64 KB cap is allowed unchecked", () =>
  assert.equal(check("while true; do sleep 1; done; " + "x".repeat(70000)), null));
