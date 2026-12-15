#!/usr/bin/env python3
"""Build the Agensi upload: dist/gon-ngu-canh-<version>.zip with SKILL.md at the root."""
import json
import os
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "plugins", "gon", "skills", "ngu-canh")
FILES = [
    (os.path.join(SKILL, "SKILL.md"), "SKILL.md"),
    (os.path.join(SKILL, "ngu_canh.py"), "ngu_canh.py"),
    (os.path.join(ROOT, "agensi", "README.md"), "README.md"),
    (os.path.join(ROOT, "LICENSE"), "LICENSE"),
]

version = json.load(open(os.path.join(ROOT, "plugins", "gon", ".claude-plugin", "plugin.json")))["version"]
out = os.path.join(ROOT, "dist", "gon-ngu-canh-%s.zip" % version)
os.makedirs(os.path.dirname(out), exist_ok=True)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for src, name in FILES:
        info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
        info.external_attr = 0o644 << 16
        info.compress_type = zipfile.ZIP_DEFLATED
        with open(src, "rb") as f:
            z.writestr(info, f.read())
print(out)
