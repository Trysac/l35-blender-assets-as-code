#!/usr/bin/env python3
"""Checks (and with --fix repairs) devlog/*.jsonl: every line must be valid devlog.v1 JSON.

The repair doubles stray backslashes (a shell layer sometimes eats one of `\\`), which is the only
corruption seen so far (devlog E005/E007).
Usage: python -I tools/devlog-lint.py [--fix]
"""

import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
STRAY = re.compile(r'\\(?!["\\/bfnrtu])')
REQUIRED = {
    "session": ["id", "start", "end", "minutes"],
    "error": ["id", "at", "category", "detected_by", "minutes_to_fix"],
    "phase": ["phase", "start", "end"],
    "ci": ["at", "target", "conclusion"],
}


def main() -> int:
    fix = "--fix" in sys.argv
    bad = 0
    for f in sorted((ROOT / "devlog").glob("*.jsonl")):
        lines, changed = [], False
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                repaired = STRAY.sub(r"\\\\", line)
                try:
                    obj = json.loads(repaired)
                except json.JSONDecodeError as e:
                    print(f"{f.name}:{n}: invalid JSON ({e})")
                    bad += 1
                    lines.append(line)
                    continue
                if fix:
                    line, changed = repaired, True
                else:
                    print(f"{f.name}:{n}: stray backslash (run with --fix)")
                    bad += 1
            kind = obj.get("type")
            for k in REQUIRED.get(kind, []):
                if k not in obj:
                    print(f"{f.name}:{n}: {kind} without '{k}'")
                    bad += 1
            lines.append(line)
        if changed:
            f.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
            print(f"repaired {f.name}")
    print("devlog: ok" if not bad else f"devlog: {bad} problem(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
