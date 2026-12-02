#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Multi-exam study planner.

Reads a JSON exam/topic profile, produces a day-by-day cross-course plan:
    考试日历.md / 复习总计划.md / 今日看板.md / plan.json /
    复习总计划.tex / exam_schedule.ics

No third-party dependencies. Python 3.9+.

Usage:
    python make_multi_plan.py --input exams.json --out 00_总控
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
from collections import defaultdict

WEEKDAYS = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
STATUS_LABEL = {
    "packet_ready": "复习包已就绪",
    "partial": "资料不全",
    "none": "无复习包",
}
STATUS_NEED = {"packet_ready": 14.0, "partial": 20.0, "none": 24.0}
STATUS_CAP = {"packet_ready": 4.0, "partial": 3.5, "none": 3.5}
STATUS_FACTOR = {"packet_ready": 1.0, "partial": 1.08, "none": 1.15}


def parse_date(value: str) -> dt.date:
    return dt.datetime.strptime(value, "%Y-%m-%d").date()


def load_profile(path: str) -> dict:
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    meta = data.setdefault("meta", {})
    if "today" not in meta:
        meta["today"] = dt.date.today().isoformat()
    meta.setdefault("daily_hours", 6.0)
    meta.setdefault("weekend_hours", meta["daily_hours"])
    meta.setdefault("blocks", ["上午", "下午", "晚上"])
    meta.setdefault("buffer", 0.9)
    for exam in data.get("exams", []):
        exam.setdefault("status", "partial")
        exam.setdefault("credits", 3)
        exam.setdefault("priority", 1.0)
        exam.setdefault("mocks", 0)
        exam.setdefault("topics", [])
        exam.setdefault("est_hours", 0)
        exam.setdefault("duration_min", 120)
        exam.setdefault("start", "09:00")
        # derived
        if exam["est_hours"]:
            need = float(exam["est_hours"])
        elif exam["topics"]:
            need = sum(float(t.get("hours", 1.0)) for t in exam["topics"])
        else:
            need = STATUS_NEED[exam["status"]]
        exam["need_hours"] = round(need * float(exam["priority"]), 2)
        exam["daily_cap"] = STATUS_CAP[exam["status"]]
        exam["date_obj"] = parse_date(exam["date"])
        exam["days_left"] = (exam["date_obj"] - parse_date(meta["today"])).days
        exam["latest_start"] = exam["date_obj"] - dt.timedelta(
            days=max(1, math.ceil(exam["need_hours"] / exam["daily_cap"])) + 1
        )
        exam["remaining"] = exam["need_hours"]
        exam["done"] = 0.0
        exam["topic_queue"] = []
        if exam["topics"]:
            raw_total = sum(float(t.get("hours", 1.0)) for t in exam["topics"]) or 1.0
            scale = exam["need_hours"] / raw_total
            exam["topic_queue"] = [
                {"name": t.get("name", ""), "remaining": round(float(t.get("hours", 1.0)) * scale, 2),
                 "total": round(float(t.get("hours", 1.0)) * scale, 2), "level": t.get("level", "yellow")}
                for t in exam["topics"]
            ]
    data["exams"].sort(key=lambda e: (e["date_obj"], e["start"]))
    return data


def daily_budget(meta: dict, day: dt.date) -> float:
    base = float(meta["weekend_hours"] if day.weekday() >= 5 else meta["daily_hours"])
    return base * float(meta["buffer"])


def exam_on(data: dict, day: dt.date):
    return [e for e in data["exams"] if e["date_obj"] == day]


def nearest_exam(data: dict, day: dt.date):
    upcoming = [e for e in data["exams"] if e["date_obj"] >= day]
    return min(upcoming, key=lambda e: e["date_obj"]) if upcoming else None


def current_topic(exam: dict):
    for t in exam.get("topic_queue", []):
        if t["remaining"] > 0.05:
            return t
    return None


def consume_topics(exam: dict, take: float):
    left = take
    names = []
    while left > 0.05:
        t = current_topic(exam)
        if not t:
            break
        use = min(left, t["remaining"])
        t["remaining"] = round(t["remaining"] - use, 2)
        left -= use
        if t["name"] and t["name"] not in names:
            names.append(t["name"])
    return names


def task_label(exam: dict, take: float, progress: float, days_left: int,
               prefix_override: str | None = None) -> str:
    topic = current_topic(exam)
    continued = bool(topic and topic["remaining"] < topic["total"] - 0.05)
    names = consume_topics(exam, take)
    if not names and topic:
        names = [topic["name"]]
    label = " / ".join(names) if names else "综合复习"
    if prefix_override:
        prefix = prefix_override
    elif days_left <= 1:
        prefix = "D-1 回炉"
    elif progress < 0.30:
        prefix = "精读"
    elif progress < 0.60:
        prefix = "刷题"
    elif progress < 0.82:
        prefix = "模拟"
    else:
        prefix = "回炉"
    suffix = "（续）" if continued else ""
    return f"{prefix}：{label}{suffix}"


def schedule(data: dict) -> tuple[list[dict], list[str]]:
    meta = data["meta"]
    today = parse_date(meta["today"])
    last_day = max(e["date_obj"] for e in data["exams"])
    days = []
    warnings = []
    day = today
    while day <= last_day:
        rows = []
        exams_today = exam_on(data, day)
        if exams_today:
            # Exam day: keep a short pre-exam pass, and use the free half-day
            # after a morning/early-afternoon exam for the next course.
            for exam in exams_today:
                start_h = int(exam["start"].split(":")[0])
                # morning / early-afternoon exams leave little time; late exams
                # leave the whole morning for a final pass.
                pre_blocks = 2 if start_h >= 17 else 1 if start_h >= 13 else 0
                for _ in range(pre_blocks):
                    take = min(2.0, exam["remaining"])
                    if take <= 0.01:
                        take = 0.0
                    progress = exam["done"] / exam["need_hours"]
                    exam["remaining"] = round(exam["remaining"] - take, 2)
                    exam["done"] = round(exam["done"] + take, 2)
                    exam["last_study"] = day
                    rows.append({
                        "course": exam["name"],
                        "task": "考前最后一遍：错题 + 答题模板",
                        "hours": round(take if take > 0.05 else 1.5, 2),
                        "kind": "study",
                        "exam_id": exam["id"],
                        "days_left": 0,
                    })
                end_min = start_h * 60 + int(exam["start"].split(":")[1]) + int(exam["duration_min"])
                end_h = end_min / 60.0
                rows.append({
                    "course": exam["name"],
                    "task": "考前最后一遍：错题 + 答题模板",
                    "hours": 0.5,
                    "kind": "exam",
                })
                # free blocks after the exam
                if end_h <= 12.5:
                    free_blocks = 2
                elif end_h <= 15.5:
                    free_blocks = 1
                elif end_h <= 19.0:
                    free_blocks = 0
                else:
                    free_blocks = 0
                # If another exam is tomorrow morning, the evening after this
                # exam must go to that course, even when it is already late.
                if end_h <= 19.0 and any(e["date_obj"] == day + dt.timedelta(days=1)
                                         for e in data["exams"]):
                    free_blocks = max(free_blocks, 1)
                for _ in range(free_blocks):
                    nxt = next((e for e in data["exams"]
                                if e["date_obj"] > day and e["remaining"] > 0.01), None)
                    if nxt:
                        take = min(1.8, nxt["remaining"])
                        progress = nxt["done"] / nxt["need_hours"]
                        nxt["remaining"] = round(nxt["remaining"] - take, 2)
                        nxt["done"] = round(nxt["done"] + take, 2)
                        nxt["last_study"] = day
                        rows.append({
                            "course": nxt["name"],
                            "task": task_label(nxt, take, progress, (nxt["date_obj"] - day).days, "考后轻量推进"),
                            "hours": round(take, 2),
                            "kind": "study",
                            "exam_id": nxt["id"],
                            "days_left": (nxt["date_obj"] - day).days,
                        })
                    else:
                        rows.append({"course": "—", "task": "考后休息 / 复盘", "hours": 1.5, "kind": "free"})
            days.append({"date": day, "rows": rows, "exam_day": True})
            day += dt.timedelta(days=1)
            continue

        budget = daily_budget(meta, day)
        n_blocks = len(meta["blocks"])
        block_hours = round(budget / n_blocks, 2)
        day_alloc = defaultdict(float)

        # D-1 is review-only: the whole day belongs to tomorrow's exam,
        # even when the nominal study quota has already been met.
        d1_exams = [e for e in data["exams"]
                    if e["date_obj"] == day + dt.timedelta(days=1)]
        if d1_exams:
            ex = min(d1_exams, key=lambda e: e["start"])
            for block_name in meta["blocks"]:
                take = min(block_hours, max(0.0, ex["remaining"]))
                rows.append({
                    "course": ex["name"],
                    "task": "D-1 回炉：全科错题 + 速查卡 + 答题模板",
                    "hours": round(take if take > 0.05 else 1.5, 2),
                    "kind": "study",
                    "exam_id": ex["id"],
                    "days_left": 1,
                })
                if take > 0.05:
                    ex["remaining"] = round(ex["remaining"] - take, 2)
                    ex["done"] = round(ex["done"] + take, 2)
                    ex["last_study"] = day
            days.append({"date": day, "rows": rows, "exam_day": False})
            day += dt.timedelta(days=1)
            continue

        def rank(enforce_cap: bool):
            out = []
            for exam in data["exams"]:
                if exam["date_obj"] <= day or exam["remaining"] <= 0.01:
                    continue
                days_left = (exam["date_obj"] - day).days
                progress = exam["done"] / exam["need_hours"] if exam["need_hours"] else 1.0
                pressure = (exam["remaining"] / exam["need_hours"]) / max(1.0, days_left)
                near = 2.4 if days_left <= 2 else 1.7 if days_left <= 3 else 1.0
                hard = 2.6 if day >= exam["latest_start"] else 1.0
                score = pressure * near * hard * STATUS_FACTOR[exam["status"]]
                if enforce_cap:
                    cap = exam["daily_cap"] if days_left > 1 else 6.0
                    if day_alloc[exam["id"]] + block_hours > cap + 0.8:
                        continue
                out.append((score, exam))
            return out

        for block_i, block_name in enumerate(meta["blocks"]):
            candidates = rank(True) or rank(False)
            if not candidates:
                rows.append({"course": "—", "task": "机动 / 补进度 / 休息", "hours": block_hours, "kind": "free"})
                continue
            candidates.sort(key=lambda x: (-x[0], x[1]["date_obj"]))
            _, exam = candidates[0]
            take = min(block_hours, exam["remaining"])
            if take <= 0.01:
                rows.append({"course": "—", "task": "机动 / 补进度 / 休息", "hours": block_hours, "kind": "free"})
                continue
            progress = exam["done"] / exam["need_hours"]
            days_left = (exam["date_obj"] - day).days
            rows.append({
                "course": exam["name"],
                "task": task_label(exam, take, progress, days_left),
                "hours": round(take, 2),
                "kind": "study",
                "exam_id": exam["id"],
                "days_left": days_left,
            })
            exam["remaining"] = round(exam["remaining"] - take, 2)
            exam["done"] = round(exam["done"] + take, 2)
            exam["last_study"] = day
            day_alloc[exam["id"]] += take

        days.append({"date": day, "rows": rows, "exam_day": False})
        day += dt.timedelta(days=1)

    # checks
    for exam in data["exams"]:
        if exam["remaining"] > 0.5:
            warnings.append(
                f"{exam['name']} 还差 {exam['remaining']:.1f}h 未排完（考试 {exam['date']}）。"
                "建议降低目标或压缩非重点章节。"
            )
        finish = exam.get("last_study")
        if exam["remaining"] > 0.5 and finish and (exam["date_obj"] - finish).days < 1:
            warnings.append(f"{exam['name']} 直到考前一天仍在学新内容，风险高。")
    ordered = data["exams"]
    for a, b in zip(ordered, ordered[1:]):
        gap = (b["date_obj"] - a["date_obj"]).days
        if gap <= 1:
            warnings.append(
                f"{a['name']}（{a['date']}）与 {b['name']}（{b['date']}）背靠背，"
                f"必须在 {a['date']} 前完成 {b['name']} 的核心一轮。"
            )
    return days, warnings


def fmt_hours(x: float) -> str:
    return f"{x:g}h"


def write_calendar(data: dict, out: str) -> None:
    meta = data["meta"]
    today = parse_date(meta["today"])
    lines = ["# 考试日历与倒计时", "", f"生成日期：{today.isoformat()}　｜　每日预算："
             f"{meta['daily_hours']}h（周末 {meta['weekend_hours']}h）× {meta['buffer']:.0%} 缓冲", "",
             "| 考试 | 日期 | 星期 | 时间 | 地点 | 剩余天数 | 资料状态 | 需要学时 |",
             "|---|---|---|---|---|---|---|---|"]
    for e in data["exams"]:
        lines.append(
            f"| {e['name']} | {e['date']} | {WEEKDAYS[e['date_obj'].weekday()]} | "
            f"{e['start']} | {e.get('room','')} | D-{max(0,e['days_left'])} | "
            f"{STATUS_LABEL[e['status']]} | {e['need_hours']:g}h |"
        )
    lines += ["", "## 关键提醒", ""]
    if data["exams"]:
        first = data["exams"][0]
        lines.append(f"- 最近一场：**{first['name']}**，{first['date']} {first['start']}，"
                     f"还有 **{max(0,first['days_left'])} 天**。")
    for a, b in zip(data["exams"], data["exams"][1:]):
        gap = (b["date_obj"] - a["date_obj"]).days
        if gap <= 1:
            lines.append(f"- ⚠ **背靠背**：{a['name']} → {b['name']} 只隔 {gap} 天，"
                         f"后者必须提前完成核心一轮。")
    with open(os.path.join(out, "考试日历.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


def write_plan(data: dict, days: list[dict], warnings: list[str], out: str) -> None:
    meta = data["meta"]
    lines = ["# 全科复习总计划", "",
             f"- 起止：{meta['today']} → {data['exams'][-1]['date']}",
             f"- 每日预算：{meta['daily_hours']}h（周末 {meta['weekend_hours']}h），按 {meta['buffer']:.0%} 折算",
             "- 时间块：上午 08:30–10:45｜下午 14:00–16:15｜晚上 19:30–21:45（按每块时长微调）",
             f"- 生成方式：`make_multi_plan.py`（可改 exams.json 后重跑）", "",
             "## 总览", "",
             "| 课程 | 考试 | 需要 | 已排 | 差距 | 完成日 | 风险 |",
             "|---|---|---|---|---|---|---|"]
    for e in data["exams"]:
        finish = e.get("last_study")
        risk = "低"
        if e["remaining"] > 0.5:
            risk = "高（排不完）"
        elif finish and (e["date_obj"] - finish).days < 1:
            risk = "高（压线）"
        elif finish and (e["date_obj"] - finish).days == 1:
            risk = "中（D-1 回炉）"
        elif (e["date_obj"] - (finish or e["date_obj"])).days < 2:
            risk = "中"
        lines.append(
            f"| {e['name']} | {e['date']} | {e['need_hours']:g}h | {e['done']:g}h | "
            f"{e['remaining']:g}h | {finish.isoformat() if finish else '—'} | {risk} |"
        )
    lines += ["", "## 逐日安排", "",
              "| 日期 | 星期 | 倒计时 | " + " | ".join(meta["blocks"]) + " |",
              "|---|---|---|" + "---|" * len(meta["blocks"])]
    for d in days:
        day = d["date"]
        near = nearest_exam(data, day)
        countdown = f"{near['name']} D-{(near['date_obj']-day).days}" if near else "—"
        cells = []
        for row in d["rows"]:
            if row["kind"] == "exam":
                cells.append(f"**{row['course']} 考试**（{row['task']}）")
            elif row["kind"] == "free":
                cells.append("机动 / 补进度")
            else:
                cells.append(f"{row['course']}｜{row['task']}（{fmt_hours(row['hours'])}）")
        while len(cells) < len(meta["blocks"]):
            cells.append("—")
        lines.append(f"| {day.isoformat()} | {WEEKDAYS[day.weekday()]} | {countdown} | " + " | ".join(cells) + " |")
    lines += ["", "## 风险与调整", ""]
    if warnings:
        lines += [f"- {w}" for w in warnings]
    else:
        lines.append("- 当前参数下无硬冲突。")
    lines += ["", "## 使用规则", "",
              "1. 每天先做“今日看板”的三块任务，完成后再机动；不要按心情换科。",
              "2. 任何一科连续两天为 0，次日强制补 1 块，否则后期必然爆。",
              "3. 考前一天只做该科速查卡 + 最后一套卷，不学新章。",
              "4. 背靠背区间（12-24/25、12-28/29）提前 3 天完成后一科核心一轮。",
              "5. 计划是下限不是上限；当天多出的时间用于错题回炉，不提前开新科。"]
    with open(os.path.join(out, "复习总计划.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


def write_today(data: dict, days: list[dict], out: str) -> None:
    meta = data["meta"]
    today = parse_date(meta["today"])
    target = next((d for d in days if d["date"] == today), None)
    lines = [f"# 今日看板 · {today.isoformat()}（{WEEKDAYS[today.weekday()]}）", ""]
    if not target:
        lines.append("今天不在计划区间内。")
    else:
        near = nearest_exam(data, today)
        if near:
            lines.append(f"最近考试：**{near['name']}**，{near['date']} {near['start']}，"
                         f"D-{(near['date_obj']-today).days}")
        lines.append("")
        lines.append("## 今天三块")
        for row in target["rows"]:
            if row["kind"] == "exam":
                lines.append(f"- [ ] **{row['course']} 考试**：{row['task']}")
            elif row["kind"] == "free":
                lines.append(f"- [ ] 机动：补进度 / 错题 / 休息（{fmt_hours(row['hours'])}）")
            else:
                lines.append(f"- [ ] **{row['course']}**：{row['task']}（{fmt_hours(row['hours'])}）")
        lines += ["", "## 今日资料", ""]
        for e in data["exams"]:
            if e["status"] == "packet_ready":
                lines.append(f"- {e['name']}：`{e.get('packet_dir','')}` 已就绪")
            else:
                lines.append(f"- {e['name']}：**缺复习包**，先看知识点/课件，资料生成中")
    with open(os.path.join(out, "今日看板.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


def tex_escape(s: str) -> str:
    return (s.replace("\\", r"\textbackslash{}").replace("&", r"\&").replace("%", r"\%")
            .replace("$", r"\$").replace("#", r"\#").replace("_", r"\_")
            .replace("{", r"\{").replace("}", r"\}").replace("~", r"\textasciitilde{}")
            .replace("^", r"\textasciicircum{}"))


def write_tex(data: dict, days: list[dict], out: str) -> None:
    meta = data["meta"]
    rows = []
    for d in days:
        day = d["date"]
        near = nearest_exam(data, day)
        cd = f"{near['name']} D-{(near['date_obj']-day).days}" if near else "—"
        cells = []
        for row in d["rows"]:
            if row["kind"] == "exam":
                cells.append(f"\\textbf{{{tex_escape(row['course'])}考试}}")
            elif row["kind"] == "free":
                cells.append("机动")
            else:
                cells.append(f"{tex_escape(row['course'])}：{tex_escape(row['task'])}（{fmt_hours(row['hours'])}）")
        while len(cells) < len(meta["blocks"]):
            cells.append("—")
        rows.append(f"{day.isoformat()} & {WEEKDAYS[day.weekday()]} & {tex_escape(cd)} & " + " & ".join(cells) + r" \\ \hline")
    body = "\n".join(rows)
    tex = rf"""\documentclass[11pt,fontset=fandol]{{ctexart}}
\usepackage[a4paper,margin=1.6cm,landscape]{{geometry}}
\usepackage{{longtable,booktabs,array}}
\usepackage{{xcolor}}
\setlength{{\parindent}}{{0pt}}
\pagestyle{{empty}}
\begin{{document}}
\begin{{center}}
{{\LARGE\bfseries 全科复习总计划}}\\[4pt]
{tex_escape(meta['today'])} 起　｜　每日 {meta['daily_hours']}h（周末 {meta['weekend_hours']}h）× {meta['buffer']:.0%}
\end{{center}}
\vspace{{4pt}}
\begin{{longtable}}{{p{{2.2cm}}p{{1.1cm}}p{{2.6cm}}p{{5.3cm}}p{{5.3cm}}p{{5.3cm}}}}
\toprule
日期 & 星期 & 倒计时 & {tex_escape(meta['blocks'][0])} & {tex_escape(meta['blocks'][1])} & {tex_escape(meta['blocks'][2])} \\
\midrule
\endhead
{body}
\bottomrule
\end{{longtable}}
\end{{document}}
"""
    with open(os.path.join(out, "复习总计划.tex"), "w", encoding="utf-8") as fh:
        fh.write(tex)


def write_ics(data: dict, days: list[dict], out: str) -> None:
    def stamp(d: dt.date, hh: int = 8, mm: int = 0) -> str:
        return dt.datetime(d.year, d.month, d.day, hh, mm).strftime("%Y%m%dT%H%M%S")

    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//exam-command-center//CN",
             "CALSCALE:GREGORIAN", "METHOD:PUBLISH"]
    for e in data["exams"]:
        hh, mm = map(int, e["start"].split(":"))
        start = dt.datetime(e["date_obj"].year, e["date_obj"].month, e["date_obj"].day, hh, mm)
        end = start + dt.timedelta(minutes=int(e["duration_min"]))
        lines += ["BEGIN:VEVENT",
                  f"UID:{e['id']}-exam@local",
                  f"DTSTAMP:{dt.datetime.now().strftime('%Y%m%dT%H%M%S')}",
                  f"DTSTART:{start.strftime('%Y%m%dT%H%M%S')}",
                  f"DTEND:{end.strftime('%Y%m%dT%H%M%S')}",
                  f"SUMMARY:考试：{e['name']}",
                  f"LOCATION:{e.get('room','')}",
                  "END:VEVENT"]
    for d in days:
        if d["exam_day"]:
            continue
        summary = "；".join(f"{r['course']}·{r['task']}" for r in d["rows"] if r["kind"] == "study")
        if not summary:
            continue
        lines += ["BEGIN:VEVENT",
                  f"UID:{d['date'].isoformat()}-study@local",
                  f"DTSTAMP:{dt.datetime.now().strftime('%Y%m%dT%H%M%S')}",
                  f"DTSTART;VALUE=DATE:{d['date'].strftime('%Y%m%d')}",
                  f"DTEND;VALUE=DATE:{(d['date']+dt.timedelta(days=1)).strftime('%Y%m%d')}",
                  f"SUMMARY:复习：{summary[:70]}",
                  "END:VEVENT"]
    lines.append("END:VCALENDAR")
    with open(os.path.join(out, "exam_schedule.ics"), "w", encoding="utf-8", newline="\r\n") as fh:
        fh.write("\n".join(lines))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", default=".")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    data = load_profile(args.input)
    days, warnings = schedule(data)
    write_calendar(data, args.out)
    write_plan(data, days, warnings, args.out)
    write_today(data, days, args.out)
    write_tex(data, days, args.out)
    write_ics(data, days, args.out)
    payload = {
        "meta": {k: v for k, v in data["meta"].items()},
        "exams": [{k: (v.isoformat() if isinstance(v, dt.date) else v)
                   for k, v in e.items() if k != "date_obj"} for e in data["exams"]],
        "days": [{"date": d["date"].isoformat(), "exam_day": d["exam_day"], "rows": d["rows"]} for d in days],
        "warnings": warnings,
    }
    with open(os.path.join(args.out, "plan.json"), "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=1)
    print(f"OK: {len(days)} days, {len(data['exams'])} exams, {len(warnings)} warnings -> {args.out}")
    for w in warnings:
        print("WARN:", w)


if __name__ == "__main__":
    main()
