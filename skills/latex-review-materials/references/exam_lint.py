#!/usr/bin/env python3
r"""Exam linter: duplicate stems across papers + item count + difficulty tags.

Usage:
    python exam_lint.py 模拟卷*.tex

Convention: put a comment tag before each item in exam files:
    % D:easy
    \item ...
Allowed tags: easy / medium / hard. Target distribution: 40/40/20 (±10).
"""
import glob
import sys
import os
import re
from difflib import SequenceMatcher


DUPLICATE_THRESHOLD = 0.85
TARGET_PERCENT = {"easy": 40, "medium": 40, "hard": 20}


def is_answer_file(path):
    name = os.path.basename(path).lower()
    return ("答案" in name) or ("answer" in name) or ("_ans" in name)


def strip_tex(s):
    s = re.sub(r"(?<!\\)%.*", " ", s)
    # Keep the actual words of emphasized stems.
    s = re.sub(r"\\(?:textbf|textit|emph|underline|uline)\s*(?=\{)", "", s)
    s = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?(?:\{[^{}]*\})?", " ", s)
    s = re.sub(r"[{}$\\_^&]", " ", s)
    s = re.sub(r"[^\w\u4e00-\u9fff]+", "", s)
    return s


# A tag belongs to the next question. Nested option lists are not questions.
TOKEN = re.compile(
    r"(?<!\\)%(?P<comment>[^\n]*)"
    r"|\\(?P<edge>begin|end)\{(?:enumerate|itemize|description)\}"
    r"|\\item\b"
)


def split_items(text):
    depth = 0
    start = None
    pending = tag = "untagged"
    for token in TOKEN.finditer(text):
        if token["comment"] is not None:
            match = re.fullmatch(r"\s*D:\s*(easy|medium|hard)\s*", token["comment"])
            if match and depth <= 1:
                pending = match[1]
        elif token["edge"] == "begin":
            depth += 1
        elif token["edge"] == "end":
            if depth == 1 and start is not None:
                yield text[start:token.start()], tag
                start = None
            depth = max(0, depth - 1)
        elif depth <= 1:
            if start is not None:
                yield text[start:token.start()], tag
            start, tag, pending = token.end(), pending, "untagged"
    if start is not None:
        yield text[start:], tag


def duplicate_pairs(items):
    # Keep the original argument order: SequenceMatcher can be asymmetric.
    for j, (path, number, stem) in enumerate(items):
        matcher = SequenceMatcher(None, "", stem)
        for i in range(j):
            other, index, previous = items[i]
            if other == path:
                continue
            matcher.set_seq1(previous)
            # Both cheap ratios are upper bounds, so this cannot drop a match.
            if (matcher.real_quick_ratio() < DUPLICATE_THRESHOLD
                    or matcher.quick_ratio() < DUPLICATE_THRESHOLD):
                continue
            ratio = matcher.ratio()
            if ratio >= DUPLICATE_THRESHOLD:
                yield other, index, path, number, ratio


def main():
    files = {}
    for arg in sys.argv[1:]:
        matches = [arg] if os.path.isfile(arg) else sorted(glob.glob(arg))
        if not matches:
            print(f"No files match: {arg}")
            return 1
        for path in matches:
            if path.lower().endswith(".tex") and not is_answer_file(path):
                files[os.path.normcase(os.path.abspath(path))] = path
    if not files:
        print("No exam .tex files given (answer files are skipped).")
        return 1

    all_items = []  # (file, index, normalized)
    problems = 0

    for path in files.values():
        with open(path, encoding="utf-8-sig") as source:
            raw_items = list(split_items(source.read()))
        tags = {"easy": 0, "medium": 0, "hard": 0, "untagged": 0}
        for i, (raw, tag) in enumerate(raw_items, 1):
            tags[tag] += 1
            norm = strip_tex(raw)
            if len(norm) >= 20:
                all_items.append((path, i, norm))
        total = len(raw_items)
        if total == 0:
            print(f"[WARN] {path}: 0 items found")
            problems += 1
            continue
        pct = ", ".join(f"{k}={tags[k]}" for k in ("easy", "medium", "hard", "untagged"))
        print(f"[OK] {os.path.basename(path)}: {total} items ({pct})")
        if tags["untagged"] > 0:
            print(f"       [WARN] {tags['untagged']} items lack a % D: tag")
        else:
            for k, target in TARGET_PERCENT.items():
                if abs(100 * tags[k] - target * total) > 10 * total:
                    print(f"       [WARN] difficulty skew: {k} = {tags[k] / total:.0%}")

    dup = 0
    for f1, n1, f2, n2, ratio in duplicate_pairs(all_items):
        dup += 1
        print(f"[DUP] {os.path.basename(f1)}#{n1} ~ {os.path.basename(f2)}#{n2}  {ratio:.2f}")
    if dup == 0:
        print(f"[OK] No cross-paper duplicates among {len(all_items)} stems (length >=20, similarity >={DUPLICATE_THRESHOLD}).")
    else:
        print(f"[WARN] {dup} duplicate pair(s) found — rewrite or change the angle.")
        problems += 1

    return 0 if problems == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
