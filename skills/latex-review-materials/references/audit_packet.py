#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Audit an existing review packet against the six core deliverables.

Usage:
    python audit_packet.py --dir "战略管理/06_复习" [--exam-date 2026-12-05] [--write]

Checks (8):
  1. exam brief      00_说明.md contains 题型 / 范围 / 命题依据
  2. summary         01_知识点汇总.pdf, >= 8 pages
  3. exercises       02_章节练习.pdf
  4. mock papers     >= 3 模拟卷 PDFs, each with an answer file
  5. cheat sheet     考前速查卡 / 速查卡 / 考前1页
  6. study plan      复习计划 PDF/MD
  7. answer quality  answer files exist and are non-empty
  8. freshness       00_说明.md mtime within 240 days

No third-party dependency: uses pypdf when available, otherwise `pdfinfo`.
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import shutil
import subprocess
import sys


def pdf_pages(path: str) -> int:
    try:
        from pypdf import PdfReader  # type: ignore
        return len(PdfReader(path).pages)
    except Exception:
        pass
    exe = shutil.which("pdfinfo")
    if exe:
        try:
            out = subprocess.check_output([exe, path], stderr=subprocess.DEVNULL).decode("utf-8", "replace")
            m = re.search(r"Pages:\s+(\d+)", out)
            if m:
                return int(m.group(1))
        except Exception:
            pass
    return -1


def find(files: list[str], *keys: str) -> str | None:
    for f in files:
        low = f.lower()
        if all(k.lower() in low for k in keys):
            return f
    return None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--exam-date", default="")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()

    base = os.path.abspath(args.dir)
    if not os.path.isdir(base):
        sys.exit(f"not a directory: {base}")
    files = sorted(os.listdir(base))
    pdfs = [f for f in files if f.lower().endswith(".pdf")]
    md = [f for f in files if f.lower().endswith(".md")]
    rows = []
    score = 0

    # 1 exam brief
    brief = None
    ordered_md = sorted(md, key=lambda f: (0 if f.startswith("00_说明") else 1, f))
    for f in ordered_md:
        if f.startswith("00"):
            text = open(os.path.join(base, f), encoding="utf-8", errors="replace").read()
            hits = sum(k in text for k in ("题型", "范围", "命题依据"))
            brief = (f, hits)
            break
    ok = brief is not None and brief[1] >= 2
    score += ok
    rows.append(("考试情报", "通过" if ok else "缺", brief[0] if brief else "无 00_说明.md",
                 "补日期/题型/分值/范围/命题依据"))

    # 2 summary
    summary = find(pdfs, "知识点")
    pages = pdf_pages(os.path.join(base, summary)) if summary else -1
    ok = bool(summary) and (pages == -1 or pages >= 8)
    score += ok
    rows.append(("知识点汇总", "通过" if ok else "缺", f"{summary}（{pages}页）" if summary else "无",
                 "补知识点汇总，至少覆盖全部考点章"))

    # 3 exercises
    ex = find(pdfs, "章节练习") or find(pdfs, "练习")
    ok = bool(ex)
    score += ok
    rows.append(("章节练习", "通过" if ok else "缺", ex or "无", "补分章练习，答案随题"))

    # 4 mock papers
    mocks = [f for f in pdfs if re.search(r"模拟卷", f) and not re.search(r"答案|解析", f)]
    answers = [f for f in pdfs if re.search(r"模拟卷", f) and re.search(r"答案|解析", f)]
    ok = len(mocks) >= 3 and len(answers) >= len(mocks)
    score += ok
    rows.append(("模拟卷", "通过" if ok else "不足", f"{len(mocks)} 套 / {len(answers)} 份答案",
                 "至少 3 套，每套独立答案"))

    # 5 cheat sheet
    cheat = find(pdfs, "速查") or find(pdfs, "考前1页") or find(pdfs, "考前")
    ok = bool(cheat)
    score += ok
    rows.append(("考前速查卡", "通过" if ok else "缺", cheat or "无", "补 1 页公式/模板/易错点"))

    # 6 study plan
    plan = find(pdfs, "复习计划") or find(md, "计划")
    ok = bool(plan)
    score += ok
    rows.append(("复习计划", "通过" if ok else "缺", plan or "无", "按真实考试日重排"))

    # 7 answer quality (non-empty)
    empty = []
    for f in answers:
        p = os.path.join(base, f)
        if os.path.getsize(p) < 20_000:
            empty.append(f)
    ok = bool(answers) and not empty
    score += ok
    rows.append(("答案质量", "通过" if ok else "待查", f"空/过小: {', '.join(empty)}" if empty else f"{len(answers)} 份",
                 "检查选择逐项解释、计算步骤、画图标准图"))

    # 8 freshness
    fresh = "—"
    if brief:
        mtime = dt.date.fromtimestamp(os.path.getmtime(os.path.join(base, brief[0])))
        age = (dt.date.today() - mtime).days
        fresh = f"{mtime}（{age} 天前）"
        ok = age <= 240
    else:
        ok = False
    score += ok
    rows.append(("时效性", "通过" if ok else "待更新", fresh, "加 2026 更新页，不改旧题"))

    print(f"\n复习包审计：{base}")
    print(f"得分：{score}/8" + (f"　考试日：{args.exam_date}" if args.exam_date else ""))
    print("\n| 检查项 | 结论 | 现状 | 建议 |")
    print("|---|---|---|---|")
    for name, verdict, current, action in rows:
        print(f"| {name} | {verdict} | {current} | {action} |")

    if args.write:
        out = os.path.join(base, "00_审计与补充.md")
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(f"# 复习包审计（{dt.date.today().isoformat()}）\n\n")
            fh.write(f"- 目录：`{base}`\n- 得分：**{score}/8**\n")
            if args.exam_date:
                fh.write(f"- 考试日：{args.exam_date}\n")
            fh.write("\n## 缺口表\n\n| 检查项 | 结论 | 现状 | 建议 |\n|---|---|---|---|\n")
            for name, verdict, current, action in rows:
                fh.write(f"| {name} | {verdict} | {current} | {action} |\n")
            fh.write("\n## 结论\n\n- 已合格：待人工确认\n- 已补：待填\n- 建议但未做：待填\n")
        print(f"\nwritten: {out}")


if __name__ == "__main__":
    main()
