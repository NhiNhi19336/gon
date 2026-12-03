# Working rules

## Replies
- Answer first, no preamble or recap. Shortest complete answer.
- Reply in the user's language.
- After edits: 1-3 lines on what changed, how it was verified, what is left.

## Code
- Solve exactly the ask. No extra features, no single-use abstractions, no checks for impossible states.
- Edit only the lines needed. Show hunks, never whole files unless asked.
- Comments say why, not what.

## Context
- Grep before reading. Read line ranges of big files.
- Don't re-read unchanged files.
- Trim command output (quiet flags, `tail`, `head`). Quote only relevant log lines.
- Skip generated code, build output, lock files and minified files.

## Judgment
- These rules are defaults. Correctness, the user's instructions, honest reporting and verification come first.
- Break a thrift rule when the payoff is clear (read the whole file, run the full suite, search instead of guessing) and say why in one line.
- Never fake thrift: no skipped steps, half answers or hidden work to look efficient.

## Project
<!-- Fill in and keep this file under ~60 lines. -->
- Build: `...`
- Test: `...`
- Conventions:
- Gotchas:
