#!/usr/bin/env python3
"""Phân tích ngữ cảnh: thành phần nào chiếm bao nhiêu token trong một phiên Claude Code.

Dùng:
  python3 ngu_canh.py [session-id | file.jsonl] [--top N]   phân rã một phiên (mặc định: phiên mới nhất)
  python3 ngu_canh.py --ds [N]                              liệt kê N phiên gần nhất của thư mục hiện tại
  python3 ngu_canh.py --so-sanh A B                         so sánh hai phiên (id hoặc đường dẫn)

Số tổng lấy từ usage thật mà API trả về mỗi lượt. Số của từng mục là ước lượng:
mức tăng ngữ cảnh thật của mỗi lượt được phân bổ cho các mục đầu vào của lượt đó theo kích thước.
"""
import glob
import json
import os
import re
import sys
import time
from collections import defaultdict

CTX_KEYS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")
DENSEST = 1.2  # ký tự/token tối thiểu; phần vượt quá tính cho nội dung hệ thống chèn
GENERATED = re.compile(r"node_modules/|/dist/|/build/|/target/|\.min\.(js|css)$|\.map$|\.lock$|-lock\.(json|yaml)$|\.log$")
SKIP_HINT = ("Edit", "Write", "MultiEdit", "NotebookEdit", "TodoWrite")


def project_files():
    root = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude"), "projects")
    slug = re.sub(r"[^A-Za-z0-9]", "-", os.getcwd())
    files = glob.glob(os.path.join(root, slug, "*.jsonl")) or glob.glob(os.path.join(root, "*", "*.jsonl"))
    return root, files


def find_transcript(arg):
    if arg and arg.endswith(".jsonl"):
        return arg
    root, files = project_files()
    if arg:
        hits = glob.glob(os.path.join(root, "*", arg + ".jsonl"))
        if hits:
            return hits[0]
        sys.exit("Không thấy phiên " + arg)
    if not files:
        sys.exit("Không thấy transcript nào trong " + root)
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
    """Mỗi lượt gọi model là một bước: usage thật + các mục đầu vào kể từ lượt trước."""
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
                parts = [usage.get(k) or 0 for k in CTX_KEYS]
                if sum(parts) and msg.get("id") != last_id:
                    steps.append({"ctx": sum(parts), "u": parts, "out": out, "items": items})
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
    if steps:
        steps[-1]["tail"] = out  # output của lượt cuối, chưa có lượt nào sau để ghi nhận
    return steps


def attribute(steps):
    """Phân bổ mức tăng ngữ cảnh thật của mỗi lượt cho các mục theo kích thước. Trả về số ký tự/token của phiên."""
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
    if abs(n) >= 1e6:
        return "%.2fM" % (n / 1e6)
    return "%.1fk" % (n / 1000) if abs(n) >= 1000 else "%d" % n


def clip(s, n):
    return s if len(s) <= n else s[: n - 1] + "…"


def hints(rows, base, now):
    out = []
    for r in rows:
        tool, label, tok, count = r["tool"], r["label"], r["tok"], r["count"]
        if tool in SKIP_HINT or tok < 1500:
            continue
        if tool == "Read" and GENERATED.search(label.replace("\\", "/")):
            out.append("%s: file sinh tự động → deny trong .claude/settings.json" % clip(label, 50))
        elif tool == "Read" and count > 1:
            out.append("%s: đọc %d lần → bỏ re-read khi file chưa đổi" % (clip(label, 50), count))
        elif tool == "Read" and not r["ranged"]:
            out.append("%s: đọc cả file → grep trước, đọc theo khoảng dòng" % clip(label, 50))
        elif tool == "Bash":
            out.append("%s: output dài → | tail -n 50, cờ -q" % clip(label, 50))
        elif tool in ("Grep", "Glob"):
            out.append("%s: kết quả rộng → thu hẹp pattern, giới hạn số dòng" % clip(label, 50))
    if base and base > 40000:
        out.append("nền %s → tắt MCP server không dùng, rút gọn CLAUDE.md (/gon:nen-prompt CLAUDE.md)" % k(base))
    if now > 120000:
        out.append("ngữ cảnh %s → mỗi lượt gửi lại toàn bộ; xong việc /clear, còn dở thì /compact" % k(now))
    return out[:6]


def report(path, top):
    steps = parse(path)
    if len(steps) < 2:
        sys.exit("Phiên còn quá ngắn để phân tích: " + path)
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

    print("Ngữ cảnh: %s token · %d lượt · %s" % (k(now), len(steps), os.path.basename(path)))
    print("  %-14s %7s  %s" % ("nền" if not start else "sau compact", k(base),
                               "system prompt, tool, MCP, CLAUDE.md" if not start else "bản tóm tắt + nền"))
    print("  %-14s %7s  %s" % ("đầu vào", "~" + k(picked), "tool result, tin nhắn"))
    print("  %-14s %7s" % ("output model", k(sum(s["out"] for s in window) + steps[-1].get("tail", 0))))
    print("  %-14s %7s  %s" % ("hệ thống chèn", "~" + k(sum(s["system"] for s in window)), "reminder, danh sách tool/skill"))
    if rows:
        print("Lớn nhất:")
        for r in rows[:top]:
            times = " ×%d" % r["count"] if r["count"] > 1 else ""
            print("  %7s  %-9s %s%s" % ("~" + k(r["tok"]), clip(r["tool"], 9), clip(r["label"], 60), times))
        print("Theo tool: " + " · ".join("%s %d%%" % (t, 100 * v / picked) for t, v in
                                        sorted(by_tool.items(), key=lambda x: -x[1])[:5] if picked))
    tips = hints(rows, base if not start else None, now)
    if tips:
        print("Gợi ý:")
        for t in tips:
            print("  - " + t)
    print("(~ ước lượng; phiên này ~%.1f ký tự/token)" % ratio)


def metrics(path):
    """Số liệu thật của cả phiên, không ước lượng."""
    steps = parse(path)
    if not steps:
        sys.exit("Phiên chưa có lượt gọi model nào: " + path)
    n = len(steps)
    out = sum(s["out"] for s in steps) + steps[-1].get("tail", 0)
    return [
        ("lượt", n),
        ("ngữ cảnh cuối", steps[-1]["ctx"]),
        ("nền", steps[0]["ctx"]),
        ("tăng / lượt", (steps[-1]["ctx"] - steps[0]["ctx"]) / max(n - 1, 1)),
        ("output", out),
        ("output / lượt", out / n),
        ("input đã xử lý", sum(s["ctx"] for s in steps)),
        ("  cache read", sum(s["u"][2] for s in steps)),
        ("  cache write", sum(s["u"][1] for s in steps)),
        ("  không cache", sum(s["u"][0] for s in steps)),
    ]


def compare(a, b):
    pa, pb = find_transcript(a), find_transcript(b)
    ma, mb = metrics(pa), metrics(pb)
    print("%-16s %10s %10s %8s" % ("", "A", "B", "B/A"))
    for (label, va), (_, vb) in zip(ma, mb):
        delta = "%+d%%" % round(100 * (vb - va) / va) if va else "-"
        print("%-16s %10s %10s %8s" % (label, k(va), k(vb), delta))
    print("A = %s\nB = %s" % (os.path.basename(pa), os.path.basename(pb)))
    print("(số thật từ usage của API; chỉ có ý nghĩa khi hai phiên làm cùng một việc)")


def first_prompt(path):
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            content = (d.get("message") or {}).get("content")
            if d.get("type") == "user" and isinstance(content, str) and not d.get("isMeta"):
                return content.strip().replace("\n", " ")
    return ""


def list_sessions(n):
    _, files = project_files()
    for p in sorted(files, key=os.path.getmtime, reverse=True)[:n]:
        stamp = time.strftime("%Y-%m-%d %H:%M", time.localtime(os.path.getmtime(p)))
        sid = os.path.basename(p)[:-6]
        print("%s  %s  %6s  %s" % (stamp, sid, "%dKB" % (os.path.getsize(p) // 1024), clip(first_prompt(p), 50)))


def main(argv):
    top, arg = 10, None
    while argv:
        a = argv.pop(0)
        if a == "--so-sanh":
            if len(argv) < 2:
                sys.exit("Cần hai phiên: --so-sanh A B")
            return compare(argv[0], argv[1])
        if a == "--ds":
            return list_sessions(int(argv[0]) if argv and argv[0].isdigit() else 10)
        if a == "--top" and argv:
            top = int(argv.pop(0))
        elif a:
            arg = a
    report(find_transcript(arg), top)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main(sys.argv[1:])
