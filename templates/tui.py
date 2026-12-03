#!/usr/bin/env python3
"""Thanh túi cho status line của Claude Code: ngữ cảnh đầy tới đâu, đang bật chế độ nào."""
import json
import sys

SLOTS = 10


def k(n):
    return "%dk" % round(n / 1000) if n >= 1000 else str(n)


def main():
    try:
        d = json.load(sys.stdin)
    except ValueError:
        d = {}
    cw = d.get("context_window") or {}
    size = cw.get("context_window_size") or 0
    cu = cw.get("current_usage") or {}
    used = sum(cu.get(x) or 0 for x in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
    pct = cw.get("used_percentage")
    if pct is None and used and size:
        pct = 100 * used / size

    parts = []
    if pct is None:
        parts.append("\033[2m" + "□" * SLOTS + "\033[0m")
    else:
        full = min(SLOTS, int(round(pct * SLOTS / 100)))
        color = "32" if pct < 50 else "33" if pct < 80 else "31"
        bar = "\033[%sm%s\033[2m%s\033[0m" % (color, "■" * full, "□" * (SLOTS - full))
        parts.append(bar + " %d%%" % pct + (" %s/%s" % (k(used), k(size)) if used and size else ""))
        if pct >= 80:
            parts.append("\033[31mđầy → /gon:ban-giao\033[0m")
    style = (d.get("output_style") or {}).get("name")
    if style and style != "default":
        parts.append(style)
    model = (d.get("model") or {}).get("display_name")
    if model:
        parts.append(model)
    print(" · ".join(parts))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
