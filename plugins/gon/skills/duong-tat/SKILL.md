---
name: duong-tat
description: Find code that can be shortened without changing behavior (reinvented built-ins, linear lookups, missing early exits, structural detours, over-engineering) and show the shorter version. Use when the user asks to shorten or simplify code, or says "rút gọn", "code dài quá", "đường tắt", "simplify".
argument-hint: "[path]"
allowed-tools: Read Grep Glob
---

# Đường tắt

Target: $ARGUMENTS. Empty → files changed in `git diff`; none → ask which path.

## Patterns
- Reinvented built-ins: manual count/group, loop-coded max/min/sum/any/all, hand-written join/split/flatten/chunk, manual path/date/URL/CSV/JSON handling, custom sort/search, app-side filter/aggregate the DB can do.
- Linear lookup: list search inside a loop → dict/set built once; if/elif or switch chains that only map values → lookup table.
- Missing early exit: flag + loop → `any`/`all`/`next`/`find`; full list built only to test emptiness or take the first item.
- Structural detours: nested ifs → guard clauses; `if c: return True else: return False` → `return c`; copy-paste blocks differing by a value → data-driven loop; stateless or single-method class → function; pass-through wrappers; options for constant values.
- Over-engineering: cache, index, abstraction or concurrency for small bounded inputs.

## Rules
- Behavior-equivalent only. Note any difference (order, ties, raised errors, laziness, mutation); not equivalent → skip.
- Shorter but harder to read → skip. No golf.
- No heavy dependency for a small win.
- Brute force on small, known-bounded data is fine; don't flag it.

## Output
No preamble, user's language. At most 10, biggest win first:

```
path:line  <current> → <shorter>  (-N lines)
```

Then a short before/after diff for the top 3. Don't edit unless asked; when asked, apply and run existing tests.
