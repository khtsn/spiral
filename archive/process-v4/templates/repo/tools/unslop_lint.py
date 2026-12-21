#!/usr/bin/env python3
"""Checks the machine-checkable unslop rules. Exit code 1 if any finding."""
import re
import sys
from pathlib import Path

WORDS = {
    7: ["additionally", "crucial", "delve", "delves", "delving", "enhance", "enhances", "foster", "fosters",
        "landscape", "pivotal", "showcase", "showcases", "testament", "underscore", "underscores", "vibrant"],
    26: ["substrate", "wedge", "vector", "nexus", "primitive", "harness", "scaffolding", "paradigm",
         "ratchet", "north star", "flywheel"],
    31: ["utilize", "utilizes", "utilise", "leverage", "leverages", "leveraging"],
}
PHRASES = {
    5: [r"experts (believe|say|agree)", r"studies show", r"it is widely (believed|known)"],
    8: [r"\bserves as\b", r"\bstands as\b", r"\bboasts\b"],
    9: [r"\bnot (just|only) [^.]{1,60}?,? but\b"],
    20: [r"i hope this helps", r"let me know if", r"feel free to", r"happy to help"],
    22: [r"^(great|excellent|good) question", r"^you're (absolutely )?right", r"^certainly[,!]", r"^absolutely[,!]"],
    23: [r"\bin order to\b", r"it is important to note that", r"it's worth noting that", r"\bneedless to say\b"],
}
CHARS = {
    13: re.compile(r"[—–]|\s-\s|\s--\s"),
    18: re.compile(r"[\U0001F300-\U0001FAFF☀-➿]"),
    19: re.compile(r"[‘’“”]"),
}
TEXT_EXT = {".md", ".txt", ".mdx", ".rst", ".prompt"}


def lines_outside_code(path):
    in_code = False
    for n, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        if line.lstrip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        yield n, re.sub(r"`[^`]*`", "", line)


def check(path):
    found = []
    for n, line in lines_outside_code(path):
        low = line.lower()
        stripped = low.lstrip("-*#> 0123456789.|").strip()
        if re.match(r"^\s*([-*]|\d+\.)\s", line):
            line_for_dash = re.sub(r"^\s*([-*]|\d+\.)\s", "", line)
        else:
            line_for_dash = line
        for rule, words in WORDS.items():
            for w in words:
                if re.search(r"\b" + re.escape(w) + r"\b", low):
                    found.append((n, rule, w))
        for rule, pats in PHRASES.items():
            for p in pats:
                target = stripped if p.startswith("^") else low
                if re.search(p, target):
                    found.append((n, rule, p))
        for rule, rx in CHARS.items():
            text = line_for_dash if rule == 13 else line
            if rule == 13 and re.match(r"^\s*\|", line):
                continue
            if rx.search(text):
                found.append((n, rule, rx.search(text).group(0)))
    return found


def main(args):
    roots = [Path(a) for a in args] or [Path(".")]
    total = 0
    for root in roots:
        files = [root] if root.is_file() else [p for p in root.rglob("*") if p.suffix in TEXT_EXT]
        for f in sorted(files):
            for n, rule, what in check(f):
                print(f"{f}:{n}: unslop rule {rule}: {what!r}")
                total += 1
    print(f"{total} finding(s)")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
