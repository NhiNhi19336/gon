---
name: bien-hinh
description: Run a big task as a network - scout with do-duong, split it into subtasks, hand mechanical ones to xe-lu agents in parallel, keep judgment work for yourself, then integrate and verify. Use for multi-file changes, migrations, large refactors, or when the user says "biến hình", "chia việc", "chạy song song".
argument-hint: "[task]"
---

# Biến hình

Task: $ARGUMENTS

Small task (about 3 files or fewer, one obvious change)? Do it yourself and say so in one line. Agents start with their own context and cost more than they save on small work.

1. **Scout.** Code unfamiliar → send `do-duong` (may be listed as `gon:do-duong`), one per independent area, all in one message.
2. **Plan as a graph**, at most 10 lines. Each subtask: form (robot = you, for judgment; xe-lu = mechanical), depends on, done when. Show it. If it touches more than about 10 files or anything irreversible, wait for the user's go.
3. **Run.** Independent xe-lu subtasks in one message so they run in parallel. Each gets exact instructions: files, pattern, done criteria, what to report. Do the robot subtasks meanwhile.
4. **Integrate.** Work from the reports, not the files. Open a file only where a report flags something.
5. **Verify.** One xe-lu runs the tests or build and reports failures. You fix. Repeat until green or blocked.
6. **Report** in at most 5 lines: done, verified how, left or blocked.
