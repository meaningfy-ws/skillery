# Browser check, 2026-12-22 (task 1.4)

The page of the working tree after task 1.4 (not yet committed), written by `make roadmap` and opened from
disk in headless Chromium (Playwright build 1260), with a network.

```sh
B=~/.cache/ms-playwright/chromium_headless_shell-1260/chrome-headless-shell-linux64/chrome-headless-shell
$B --headless --no-sandbox --virtual-time-budget=20000 --dump-dom "file://$PWD/docs/development/roadmap.html" > dom.html
$B --headless --no-sandbox --virtual-time-budget=20000 --window-size=1400,9000 --screenshot=shot.png "file://$PWD/docs/development/roadmap.html"
```

| Question | Result |
|---|---|
| `<pre class="mermaid">` elements drawn (`data-processed="true"`) | 2 of 2 |
| Drawn kinds (`aria-roledescription`) | one `flowchart-v2`, one `gantt` |
| "Syntax error" in the DOM | none |
| Screenshot, read by eye | dependency graph (wider than the card, scrolls) and Gantt drawn, no error graphic |

Not checked here: dark scheme, narrow window, no network. They are OT-2's, in `features/roadmap-page.feature`.
