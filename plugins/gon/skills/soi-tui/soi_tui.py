#!/usr/bin/env python3
"""Soi túi: cái gì đang chiếm chỗ trong ngữ cảnh của một phiên Claude Code.

Dùng: python3 soi_tui.py [session-id | file.jsonl] [--top N]
Không có tham số: lấy phiên mới nhất của thư mục đang đứng.

Số tổng lấy từ usage thật mà API trả về mỗi lượt. Số của từng món là ước lượng:
mức tăng thật của mỗi lượt được chia cho các món nhặt vào lượt đó theo kích thước.
"""
import glob
import json
import os
import re
import sys
from collections import defaultdict

CTX_KEYS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")
DENSEST = 1.2  # ký tự/token: không món nào nén chặt hơn mức này, phần dư là do hệ thống chèn
JUNK = re.compile(r"node_modules/|/dist/|/build/|/target/|\.min\.(js|css)$|\.map$|\.lock$|-lock\.(json|yaml)$|\.log$")
SKIP_HINT = ("Edit", "Write", "MultiEdit", "NotebookEdit", "TodoWrite")


def find_transcript(arg):
    if arg and arg.endswith(".jsonl"):
        return arg
    root = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude"), "projects")
    if arg:
        hits = glob.glob(os.path.join(root, "*", arg + ".jsonl"))
        if hits:
            return hits[0]
    slug = re.sub(r"[^A-Za-z0-9]", "-", os.getcwd())
    files = glob.glob(os.path.join(root, slug, "*.jsonl")) or glob.glob(os.path.join(root, "*", "*.jsonl"))
    if not files:
        sys.exit("Không thấy nhật ký phiên nào trong " + root)
    return max(files, key=os.path.getmtime)


def short(path):
    cwd, home = os.getcwd(), os.path.expanduser("~")
    if path.startswith(cwd + os.sep):
        return path[len(cwd) + 1:]
    return "~" + path[len(home):] if path.startswith(home) else path


def describe(name, inp):
    get = lambda k: str(inp.get(k) or "")
    if name == "Read":
        label = short(get("file_path"))
        if inp.get("offset") or inp.get("limit"):
            label += " [%s+%s]" % (inp.get("offset") or 1, inp.get("limit") or "")
    elif name == "Bash":
        label = (get("command").strip().splitlines() or [""])[0]
    elif name in ("Grep", "Glob"):
        label = " ".join(x for x in (get("pattern"), short(get("path"))) if x)
    elif name == "WebFetch":
        label = get("url")
    elif name == "WebSearch":
        label = get("query")
    elif name in ("Agent", "Task"):
        label = get("description")
    else:
        label = short(get("file_path")) or next((v for v in inp.values() if isinstance(v, str)), "")
    if name.startswith("mcp__"):
        name = name.split("__")[-1]
    return name, label


def size(content):
    if isinstance(content, str):
        return len(content)
    total = 0
    for b in content or []:
        if isinstance(b, dict):
            total += len(b.get("text") or "") if b.get("type") != "image" else 4000
    return total


def parse(path):
    """Mỗi lượt gọi model là một bước: kích thước ngữ cảnh thật + những món nhặt vào kể từ lượt trước."""
    steps, items, uses, last_id, out = [], [], {}, None, 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d.get("isSidechain"):
                continue
            msg = d.get("message") or {}
            if d.get("type") == "assistant":
                usage = msg.get("usage") or {}
                ctx = sum(usage.get(k) or 0 for k in CTX_KEYS)
                if ctx and msg.get("id") != last_id:
                    steps.append({"ctx": ctx, "out": out, "items": items})
                    items, last_id, out = [], msg.get("id"), 0
                out = max(out, usage.get("output_tokens") or 0)
                for b in msg.get("content") or []:
                    if isinstance(b, dict) and b.get("type") == "tool_use":
                        uses[b.get("id")] = (b.get("name") or "?", b.get("input") or {})
            elif d.get("type") == "user":
                content = msg.get("content")
                blocks = [{"type": "text", "text": content}] if isinstance(content, str) else content or []
                for b in blocks:
                    if not isinstance(b, dict):
                        continue
                    if b.get("type") == "tool_result":
                        name, inp = uses.get(b.get("tool_use_id"), ("?", {}))
                        tool, label = describe(name, inp)
                        ranged = bool(inp.get("offset") or inp.get("limit"))
                        items.append({"tool": tool, "label": label, "w": size(b.get("content")), "ranged": ranged})
                    elif b.get("type") == "text":
                        items.append({"tool": "Tin nhắn", "label": b["text"].strip().replace("\n", " "),
                                      "w": len(b["text"]), "ranged": False})
    return steps


def attribute(steps):
    """Chia mức tăng thật của mỗi lượt cho các món theo kích thước. Trả về số ký tự/token của phiên."""
    ratios = []
    for prev, s in zip(steps, steps[1:]):
        s["rest"] = s["ctx"] - prev["ctx"] - s["out"]
        w = sum(it["w"] for it in s["items"])
        if s["rest"] > 0 and w > 500:
            ratios.append(w / s["rest"])
    ratio = max(sorted(ratios)[len(ratios) // 2], DENSEST) if ratios else 3.0
    for s in steps[1:]:
        w = sum(it["w"] for it in s["items"]) or 1
        for it in s["items"]:
            share = s["rest"] * it["w"] / w if s["rest"] > 0 else 0
            it["tok"] = min(share, it["w"] / DENSEST) if share else it["w"] / ratio
        s["system"] = max(s["rest"] - sum(it["tok"] for it in s["items"]), 0)
    return ratio


def k(n):
    return "%.1fk" % (n / 1000) if n >= 1000 else "%d" % n


def clip(s, n):
    return s if len(s) <= n else s[: n - 1] + "…"


def hints(rows, base, now):
    out = []
    for r in rows:
        tool, label, tok, count = r["tool"], r["label"], r["tok"], r["count"]
        if tool in SKIP_HINT or tok < 1500:
            continue
        if tool == "Read" and JUNK.search(label.replace("\\", "/")):
            out.append("%s: file rác → chặn trong .claude/settings.json" % clip(label, 50))
        elif tool == "Read" and count > 1:
            out.append("%s: đọc %d lần → file chưa đổi thì khỏi đọc lại" % (clip(label, 50), count))
        elif tool == "Read" and not r["ranged"]:
            out.append("%s: đọc cả file → grep trước, đọc khoảng dòng" % clip(label, 50))
        elif tool == "Bash":
            out.append("%s: output dài → | tail -n 50, cờ -q" % clip(label, 50))
        elif tool in ("Grep", "Glob"):
            out.append("%s: kết quả rộng → thu hẹp pattern, giới hạn số dòng" % clip(label, 50))
    if base and base > 40000:
        out.append("hành trang gốc %s → tắt MCP server không dùng, gọn CLAUDE.md (/gon:nen-prompt CLAUDE.md)" % k(base))
    if now > 120000:
        out.append("túi %s → lượt nào cũng tính lại chừng ấy; xong việc /clear, dở thì /gon:ban-giao" % k(now))
    return out[:6]


def main(argv):
    top, arg = 10, None
    while argv:
        a = argv.pop(0)
        if a == "--top" and argv:
            top = int(argv.pop(0))
        elif a:
            arg = a
    path = find_transcript(arg)
    steps = parse(path)
    if len(steps) < 2:
        sys.exit("Phiên còn quá ngắn để soi: " + path)
    ratio = attribute(steps)

    start = max([i for i in range(1, len(steps)) if steps[i]["ctx"] < steps[i - 1]["ctx"] * 0.7] or [0])
    window = steps[start + 1:]
    now, base = steps[-1]["ctx"], steps[start]["ctx"]

    agg = defaultdict(lambda: {"tok": 0.0, "count": 0, "ranged": False})
    for s in window:
        for it in s["items"]:
            r = agg[(it["tool"], it["label"])]
            r["tok"] += it["tok"]
            r["count"] += 1
            r["ranged"] = r["ranged"] or it["ranged"]
    rows = sorted(({"tool": t, "label": l, **v} for (t, l), v in agg.items()), key=lambda r: -r["tok"])
    picked = sum(r["tok"] for r in rows)
    by_tool = defaultdict(float)
    for r in rows:
        by_tool[r["tool"]] += r["tok"]

    print("Túi: %s token · %d lượt · %s" % (k(now), len(steps), os.path.basename(path)))
    print("  %-16s %7s  %s" % ("hành trang gốc" if not start else "sau lần nén", k(base),
                               "system prompt, tool, MCP, CLAUDE.md" if not start else "bản tóm tắt + hành trang"))
    print("  %-16s %7s  %s" % ("đồ nhặt vào", "~" + k(picked), "kết quả tool, tin nhắn"))
    print("  %-16s %7s" % ("Claude viết ra", k(sum(s["out"] for s in window))))
    print("  %-16s %7s  %s" % ("hệ thống chèn", "~" + k(sum(s["system"] for s in window)), "nhắc nhở, danh sách tool/skill"))
    if rows:
        print("Nặng nhất:")
        for r in rows[:top]:
            times = " ×%d" % r["count"] if r["count"] > 1 else ""
            print("  %7s  %-9s %s%s" % ("~" + k(r["tok"]), clip(r["tool"], 9), clip(r["label"], 60), times))
        print("Theo loại: " + " · ".join("%s %d%%" % (t, 100 * v / picked) for t, v in
                                        sorted(by_tool.items(), key=lambda x: -x[1])[:5] if picked))
    tips = hints(rows, base if not start else None, now)
    if tips:
        print("Gợi ý:")
        for t in tips:
            print("  - " + t)
    print("(~ ước lượng; phiên này ~%.1f ký tự/token)" % ratio)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main(sys.argv[1:])
