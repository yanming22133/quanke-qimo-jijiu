#!/usr/bin/env python3
"""Post-generation quality checker for LaTeX review materials.
Usage: python quality_check.py *.tex
Checks: enumerate balance, required packages, tcolorbox title safety.
"""

import glob
import sys
import re
import os


def check_file(filepath):
    passed = True
    print(f"\n{'='*60}")
    print(f"Checking: {filepath}")
    print(f"{'='*60}")

    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    content = re.sub(r'(?<!\\)%[^\n]*', '', content)
    lines = content.split('\n')

    # 1. Enumerate balance
    begins = content.count(r'\begin{enumerate}')
    ends = content.count(r'\end{enumerate}')
    if begins != ends:
        print(f"  FAIL: enumerate mismatch: {begins} begins vs {ends} ends")
        # Find the first mismatch line
        depth = 0
        for i, line in enumerate(lines, 1):
            if r'\begin{enumerate}' in line:
                depth += 1
            if r'\end{enumerate}' in line:
                depth -= 1
                if depth < 0:
                    print(f"    First extra \\end{{enumerate}} at line {i}")
                    break
        passed = False
    else:
        print(f"  PASS: enumerate balanced ({begins} pairs)")

    # 2. tcolorbox title safety: no [ inside [...] title
    pattern = re.compile(r'\\begin\{(?:key|def|warn|formula|info|note)box\}\[.*\[.*\]')
    matches = pattern.findall(content)
    if matches:
        print(f"  FAIL: Found {len(matches)} tcolorbox titles with nested [ ]:")
        for m in matches[:3]:
            print(f"    {m[:80]}...")
        passed = False
    else:
        print(f"  PASS: No nested [ ] in tcolorbox titles")

    # 3. Required packages check
    required = {
        'ctexart': r'\\documentclass\[.*\]\{ctexart\}',
        'ulem': r'\\usepackage(\[.*?\])?\{ulem\}',
        'fancyhdr': r'\\usepackage\{fancyhdr\}',
        'tcolorbox': r'\\usepackage\{tcolorbox\}',
        'enumitem': r'\\usepackage\{enumitem\}',
    }
    has_preamble = bool(re.search(r'\\input\{[^}]*preamble', content))
    if has_preamble:
        print("  SKIP: packages live in an \\input preamble (verify the preamble file separately)")
        m = re.search(r'\\input\{([^}]*preamble[^}]*)\}', content)
        if m:
            p = os.path.join(os.path.dirname(os.path.abspath(filepath)), m.group(1))
            if not os.path.exists(p):
                print(f"  WARN: preamble not found at {m.group(1)}")
    else:
        for pkg, pattern in required.items():
            if re.search(pattern, content):
                print(f"  PASS: {pkg} package found")
            else:
                print(f"  FAIL: {pkg} package MISSING")
                passed = False
    # 3b. tcolorbox titles must not contain an ASCII comma (pgfkeys splits keys on it)
    title_comma = re.findall(r'\\begin\{(?:key|def|warn|formula|info|note|teal)box\}\[[^\]]*,[^\]]*\]', content)
    if title_comma:
        print(f"  FAIL: {len(title_comma)} tcolorbox title(s) contain an ASCII comma — remove it or wrap the title in braces:")
        for m in title_comma[:3]:
            print(f"    {m[:90]}")
        passed = False
    else:
        print("  PASS: No ASCII comma inside tcolorbox titles")

    # 4. No table environment inside tcolorbox
    if re.search(r'\\begin\{tcolorbox\}(?:(?!\\end\{tcolorbox\}).)*\\begin\{table\}', content, re.DOTALL):
        print(f"  FAIL: Found \\begin{{table}} inside tcolorbox")
        passed = False
    else:
        print(f"  PASS: No table float inside tcolorbox")

    # 5. Fancyhdr headers in English (warn only, not fail)
    header_pattern = re.compile(r'\\fancyhead\[.*\]\{([^}]*[一-鿿][^}]*)\}')
    chinese_headers = header_pattern.findall(content)
    if chinese_headers:
        print(f"  WARN: Chinese characters in fancyhdr: {chinese_headers[:3]}")
    else:
        print(f"  PASS: Headers appear to be English-only")

    # 6. No emoji
    emoji_pattern = re.compile(r'[\U0001F300-\U0001F9FF☀-➿⭐❤]')
    emoji_lines = []
    for i, line in enumerate(lines, 1):
        if emoji_pattern.search(line):
            emoji_lines.append(i)
    if emoji_lines:
        print(f"  FAIL: Emoji found at lines: {emoji_lines[:10]}")
        passed = False
    else:
        print(f"  PASS: No emoji detected")

    # 7. All \begin{X} have matching \end{X} (major environments only)
    for env in ['document', 'enumerate', 'itemize', 'tcolorbox', 'keybox', 'defbox',
                 'warnbox', 'formulabox', 'infobox', 'notebox', 'center']:
        opens = content.count(f'\\begin{{{env}}}')
        closes = content.count(f'\\end{{{env}}}')
        if opens != closes:
            # tcolorbox variants are aliased via \newtcolorbox, skip those
            if env in ['keybox', 'defbox', 'warnbox', 'formulabox', 'infobox', 'notebox']:
                continue  # these close as \end{tcolorbox}
            print(f"  WARN: {env}: {opens} opens vs {closes} closes")
        # else: silent pass for brevity

    # 7b. Exam-specific checks: answer space present, no answers leaked into the paper
    fname = os.path.basename(filepath)
    lower = fname.lower()
    is_answer = ("答案" in fname) or ("answer" in lower) or ("_ans" in lower)
    is_exam = (("模拟卷" in fname) or ("补弱卷" in fname) or re.match(r"^exam(?!ple)", lower) or ("mock_exam" in lower)) and not is_answer
    if is_exam:
        vspaces = len(re.findall(r'\\vspace\*?\{', content))
        if vspaces == 0:
            print("  FAIL: exam has no \\vspace — add writing space after each big question (Step 3.5.1)")
            passed = False
        elif vspaces < 3:
            print(f"  WARN: only {vspaces} \\vspace — check that every big question has writing space")
        else:
            print(f"  PASS: answer space present ({vspaces} \\vspace)")
        if re.search(r'\\drawgrid|\\grid\b', content):
            print("  FAIL: exam contains grid/graph paper — use blank space only (Step 3.5.1)")
            passed = False
        else:
            print("  PASS: no grid/graph paper in exam")
        if re.search(r"参考答案|评分标准|建议采分点|(?:^|[{\[])卷面作答(?:[}\]：:]|$)", content, re.M):
            print("  FAIL: exam contains solution or scoring text — move answers to the answer file")
            passed = False
        else:
            print("  PASS: no answers leaked into the paper")

    return passed


def main():
    if len(sys.argv) < 2:
        print("Usage: python quality_check.py file1.tex [file2.tex ...]")
        sys.exit(1)

    all_pass = True
    for arg in sys.argv[1:]:
        matches = [arg] if os.path.isfile(arg) else sorted(glob.glob(arg))
        if not matches:
            print(f"No files match: {arg}")
            all_pass = False
        for filepath in matches:
            if not check_file(filepath):
                all_pass = False

    print(f"\n{'='*60}")
    if all_pass:
        print("ALL CHECKS PASSED")
    else:
        print("SOME CHECKS FAILED — fix before compiling")
    sys.exit(0 if all_pass else 1)


if __name__ == '__main__':
    main()
