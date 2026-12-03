---
name: duong-tat
description: Find code that takes the long road (hand-rolled loops, reinvented built-ins, over-built structure) and show the shortcut with the same behavior. Use when the user asks to shorten or simplify code, or says "rút gọn", "code dài quá", "đường tắt", "simplify".
argument-hint: "[path]"
allowed-tools: Read Grep Glob
---

# Đường tắt

Target: $ARGUMENTS. If empty, use files changed in `git diff`; if there are none, ask which path.

## Look for the long road
- **Stairs instead of the elevator** (reinvented built-ins): manual counting or grouping, max/min/sum/any/all written as loops, hand-written join/split/flatten/chunk, manual path, date, URL, CSV or JSON handling, hand-rolled sort or search, filtering or aggregating in app code what the database can do.
- **Walking instead of folding the paper** (lookups): searching a list inside a loop instead of a dict/set built once; long if/elif or switch chains that only map values instead of a lookup table.
- **Walking past the goal** (early exit): flag variable plus loop instead of `any`/`all`/`next`/`find`; building a whole list only to test emptiness or take the first item.
- **Detours** (structure): nested ifs instead of guard clauses; `if cond: return True else: return False` instead of `return cond`; copy-pasted blocks that differ by a value instead of a loop over data; a class with one method or no state instead of a function; wrappers that only forward; options for values that never change.
- **A bridge over a ditch**: caches, indexes, abstractions or concurrency added for small, bounded inputs.

## Rules
- Same behavior only. Note any difference (order, ties, errors raised, laziness, mutation). If it is not equivalent, skip it.
- A shortcut that is harder to read is not a shortcut. No code golf.
- Don't add a heavy dependency for a small win.
- Plain brute force on small, known-bounded data is already a shortcut. Don't flag it.

## Output
No preamble. Reply in the user's language. At most 10, biggest win first:

```
path:line  <long road now> → <shortcut>  (-N lines)
```

Then a short before/after diff for the top 3.

Don't edit files unless the user asks. When asked, apply the changes and run the existing tests if there are any.
