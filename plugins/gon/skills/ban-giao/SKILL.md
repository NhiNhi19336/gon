---
name: ban-giao
description: Write a compact handoff file so work can continue in a fresh session with a small context. Use before /clear, when the session is long, or when the user says "bàn giao", "handoff" or "tóm tắt để mở phiên mới".
disable-model-invocation: true
---

# Bàn giao

Write `HANDOFF.md` at the project root (overwrite it). At most 60 lines. Write it in the user's language.

## Sections
- **Goal**: 1-2 lines.
- **Done**: bullets with `file:line` refs, no narration.
- **State**: what works, what is broken, the last test command and its result.
- **Next**: ordered steps.
- **Decisions**: only non-obvious ones, each with its reason.
- **Gotchas**: traps already hit, commands that failed and why.
- **Key files**: paths only.

Leave out anything recoverable from `git log` or `git diff`, full code, and long logs.

Then tell the user, in one or two lines: run `/clear`, then start the new session with "Read HANDOFF.md and continue". Mention that `HANDOFF.md` should not be committed unless they want it to be.
