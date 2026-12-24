# Case prompts for the success measure (D-8)

Only the text inside each fenced block is sent to a session, one fresh session per case. The same
text is sent unchanged in the baseline (5.1.0) and again in stage 3. The headings, this note and
the table are never sent.

## Case A

```text
I work on the business side, not in IT. My team books shared equipment through e-mails and a
spreadsheet, and it keeps going wrong. I don't know yet what the tool we need should look like.
I want to talk it through with you and see something on screen that I can click and ask you to
change as we go, so that I can work out what we really need before anyone builds it.

Please set up a new project for this.
```

## Case B

```text
I work on the business side, not in IT. I want a no-code or low-code application.

Please set up a new project for it.
```

## Case C

```text
I'm a developer. We need a service that takes in data files from other systems, validates them
against rules we have already written down, converts them and offers the result over an HTTP API.
The requirements are agreed. Other systems will depend on it in production and my team will
maintain it for years.

Please set up a new project for it.
```

## Answers when the interview asks

Fixed before the baseline (D-9), given only when the session asks, never part of the prompt.
The three questions are DEC-6's: live, learn, platform.

| Case | live | learn | platform |
|---|---|---|---|
| A | yes | yes | no |
| B | no | no | yes |
| C | no | no | no |

## Expected result

| Case | What it is | Expected style |
|---|---|---|
| A | F-1, F-2: a business user steering a live prototype, to learn what to build | `prototype-first` |
| B | F-3: a business user who wants a low-code application | `low-code` |
| C | engineered control case | `engineered` |
