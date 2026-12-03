---
name: soi-tui
description: Show what fills the context of the current Claude Code session (base load, heaviest file reads and command outputs, repeats) with fixes. Use when the user asks why the session is heavy, how many tokens are used, or says "soi túi", "tốn token", "túi đầy".
argument-hint: "[--top N]"
allowed-tools: Bash(python3 "${CLAUDE_SKILL_DIR}/soi_tui.py" *)
---

# Soi túi

Run once:

```
python3 "${CLAUDE_SKILL_DIR}/soi_tui.py" ${CLAUDE_SESSION_ID} $ARGUMENTS
```

If `python3` is missing (Windows), use `python` or `py`.

Show the output as is, in a code block. Then at most 3 lines in the user's language: the one change that frees the most space next time. Don't re-run it and don't read the transcript yourself.
