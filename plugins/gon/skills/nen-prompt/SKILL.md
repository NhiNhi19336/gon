---
name: nen-prompt
description: Compress a long prompt into a shorter one with the same meaning. Use when the user says "nén prompt", "rút gọn prompt" or "compress this prompt".
argument-hint: "[prompt text or file path] [--en]"
disable-model-invocation: true
---

# Nén prompt

Input: $ARGUMENTS. If it is a file path, read the file. If it contains `--en`, write the result in English; otherwise keep the source language.

Goal: fewest tokens, zero lost requirements.

## Keep
Every constraint, number, name, format requirement, negation ("don't X"), and any example that defines the output.

## Cut
Politeness, filler, repeated instructions, hedges, motivational lines that don't change behavior, explanations the model doesn't need.

## Techniques
- One rule per line, bullets over prose.
- Merge duplicates.
- Replace long example lists with one or two representative examples.
- Put the task first, context after.

## Don't
Change meaning, drop edge cases, add new rules, or abbreviate into private shorthand the model may misread.

## If the input is CLAUDE.md or another always-loaded rules file
It is loaded on every turn, so every line costs on every turn. Also:
- Drop rules Claude already follows by default ("write clean code", "be careful", "follow best practices").
- Drop what the code already shows: directory trees, dependency lists, file-by-file descriptions.
- Check every listed command against package.json scripts, Makefile, CI config and similar. Flag commands that don't exist.
- Keep build and test commands, non-obvious conventions, gotchas, hard constraints.
- Aim for under 60 lines.
- Show the result and the removed lines. Write the file only after the user confirms.

## Output
1. The compressed prompt in a code block.
2. One line: character count before -> after (an estimate, not exact tokens).
3. Anything removed that might matter, if any.
