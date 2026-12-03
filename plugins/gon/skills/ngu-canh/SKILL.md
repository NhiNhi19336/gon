---
name: ngu-canh
description: Break down what fills the context of the current Claude Code session (base load, largest tool results, re-reads, model output, system-injected content) with fixes. Use when the user asks why the session is heavy, how many tokens are used, or says "ngữ cảnh", "tốn token", "context".
argument-hint: "[--top N]"
allowed-tools: Bash(python3 "${CLAUDE_SKILL_DIR}/ngu_canh.py" *)
---

# Ngữ cảnh

Run once:

```
python3 "${CLAUDE_SKILL_DIR}/ngu_canh.py" ${CLAUDE_SESSION_ID} $ARGUMENTS
```

`python3` missing (Windows) → `python` or `py`.

Show the output as is, in a code block. Then at most 3 lines in the user's language: the single change that saves the most next time. Don't re-run; don't read the transcript yourself.
