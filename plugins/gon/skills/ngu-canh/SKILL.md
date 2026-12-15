---
name: ngu-canh
description: Break down what fills the context of a Claude Code session (base load, largest tool results, re-reads, model output, system-injected content) with fixes; list recent sessions; compare two sessions with real API usage numbers. Use when the user asks why the session is heavy, how many tokens are used, whether a change saved tokens, or says "ngữ cảnh", "tốn token", "so sánh phiên", "context".
argument-hint: "[--top N | --ds [N] | --so-sanh A B] [--en]"
allowed-tools: Bash(python3 "${CLAUDE_SKILL_DIR}/ngu_canh.py" *)
---

# Ngữ cảnh

Run once:

```
python3 "${CLAUDE_SKILL_DIR}/ngu_canh.py" ${CLAUDE_SESSION_ID} $ARGUMENTS
```

- No arguments → breakdown of the current session.
- `--en` (or env GON_LANG=en) → English output. Aliases: `--list` = `--ds`, `--compare` = `--so-sanh`. If the user writes in English, add `--en`.
- `--ds [N]` → N most recent sessions of this project (id, time, size, first prompt).
- `--so-sanh A B` → A vs B side by side. The user names sessions loosely ("phiên trước", "phiên hôm qua") → run `--ds` first, pick the ids, then compare.

`python3` missing (Windows) → `python` or `py`.

Data access: the script only reads local session transcripts (`$CLAUDE_CONFIG_DIR/projects/*.jsonl`, default `~/.claude/projects/`). Besides `GON_LANG` (output language) it reads no other environment variable, makes no network call, writes no file and uses only the Python standard library.

Show the output as is, in a code block. Then at most 3 lines in the user's language: for a breakdown, the single change that saves the most next time; for a comparison, what changed and whether the sessions did comparable work (if not, say the comparison is not meaningful). Don't read the transcripts yourself.
