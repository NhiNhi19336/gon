---
name: soi-cham
description: Find slow code and propose minimal fixes. Use when the user asks why code is slow, wants a performance review, or mentions "chậm", "lag", "tối ưu", "bottleneck", "performance".
argument-hint: "[path]"
allowed-tools: Read Grep Glob
---

# Soi chậm

Target: $ARGUMENTS. If empty, use files changed in `git diff`; if there are none, ask which path.

## 1. Measure if cheap
If a benchmark, profiler or timed test exists and is cheap to run, run it first. Real numbers beat guesses. Without a measurement, label every finding "suspected".

## 2. Scan (grep first, read only hot spots)
- Nested loops over the same or related collections: O(n²). Index with a map/set.
- Query, HTTP call or file IO inside a loop (N+1). Batch, preload or join.
- Repeated work inside loops: compiling regex, parsing JSON, rebuilding the same object, string concatenation where it is quadratic.
- Linear search where a set or dict fits (`x in list`, `.includes`, `indexOf`, `contains` on a list).
- Blocking IO on async or hot paths; sequential awaits that could run concurrently.
- Database: missing index on filtered or joined columns, `SELECT *`, unbounded queries without limit or pagination.
- Needless copies and allocations: copying large arrays, `clone()` in Rust hot paths, `collect()` only to iterate again.
- Loading a whole file or dataset into memory when streaming works.
- UI: re-render storms (new object or function props each render, missing keys, heavy work in render), layout thrashing.
- Missing cache for pure, expensive, repeated calls; or an unbounded cache that leaks memory.
- Logging or debug output inside hot loops.

## 3. Rank
Impact = cost per call x call frequency. Skip micro-optimizations unless the path is proven hot.

## Output
No preamble. Reply in the user's language. At most 10 findings, highest impact first:

```
[high|med|low] path:line - problem (one sentence)
  why: cost/complexity -> fix: minimal change (one sentence or a short diff)
```

End with one line: what to measure to confirm.

Don't edit files unless the user asks. When asked, apply one fix at a time and re-measure.
