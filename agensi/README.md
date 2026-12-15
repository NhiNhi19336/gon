# Context profiler for Claude Code

See where the tokens in a Claude Code session go, then check whether a change really saved any.

## Install

Unzip into `~/.claude/skills/ngu-canh/` (all projects) or `.claude/skills/ngu-canh/` (one project). Needs Python 3; standard library only.

## Use

In Claude Code, ask "why is this session heavy?" or run:

```
/ngu-canh --en                  # break down the current session
/ngu-canh --list --en           # recent sessions of this project
/ngu-canh --compare A B --en    # compare two sessions by id
```

Without `--en` the output is in Vietnamese. `GON_LANG=en` makes English the default.

- Breakdown: base load, tool results, model output and injected content, the largest items, files read more than once, and one-line fixes.
- Compare: turns, final context, growth per turn, output and total input processed, from the real API usage in the transcripts. Only meaningful when both sessions did the same task.

Numbers marked `~` are estimates: each turn's real context growth is split across that turn's inputs by size.

## Data access

The script only reads local transcripts in `$CLAUDE_CONFIG_DIR/projects/*.jsonl` (default `~/.claude/projects/`). Besides `GON_LANG` it reads no other environment variable, makes no network call and writes no file.

## License

MIT
