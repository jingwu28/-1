#!/usr/bin/env python3
"""Checks the Chinese phrases: every line is well formed, no phrase is there twice, and the values
(%@, %lld…) in each translation match the English, since a wrong one would crash the app."""
import re
import sys

PATH = "Editroom/Resources/zh-Hans.lproj/Localizable.strings"
LINE = re.compile(r'"((?:[^"\\]|\\.)*)" = "((?:[^"\\]|\\.)*)";')
VALUE = re.compile(r"%(?:(\d+)\$)?(@|lld|(?:\.\d+)?f)")

problems, seen = [], set()
for number, line in enumerate(open(PATH, encoding="utf-8"), 1):
    line = line.strip()
    if not line or line.startswith("/*"):
        continue
    match = LINE.fullmatch(line)
    if not match:
        problems.append((number, "格式不对，应为 \"英文\" = \"中文\";"))
        continue
    english, chinese = match.groups()
    if english in seen:
        problems.append((number, f"重复：{english}"))
    seen.add(english)
    wanted = [kind for _, kind in VALUE.findall(english.replace("%%", ""))]
    for i, (place, kind) in enumerate(VALUE.findall(chinese.replace("%%", ""))):
        at = int(place) - 1 if place else i
        if at >= len(wanted) or wanted[at] != kind:
            problems.append((number, f"变量和英文对不上：{chinese}"))

for number, what in problems:
    print(f"::error file={PATH},line={number}::{what}")
print(f"{len(seen)} 条，{len(problems)} 个问题")
sys.exit(bool(problems))
