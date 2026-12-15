# gon

A context profiler for Claude Code. See exactly where the tokens in a session go, which files were read twice, which commands flooded the context, and compare two sessions side by side, so every token-saving tip can be checked against real numbers instead of taken on faith.

It reads the session transcript Claude Code already writes. No API key, no network, standard-library Python only.

[Tiếng Việt](README.md)

## Install

In Claude Code:

```
/plugin marketplace add NhiNhi19336/gon
/plugin install gon@gon
```

Optional templates in `templates/`, copied by hand:

- `settings.json` → `.claude/settings.json` (merge the `deny` list if you already have one). Blocks reads of `node_modules`, build output, lock files and logs.
- `statusline.py` → see [Status line](#status-line).
- `CLAUDE.md` → project root, then fill in the Project section.

## Measure

### Break down a session

`/gon:ngu-canh` reads the current session transcript and shows where the tokens are:

```
Context: 64.3k tokens · 22 turns · 3f1c9a0e.jsonl
  base             21.4k  system prompt, tools, MCP, CLAUDE.md
  input           ~28.7k  tool results, messages
  model output      9.6k
  injected         ~4.6k  reminders, tool/skill lists
Largest:
   ~11.2k  Read      package-lock.json
    ~6.3k  Bash      npm test ×2
    ~4.1k  Read      src/api/orders.ts ×3
Suggestions:
  - package-lock.json: generated file → deny in .claude/settings.json
  - npm test: long output → | tail -n 50, -q flag
  - src/api/orders.ts: read 3 times → skip re-reads of unchanged files
```

Totals and model output come from the real usage the API reports each turn. Numbers with `~` are estimates: each turn's real context growth is split across that turn's inputs by size. The characters-per-token ratio is measured per session.

### Compare two sessions

```
/gon:ngu-canh --en             # English output (or set GON_LANG=en)
/gon:ngu-canh --list --en       # list recent sessions
/gon:ngu-canh --compare A B --en  # compare two sessions by id
```

```
                          A          B      B/A
turns                    32         27     -16%
final context        162.3k     118.0k     -27%
base                  90.7k      91.2k      +1%
growth / turn          2.3k       1.0k     -57%
output                46.9k      21.4k     -54%
input processed       4.03M      2.61M     -35%
```

(Illustrative format. Real comparisons use only API usage numbers, no estimates.)

### Verify a change

Don't trust advertised savings, including this repo's. To test a change (output style, CLAUDE.md, deny rules): pick a repeatable task on a fixed commit, run it once with the old setup and once with the new, then `/gon:ngu-canh --compare A B --en`. Model output varies, so run each side two or three times.

The script also runs outside Claude Code (standard library only):

```
python3 plugins/gon/skills/ngu-canh/ngu_canh.py --en                # latest session in this folder
python3 plugins/gon/skills/ngu-canh/ngu_canh.py --list 20 --en
python3 plugins/gon/skills/ngu-canh/ngu_canh.py --compare <id-A> <id-B> --en
```

### Data access

`ngu_canh.py` only reads local session transcripts: `$CLAUDE_CONFIG_DIR/projects/*.jsonl`, or `~/.claude/projects/` when that variable is unset. Besides `GON_LANG` (output language) it reads no other environment variable, makes no network call and writes nothing. Tests: `python3 -m unittest discover -s tests` (a synthetic transcript in `tests/fixtures/`).

## Control

Everything that enters the context (files read, logs, command output, model output) is resent on every later turn. In order of impact:

1. **Deny generated files.** Zero tokens spent.
2. **Keep sessions short.** `/clear` when done, `/compact` when a task is unfinished but the context is large.
3. **Shrink the base.** Disable unused MCP servers; keep CLAUDE.md under ~60 lines.
4. **Read selectively.** Grep first, read line ranges, don't re-read unchanged files.
5. **Cut output.** Prefer diffs over rewriting whole files. The output styles below target this.
6. **Shorten prompts.** Lowest impact.

### Output styles

```
/output-style gon:gon    # terse: answer first, no preamble or recap
/output-style gon:nen    # telegraphic: maximum compression
/output-style gon:loi    # core-only code: the least code that stays readable
```

All three keep the same hard rules: correctness, the user's explicit instructions, honest status (errors, failing tests, uncertainty) and safety around irreversible actions are never traded for tokens.

**Measured, not promised.** A style makes replies shorter, but it also adds about 2.5k characters to every request. In a small test (one bug fix, 5 turns, Sonnet, two runs each) the `gon` style cut the final reply by about 20% but raised total cost, mainly from the one-time cache write of the longer prompt. Whether a style pays off depends on session length and your work. Measure it on your own tasks with `--compare` before relying on it.

### Status line

```
■■■■□□□□□□ 41% 82k/200k · gon:nen · Opus
```

Context usage, active output style and model; green under 50%, yellow under 80%, red above with a `/compact` hint. Runs outside the model, so it costs no tokens.

```
curl -o ~/.claude/statusline.py https://raw.githubusercontent.com/NhiNhi19336/gon/main/templates/statusline.py
```

Then in `~/.claude/settings.json`: `{"statusLine": {"type": "command", "command": "python3 ~/.claude/statusline.py"}}`.

## More skills and subagents

```
/gon:chia-viec <big task>    # map, split across subagents, run in parallel, verify
/gon:duong-tat src/          # code that can be shortened without changing behavior
/gon:soi-cham src/api        # performance bottlenecks and minimal fixes
/gon:nen-prompt CLAUDE.md    # compress a prompt or rules file
```

Two Haiku subagents: `worker` for mechanical, fully specified bulk work, and `mapper`, read-only, which maps unfamiliar code before a change. Subagents only pay off on large tasks; for three files or fewer the main session is cheaper.

## License

MIT.
