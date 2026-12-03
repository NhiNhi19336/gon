---
name: chia-viec
description: Execute a large task as a dependency graph - map unfamiliar code with the mapper subagent, delegate mechanical subtasks to parallel worker subagents, keep judgment work in the main agent, then integrate and verify. Use for multi-file changes, migrations, large refactors, or when the user says "chia việc", "chạy song song".
argument-hint: "[task]"
---

# Chia việc

Task: $ARGUMENTS

Gate: ≤3 files or one obvious change → do it inline and say so in 1 line (subagent startup cost > savings).

1. Map: unfamiliar code → `mapper` (may be listed as `gon:mapper`), one per independent area, all in one message.
2. Plan: DAG, at most 10 lines. Node = subtask · owner (main | worker) · deps · done criteria. Show it. More than ~10 files or irreversible ops → wait for the user's go.
3. Execute: independent `worker` nodes in one message (parallel). Each spec = files, pattern, done criteria, report format. Run main-agent nodes meanwhile.
4. Integrate from the reports; open a file only where a report flags an issue.
5. Verify: a `worker` runs tests/build → failures → main agent fixes → repeat until green or blocked.
6. Report, at most 5 lines: done · verification · remaining or blocked.
