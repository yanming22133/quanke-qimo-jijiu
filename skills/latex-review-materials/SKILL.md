---
name: latex-review-materials
description: Use when generating Chinese LaTeX review materials (PDF/DOCX) or an interactive offline Markdown-driven HTML review website from any course content (PDFs, PPTs, DOCX, lecture recordings), or planning the final days before an exam. Extracts the real exam format, scope and emphasis first, then builds chapter summaries, exercises, 3-5 mock papers with separate answer files, scoring rubrics, answer space for writing, six big-question types, and optional interactive static review websites (parallel tabs, star-rated考点 filtering, offline Mermaid flowcharts, per-question Q&A toggles, cloze-blur 默写模式, and original courseware preview). Also the multi-course exam command center: given 2+ exams with uneven dates, missing packets and limited hours, it builds a master exam calendar, a day-by-day cross-course schedule with D-1 review-only and back-to-back deadlines, a daily dashboard, and a per-course material production queue; it can audit existing packets and add only what is missing. Ships a reusable Electron desktop exam widget with countdown, today's chapter-level blocks, week view, manual per-date schedule editing and auto-start. Includes countdown study-plan generation and per-type playbooks for STEM, humanities, ideology/politics, management, law and medicine.
---

# LaTeX Chinese Review Materials Generator (Universal)

> One-click: any course materials → 6--15 PDFs (summary, exercises, 3--5 exams + answers, optional formula card / study plan / error notebook).

## Modes (route first)

| Mode | Use when | Main output |
|---|---|---|
| **A. 单科资料** | 1 门课，需要知识点 / 练习 / 模拟卷 | 6–15 个 PDF + `00_说明.md` |
| **B. 复盘补弱** | 有答卷、错题或明确薄弱点 | 复盘报告 + 补弱卷 + 错题本 |
| **C. 多科总控** | 2 门以上考试、日期不均、资料不齐 | `00_总控/` 六件套 + 每科资料队列 |
| **D. 资料审计** | 已有复习包，想知道缺什么、补什么 | 审计表 + 增量补充，不重做整包 |

**Mode C is the default when the user says “还有好几门 / 期末周 / 帮我排全科 / 这些考试怎么办”.** It runs first; per-course Mode A/B packets are generated only for courses that need them.

## Output Files

Generate 2 + 2N core files, plus 0–3 optional artifacts. Default N = 5 → 12 core files (12–15 total with artifacts); small courses (≤3 chapters) N = 2 (6 files); time-constrained N = 3 (8 files).

| File | Purpose |
|------|---------|
| `知识点汇总.tex` | Per-chapter detailed review notes, with 6--15 TikZ diagrams by default |
| `章节练习.tex` | Exercises with answers inline in notebox |
| `模拟卷A.tex` / `_答案.tex` | Foundations — questions only / full solutions: MC explanations for all options, rubrics, standard figures for drawing questions |
| `模拟卷B.tex` / `_答案.tex` | Core chapters |
| `模拟卷C.tex` / `_答案.tex` | Synthesis across chapters |
| `模拟卷D.tex` / `_答案.tex` | 提高卷 (default in the 5-set output) |
| `模拟卷E.tex` / `_答案.tex` | 挑战卷 (default in the 5-set output) |

**Review mode (Mode B) adds**: `复盘报告.pdf`, `补弱卷.pdf` + `补弱卷_答案.pdf`, and optionally `知识点补丁.pdf`. See Mode B below.

### Output format (ask first)

Ask: **PDF / DOCX / HTML 交互复习网站 / 组合（如 PDF 刷卷 + HTML 刷背）** (default PDF).

- **PDF**: `xelatex` — best fidelity, preferred for printing and timed mock exams.
- **DOCX**: write a Markdown mirror (`*.md`) and run `pandoc` — best effort; tcolorbox boxes become blockquotes, complex tables may shift.
  - If `pandoc` is missing: `winget install --id JohnMacFarlane.Pandoc -e` (Windows) or `brew install pandoc` (macOS). If it cannot be installed, fall back to PDF and say so.
- **HTML 交互复习网站**: write structured Markdown per chapter (`unit/*.md`) and compile with `references/build_unit.py` + `references/templates/study-site/` — zero-backend offline static site with parallel tabs (`#`), star-rated cards (`## ... ★★★★★`) & filter bar, offline Mermaid flowcharts, memory typography, per-question Q&A toggles (`:::qa`), **`🧠 默写模式`** (blur bold keywords & click to reveal individually), and parallel `📄 原始课件` preview. Full spec in `references/web-site-builder.md`.
- Never convert DOCX→PDF; always generate from source.

### Optional artifacts

Ask whether to include (default: yes in the last week):

- `考前速查卡.pdf` — one A4 page: formulas, pitfalls, answer templates, top-10 errors.
- `复习计划.pdf` — countdown plan from the real exam date (see §3.7).
- `错题本.pdf` — accumulated wrong questions from review mode.

**Chapter split for N exams** (fallback for chapter practice when no real weighting is known):
- A: first third — foundations
- B: second third — core
- C: last third + cross-chapter synthesis
- D/E (optional): do NOT add new chapters. They re-test the same scope at higher difficulty (see §3.6).

For a mock exam, match the real topic weights on each paper. Core concepts can recur with different scenarios and tasks. Avoid repeating the same reasoning with only names or numbers swapped. For ≤3 chapters, default to 2 papers unless the user requests another count.

If no format is known, label the fallback as provisional: 20 MC (×1) + 10 multi (×2) + 10 T/F (×1) + 5 essay/calc (×10) = 100 pts, 120 min.

**Critical rules**:
- `模拟卷*.tex` = questions ONLY + scratch paper. NEVER put answers in exam files.
- `模拟卷*_答案.tex` = separate answer files with scoring rubrics.
- Use Chinese filenames as shown above. For English-only courses, use English filenames instead: `chapter_summary.tex`, `chapter_exercises.tex`, `mock_exam_A...E.tex`, `mock_exam_A...E_answers.tex`.

## Use when

- User asks to generate "复习资料", "考点总结", "模拟卷", "练习题", or "复习网站 / 学习资料网站"
- User asks "还有 N 天考试，怎么排复习计划" / gives an exam date and daily hours
- User gives **2+ exam dates** ("我有 7 门考试", "期末周怎么排", "全科复习规划") → Mode C first
- User has existing packets and asks "看看还缺什么 / 补充一下" → Mode D
- User uploads a finished paper / wrong questions / names a weak topic and wants targeted practice ("复盘", "错题", "补弱")
- User provides course materials (PDF/PPT/DOCX) and wants PDF, DOCX, or interactive offline HTML website output
- Any course type, any language mix (Chinese, English, bilingual)

**单题答疑或单独生成答案**：直接用题干和对应材料，按 §3.5.2、§5.5 作答核对。聊天答疑跳过整套问卷、排期和编译。

---

## Step 0: Extract Exam Intelligence for Course Materials

The biggest failure mode is generating a generic paper that does not match the real exam. Extract and write down this table first; put a one-paragraph "exam brief" on page 1 of the summary and in the delivery README.

| Item | Where to find it | Example |
|------|------------------|---------|
| Date / duration | syllabus, last lecture | [date], [duration] |
| Question types & points | recording, syllabus | [e.g.] 20 MC×1 + 4 short×10 + 2 essay×20 |
| Scope in / out | teacher's explicit statements | Ch1--6; **Ch7 excluded** |
| **Authoritative source** | teacher's rule | **textbook / PPT / both / past papers** |
| Emphasis / weighting | recording, repeated topics | Ch3 = core; later chapters = basics only |
| Terminology variants | textbook vs slides | textbook "Term A" = slides "Term B" |
| Aids allowed | syllabus | closed book |

Rules:
- **Never** default to 20 MC + 10 multi + 10 T/F + 5 essay unless nothing else is available. That format is a fallback, not the default.
- If the exam has no multiple-choice, do not invent MC. If it has one 30-point case, build the paper around cases.
- If a recording exists, use the supplied transcript or transcribe it once. The last lecture almost always contains format, scope and emphasis.
- Exclusions are exam content too: "Ch7 is NOT in scope" must appear on page 1.

### 0.1 Intel inventory: what you can get varies by course

Different courses give you different amounts of information. Record which tier you are in, and never silently upgrade an assumption into a fact.

| Available material | What you can extract | What to do about the rest |
|---|---|---|
| Full recording / transcript | format, scope, exclusions, emphasis, terminology | best case — quote it as the exam brief |
| Syllabus / 教学大纲 | chapters, weights, sometimes format | structure from syllabus; emphasis still unknown |
| Past exams (past 3--5 years) | question types, style, repeated topics | infer format from them; say "inferred from past papers" |
| Slides only | topics, terminology, "重点/考点" markers | scope = slides; exam may be PPT-based — ask |
| Textbook only | chapter structure and depth | assume full coverage, no format info |
| Nothing | — | **ask the user** (format + scope are the two questions worth asking); if impossible, state assumptions on page 1 |

**Authoritative-source rule**: write down which of `textbook / PPT / both / past papers` the exam follows. If unknown, ask before generating. Do not assume the textbook wins — many courses examine the slides.

### 0.2 Terminology handling depends on the authoritative source

| Authoritative source | Which term to use |
|---|---|
| textbook | textbook term primary, slide term in parentheses on first use |
| PPT | slide term primary, textbook term in parentheses |
| both / mixed | use the term that appears in the exam stem or past papers; list both in a "术语对照" box |
| unknown | use the term most frequent in the instructor's materials and flag it |

Always add one line: "两种表述均有效" only if the teacher actually said so; otherwise do not invent leniency.

### 0.3 Ask before generating (format + personalization)

Use the user's instructions and course materials first. Ask once for unresolved choices relevant to the requested outputs. Apply the defaults below to unspecified preferences.

**Must know (blocking):**
1. 题型与分值：选择/简答/计算/证明/画图/编程/案例各几道、多少分、多长时间。
2. 考试范围与排除章节。
3. 命题依据：教材 / PPT / 两者 / 往年题。

**Personalization (ask once, then apply):**
4. 还剩几天、每天能投入几小时（决定资料厚度与套数）。
5. 哪几章最弱（加权：多出题、多解释、多对比）。
6. 目标分数（及格线 / 中上 / 冲高分 → 决定深度与是否加挑战题）。
7. 想要几套卷（A–C 基础至综合，D 提高，E 挑战）。
8. 答案详略（默认详解，含完整作答、采分点和易错提醒。也可选只给答案或指定字数）。
9. 是否需要 OCR 扫描教材、是否需要双语。
10. 输出格式：PDF / DOCX / HTML 交互复习网站 / 组合（默认 PDF）。
11. 要不要附加：考前速查卡 / 复习计划 / 错题本（默认考前一周加）。
12. 资料形态：省墨讲义 / 彩框版 / 双栏速查 / 题目册+答案册（默认省墨讲义）。

**Defaults for unspecified preferences** (list only those used in the exam brief):
- 默认 5 套（A–C + D 提高 + E 挑战）；课程不超过 3 章默认 2 套，考前 3 天内默认 1–2 套，用户明确指定的套数优先；简答题给完整参考作答和逐点解析（§3.5.2），其他题按题型给步骤与评分点；不 OCR；中文；PDF。
- 范围 = 所提供材料覆盖的章节；命题依据不明时标注“未确认”，保留材料之间影响作答的差异。

**How to ask**: paste one compact card (template in `references/exam-blueprint.md §0`), at most 6 questions at a time. If the user says "你看着办", state the defaults and proceed.

### 0.4 Source conflicts

When textbook / PPT / recording / past papers disagree, resolve in this order and record it:

1. 老师在录音或最后一节课的明确说法（最新优先）
2. 考试通知 / 教学大纲
3. Step 0 确定的命题依据
4. 其他材料

Make a conflict table: 知识点 | 说法 A（来源） | 说法 B（来源） | 采用 | 理由。Never silently pick one; if it affects a graded answer, tell the user.

---

## Step 1: Read the in-scope materials

先用大纲、目录和老师划定的范围定位材料。每份资料提取一次，按章节记录考点、出处（页码、幻灯片号或时间戳）、定义、适用条件和典型误区，供汇总、命题、答案共用。优先复用已有转录和提取结果，源文件或范围有变时重查受影响部分。对照原页核实公式、图表、单位和限定词。

- **PDF**: try `pdftotext -layout -f 1 -l 30 "file.pdf" -` for a page range. Check representative body pages before classifying a file as scanned. A blank cover is inconclusive.
- **DOCX/PPTX**: use Python `zipfile` and `xml.etree.ElementTree`. Preserve slide order and include relevant tables and presenter notes.
- **OCR**: when enabled, use the TOC/bookmarks to locate in-scope pages. OCR only missing or garbled pages. Keep page markers in `chN.txt`. Check numbers, negations and symbols against the page image. Flag unreadable passages and unverified parts without guessing an error rate.

**Lecture recordings**: reuse the transcript from Step 0. The last lecture usually states exam format, scope, exclusions and emphasis — this is Step 0 input, not optional background.

**After reading, extract and record:**
- Chapter count, structure, which chapters have/don't have materials
- Course name, instructor, textbook, exam format, grading weights (from syllabus/Ch0)
- Instructor's emphasis: "重点"/"考点" labels, repeated topics, past exam topic lists
- Language: all-Chinese / all-English / bilingual → determines output language
- Any user-provided priority list or constraints (target score, study time)

## Step 2: Detect Course Type

```
Signals in materials:
  Formulas, derivations, "证明", Greek letters, numbers to compute   → QUANTITATIVE (math/physics/investment/finance)
  Code, architecture, circuits, protocols, "设计/实现"               → ENGINEERING
  Events, dates, concepts, policies, ideology, legal articles        → QUALITATIVE (humanities/social science)
  Official documents, "精神/意义/新时代", value judgments, 时政        → IDEOLOGICAL (思政/政治理论)
  Mixed formulas + cases (management, finance, law)                  → MIXED
```

**Templates:**

- **Quantitative**: Background → Core Models → Assumptions → Derivations → Properties → Testing → Mistakes
- **Engineering**: Principles → Architecture/Design → Key Mechanisms → Formulas/Calculations → Examples → Trade-offs → Mistakes
- **Qualitative (humanities)**: Background → Core Concepts → Framework → Key Arguments → Comparisons → Significance → Confusions
- **Ideological (思政)**: 背景与定位 → 核心概念/原文表述 → 逻辑框架（为什么/是什么/怎么做）→ 联系实际 → 常见表述错误
- **Mixed (management/law/medicine)**: Concepts → Frameworks → Case Application → Decision Rules → Mistakes

Pick the template that fits. For mixed courses, vary per chapter. See `references/course-types.md` for the per-type playbook (marking logic, answer space, fatal mistakes).

### 2.1 Exam design differs sharply by course type

A paper that works for management will fail for 思政 and for engineering. Set these before writing questions.

| Course type | Typical question types | Answer space | Marking logic | Fatal mistakes |
|---|---|---|---|---|
| **Engineering** | 选择、填空、简答、计算、画图、设计、编程 | 计算 8--12 cm；画图半页（按需给坐标轴）；代码 20--30 行 | 步骤分：公式→代入→结果→单位；代码看正确性/边界/复杂度 | 只写结果无过程；单位/量纲错；代码只过样例 |
| **Humanities** | 名词解释、简答、材料分析、论述 | 名词 4 cm；简答 8 cm；论述 1.5 页 | 观点 + 论据 + 结构 + 表达；允许多元答案但要论证 | 只罗列不论证；无文本/史料证据；时代错置 |
| **Ideological (思政)** | 单选、多选、判断、简答、材料分析、论述 | 简答 8--10 cm；材料分析 12--15 cm；论述整页 | **踩点给分**，关键词必须是官方表述；多选按“少选得部分分、错选不得分” | 口语化、自由发挥、引用错、观点偏差；用旧表述 |
| **Quantitative** | 选择、填空、计算、证明 | 计算 8--10 cm；证明 10--12 cm | 步骤分 + 结果分；有效数字/近似条件 | 跳步；条件写错；结论与假设不符 |
| **Mixed (mgmt/law/med)** | 选择、简答、案例分析、论述 | 每小问 3--4 cm；论述整页 | 框架 + 案例事实 + 结论；法学按“结论—依据—涵摄” | 只背理论不结合案例；结论无依据 |

**Type-specific rules:**

- **Engineering**: provide a formula sheet / constants table at the front; require units in answers; leave blank space for graphs (axes only if needed; no grid); state whether calculators are allowed.
- **Humanities**: give one reasoned example and accept other defensible interpretations with evidence; quote primary texts where the course does.
- **Ideological**: every answer must anchor to the textbook/official document wording; add a "表述对照" box (口语说法 → 规范说法); never invent policy quotes; check the latest 会议精神/时政 within 12 months; flag any uncertain quote as "以教材原文为准".
- **Quantitative**: state assumptions and significance level; answers show the full derivation chain.

## Step 3: Plan Content with Priority Weighting

**Chapter priority for notes and extra practice** (preserve the actual exam weights in mock papers):
0. User says a chapter is **weak** ("我第 4 章最虚") → weight it heaviest: more questions, more explanation, more comparisons.
1. User explicitly says "Chapter X is most important" or provides a priority topic list → weight heavily
2. Instructor's materials mark topics as "重点"/"考点" → weight accordingly
3. Past exam questions cluster on certain chapters → weight accordingly
4. Default: equal weight across all chapters

**Apply personalization after Step 0.3:**
- Time budget: ≤3 days → summary + 1–2 sets; ≥1 week → summary + exercises + 3–5 sets.
- Target score: pass → key points and basics; high score → add comparisons, edge cases, challenge questions.
- Answer detail: apply Step 0.3 and §3.5.2. Preserve each requested subpart even in a shorter edition.
- Weak chapters: add one extra worked example and one extra question per weak chapter.

### 3.7 Countdown study plan (when requested or included in the agreed set)

Generate a **day-by-day plan from the real exam date**, not a generic 1/3/7-day template.

**Inputs**: `exam_date`, `hours_per_day`, `target_score`, and a topic list with `weight` (1–5), `level` (`red` / `yellow` / `green`), and `materials` (file + chapter/question number).

**Run**:

```powershell
python references/make_plan.py --input plan.json --out 复习计划
xelatex 复习计划.tex
xelatex 复习计划.tex
```

**Outputs**: `复习计划.pdf` (printable), `复习计划.md` (checklist), `plan.json` (normalized inputs + computed schedule, for re-planning).

The planner:
- computes `days_left`; the last day before the exam is **review-only** (no new chapters);
- weights topics by `weight × level multiplier` (red 1.6 / yellow 1.2 / green 0.7);
- allocates up to 3 blocks/day (AM / PM / EVE) with a 0.85 time buffer;
- inserts spaced review at D+1 / D+3 / D+7;
- schedules a timed mock on the last study day when there are ≥2 study days;
- collapses to a 1-day emergency sheet when `days_left <= 1`;
- supports re-planning: change the date or topic weights and rerun.

Full algorithm, 14/10/7/5/3/2/1-day skeletons, re-planning rules, and anti-patterns: `references/study-plan.md`.

### 3.8 If the user asks “还有 N 天，怎么排”

Do **not** answer with a generic table. Ask for (or infer) four numbers: exam date, hours/day, target score, and the 2–4 weakest topics. Then generate the plan with the script and compile it. If the exam is tomorrow, skip the multi-day plan and produce the “急救单” only.

**按章节验收内容**（只检查用户选中的产物）：

- 汇总按考点组织。核心概念解释含义、成立条件和容易混淆的相邻概念，用一道小例子示范如何判断或应用。公式说明变量、单位与适用范围。标出重点依据，避免按行数扩写。
- 章节练习以真实题型为准，完整练习默认每章约 10 道，题量随内容密度调节。覆盖核心考点，给易错点配一道更换条件的变式。答案随题放入 `notebox`，简答按 §3.5.2 展开。
- 模拟卷按 Step 0 的范围、题型和权重出题。逐题核对题号、小问、分值与独立答案册一致，各大题分值相加等于卷面总分。用作答时间检查题量。
- 缺章先查同课程其他材料。无法核实的内容列为待补，补充知识单独标注，避免把推测写成教师重点或唯一评分依据。

**Language output**: Match the EXAM language. If English exam → English questions + bilingual explanations. If Chinese exam → all Chinese. Let source materials determine this.

**Terminology alignment**: apply the table in §0.2 — the primary term depends on whether the exam follows the textbook, the PPT, both, or past papers. Put the other name in parentheses on first use and never mix them silently.

## Step 3.3: Diagrams in the summary (default, no need to ask)

Every `知识点汇总` must include the diagrams needed to understand the material — do not wait for the user to ask. Plan a **figure inventory** before writing:

- 5--9 chapters: 6--10 figures; 10+ chapters: 10--15 figures.
- At least one figure per major mechanism: flow, classification tree, timeline, curve, payoff diagram, balance-sheet map, decision tree.
- Prefer **TikZ** (vector, compiles with `xelatex`, no external files). Use SVG/PNG only when TikZ cannot express it; convert SVG to PDF/PNG before `\includegraphics` (xelatex cannot embed raw SVG reliably).
- Every figure needs a Chinese caption, axis labels and units, and a source note if data-based. No decorative clip-art; no figure that merely repeats a table.
- Check that text and figure agree (e.g. sign of a slope, direction of an arrow, label of a curve).
- Record the figure inventory in `00_说明.md` and tick each item after compilation.
- Template with 5 reusable patterns (timeline, tree, curves, payoff, blank answer): `references/templates/figures.tex`.

**Exam papers**: a drawing question gets a **blank** answer area (no grid, no graph paper). The answer file must contain the standard answer figure.

## Step 3.4: Layout preset (ask first)

Ask which form of review material the user wants. Default: **省墨讲义**.

| Preset | Best for | Key settings |
|---|---|---|
| **省墨讲义** (default) | 打印、通读 | `ctexbook`, `zihao=5`, 1.5cm margins, thin rules, no fills, chapters continuous |
| **彩框版** | 屏幕阅读、重点多 | `ctexart` 12pt, 2.3cm margins, colored tcolorbox |
| **双栏速查** | 考前 1–2 天 | 9pt, `multicol` 2 columns, 1.2cm margins |
| **题目册 + 答案册** | 反复自测 | two booklets, separate page numbering |

Templates: `references/templates/ink-saving.tex`; details and code in `references/layout-presets.md`. Do not mix presets inside one document.

## Step 3.5: Design the Paper (answer space, cases, page breaks)

### 3.5.1 Answer space (MANDATORY)

A mock exam without writing space is a question list, not an exam. Every question that requires writing must be followed by blank space sized to the expected answer.

| Question type | Blank space | LaTeX |
|---|---|---|
| 单选 / 判断 | none (options inline) | — |
| 填空 | 0.8--1.2 cm per blank | `\vspace{1cm}` |
| 名词解释 | 3 cm | `\vspace{3cm}` |
| 简答 (10 pts) | 按卷面作答估算，短答 3–4 cm，多问或需论证时按 §2.1 加长 | `\vspace{6cm}` |
| 计算 | 8--12 cm | `\vspace{10cm}` |
| 证明 / 推导 | 10--12 cm | `\vspace{11cm}` |
| 画图 / 设计 | half a page, blank (no grid) | `\vspace{10cm}` |
| 编程 | 20--30 lines + complexity note | `\vspace{14cm}` |
| 论述 (25 pts) | 9--12 cm, or a full page | `\vspace{10cm}` |
| 案例分析 (30 pts, 3 小问) | 3--4 cm after EACH sub-question | `\vspace{3.2cm}` ×3 |

Rules:
- Put `\vspace{...}` immediately after the sub-question it belongs to, never after the section heading.
- **Never use graph paper / grid / dot grid for answer areas or scratch pages.** Blank space only. If a question explicitly needs coordinate axes, draw axes and labels only, not a full grid.
- If the paper would overflow, insert `\newpage` before the next big question instead of shrinking the space.
- End every paper with a blank scratch area: `\newpage\section*{草稿区}\mbox{}` (no grid, no lines).
- Verify: check `\vspace` for each written response against the sample answer. The checker only counts spaces across the file.
- Exam files must stand alone: no "见教材第 X 页" / "见课件"; every condition, number and case fact is printed in the paper.

### 3.5.2 Short answers and six big-question templates

**简答题默认详解**（章节练习、模拟卷答案、补弱卷及单独答疑）。有简答题时读 `references/exam-blueprint.md` 第 7 节的例题与验收方法。

- **卷面作答**按设问顺序直接回答每一问，用完整句写出结论和必要依据。问原因就讲清中间过程，问比较就按同一维度对照双方，问应用就把题中事实与原理连起来。题目只要求列举时给全所需条目。卷面部分遵守字数与作答时间限制。
- **采分与讲解**紧跟作答，逐项指出哪句话得分、为何成立。沿用已有评分标准。自拟分配标“建议”，各项加总等于题分，无分值时只列采分点。针对最容易漏掉的一步给出修正。开放题说明其他合理答案成立的条件。
- 分清范围和详略。“只做这两题”“直接贴答案，不要整套卷”限定交付范围，仍默认详解。明确要求“只写名称”“只给答案，不要解析”才省略相应题目的评分与提醒。单题指令仅作用于该题。要求精简时保留全部设问，优先删去额外讲解。

Treat the rubric percentages below as suggestions when no official breakdown is available. A paper's big questions must match the discipline. Pick from these six; a paper may mix two or three. **Do not default to essay/case for a quantitative or engineering course.**

#### A. Calculation (investment, finance, accounting, engineering, physics)

- Structure: 已知 → 求 → 公式 → 代入 → 结果 → 单位/结论.
- Space: 8--12 cm per sub-question; multi-period problems may need a full page.
- Rubric: formula 30%, substitution 30%, result 30%, unit/significance 10%.
- Must give: discounting convention, tax rate, units, rounding rule, and whether a formula sheet is allowed.
- Typical mistakes: skipping steps, mixing nominal/real rates, unit mismatch, wrong sign.

#### B. Proof / derivation (math, theory, algorithms)

- Structure: 已知 / 求证 → 证明（关键步骤）→ 结论.
- Space: 10--12 cm.
- Rubric: approach 40%, key steps 40%, conclusion 20%.

#### C. Diagram / design (electronics, mechanical, civil, networks)

- Structure: 给定条件 → 画图/设计 → 标注 → 说明.
- Space: half a page blank (no grid; axes only if the question requires them).
- Rubric: topology 40%, parameters/labels 30%, standard compliance 30%.
- Provide the axes, units and required symbols; state whether drafts are allowed.

#### D. Programming (CS, data science, AI)

- Structure: 题目描述 + 输入/输出示例 + 数据范围与约束 + 要求（语言、复杂度、是否允许伪代码）.
- Space: 20--30 lines on paper, or a code box; leave room for complexity analysis.
- Rubric: correctness 50% (including edge cases), complexity 20%, structure/style 20%, clarity 10%.
- Include at least one edge case in the sample; say explicitly if only pseudocode is accepted.
- Typical mistakes: happy path only, ignoring constraints, no complexity statement.

#### E. Case analysis (management, law, medicine)

- Structure: case box (breakable `infobox`, 500--900 字, self-contained) → "请回答：" → 3 sub-questions with explicit points.
- Each sub-question maps to a course framework (five forces / value chain / strategy / entry mode / 涵摄 / 鉴别诊断), not general knowledge.
- Rubric: framework 40%, case facts 30%, conclusion/recommendation 30%.
- If the folder has N cases and you need 2N questions, reuse cases with DIFFERENT angles and document the mapping.
- Never split a case box from its questions (see 3.5.3).

#### F. Material analysis / essay (humanities, ideology/politics)

- Structure: 材料/引文 → 设问（是什么/为什么/怎么做）→ 论述.
- Space: 12--15 cm (material analysis) or a full page (essay).
- Rubric: 观点 30%, 依据/原文 40%, 结构 20%, 表达 10%; 思政按踩点给分.
- For 思政: every key point must use the official formulation; add a 表述对照表 (口语 → 规范).

### 3.5.3 Page layout for exams

- `\newpage` before the big-question sections (论述/计算/编程/案例/材料) so each block starts on a fresh page.
- Case box + "请回答" + first sub-question should fit on one page.
- Per-paper header: `\fancyhead[R]{Mock Exam A}` (English only).
- Paper title block: course, "期末模拟试卷 X", time, full marks, permitted aids from Step 0, and the chapter coverage line.

### 3.5.4 Delivery numbering

Number the PDFs in reading order: `01_知识点汇总`, `02_章节练习`, `03_模拟卷A`, `04_模拟卷A_答案`, `05_模拟卷B` … Keep the `.tex` sources in a `_tex源文件/` subfolder and the OCR text in `NN_课本OCR_考点章节/`. Put the exam brief in `00_说明.md`.

### 3.6 Difficulty ladder (D/E papers, default)

Difficulty must come from **deeper thinking on complete information**, never from withholding data or making the stem ambiguous. A student must always be able to solve the question from what is printed.

**Three levels — defined by cognitive demand, not by missing facts:**

| Level | What changes | Example |
|---|---|---|
| 基础题 | one concept, one step, direct recall/application | 写出波特的三种基本战略 |
| 难题 | several concepts linked, multi-step, cross-chapter, requires judgment | 用五力 + 价值链判断某企业该不该进入某行业 |
| 易错题 | information complete, but contains a common misconception or a boundary condition | 给出两项业务收入占比，判断是相关约束型还是主导业务型（阈值易混） |

**Ladder design (information stays complete and solvable):**

| Axis | A/B/C | D 提高 | E 挑战 |
|---|---|---|---|
| Knowledge span | single point | 2--3 linked concepts | cross-chapter integration |
| Reasoning steps | 1--2 | 3--4 | multi-step with a stated decision rule |
| Task verb | describe / explain | compare / analyze | evaluate / decide / predict |
| Distractors | none | similar concepts in options or data (still solvable) | two defensible frameworks, student must justify the choice |
| Common-error density | none | 1 classic pitfall | 2--3 boundary conditions |

Per-section design:

| Section | A/B/C | D 提高 | E 挑战 |
|---|---|---|---|
| 单选 | recall | discriminate confusable concepts | scenario judgment with two plausible options |
| 简答 | restate | compare + conditions | open synthesis, no single textbook answer |
| 论述 | one framework | two frameworks + evidence | thesis + counter-thesis + rebuttal + boundary |
| 案例 | complete data, 3 sub-questions | complete data + one distractor figure | complete data + a decision under constraints + risks |
| 计算 | single-step substitution | multi-step / multi-period (all given) | requires choosing a model + discussing assumptions |
| 编程 | direct implementation | added constraints / optimization | edge cases + complexity analysis + proof |

Type-specific ladder notes:
- **Calculation**: the harder version changes the *setup* (multi-period, taxes, inflation, embedded options), not the amount of given data. All rates and conventions must be stated.
- **Programming**: the harder version adds constraints (time/memory), adversarial inputs, or a required complexity bound. Sample I/O and edge cases are always provided.
- **Proof**: D adds an intermediate lemma; E requires constructing the argument from the full set of givens.

Marking shifts:
- D/E add points for **argument quality** and **trade-off justification**, not for more content.
- Still provide a reference answer, but label it "参考思路，不唯一".

**Hard rules:**
- 题干必须自足：条件、数据、约束齐全；不得删条件、不得制造矛盾、不得用模糊设问。
- 难度靠：概念联动、推理链长度、跨章整合、评价与决策、易错点（阈值、边界、易混概念）。
- D/E 仍不得超出考试范围；易错 ≠ 超纲 ≠ 缺条件。

## Step 4: Generate the requested files

Reuse the Step 0 brief and chapter notes across outputs. For each paper, settle the question IDs, wording, subparts, points and source passages first. Generate the separate answer file from that exact paper. If a stem changes, recheck its answer, scoring and writing space.

For the full set, batch summary + exercises + A/B, then C/D, then E + requested extras. Independent paper/answer pairs can run in parallel when available. Keep one writer per output. Track checked files in `progress.md` for five sets, resuming only when their inputs still match.

Unless the user requests a shorter answer format, include the following in each `模拟卷*_答案.tex` for the applicable question types.
- a detailed explanation for **every** multiple-choice question: explain each correct and incorrect option;
- a standard answer **figure** for every drawing question (reuse the summary's TikZ macro or draw a new one);
- step-by-step calculation, rubric, and common-error notes.
- short answers following §3.5.2 and `references/exam-blueprint.md` §7.

**Exam files must not contain grids.** Drawing questions and the scratch area use blank space only.

```
## AGENT PROMPT TEMPLATE

Write LaTeX file at [ABSOLUTE PATH].
For solutions, read [FINAL QUESTION FILE] and the relevant sources. Respect [ANSWER DETAIL AND LENGTH]. For short answers, apply §3.5.2 and references/exam-blueprint.md §7.

Course: [NAME], [INSTITUTION], [INSTRUCTOR]
Textbook: [TITLE, EDITION]
Exam language: [EN/CN/BILINGUAL]

### Preamble:
Use `references/latex-format-rules.md §15` verbatim, either inline or as `\input{preamble.tex}` (keep it in the same folder).

### FIGURES (summary files only):
Plan [N] figures before writing:
- Fig 1: [mechanism] — type: [flow/tree/timeline/curve/payoff/map]
- Fig 2: ...
Embed with TikZ; every figure needs a Chinese caption, axis labels/units, and a source note.
For answer files: include the standard figure for every drawing question.

### CHAPTER-BY-CHAPTER CONTENT:

Ch N: [TITLE] — MUST cover:
- Topic 1: [specific concept/formula/event]
- Topic 2: [specific concept/formula/event]
- ... (5-8 specific topics per chapter)
- [EXAM] questions on: [specific calculation/essay types]
- Key terms to include: [list 5-10 English+Chinese terms]

[... repeat for all chapters ...]

### Mandatory Rules:
Include the applicable rules below and the confirmed Step 0 brief. Do not repeat intake.

### Post-write checklist (run yourself):
- [ ] `grep -c '\\begin{enumerate}' file.tex` == `grep -c '\\end{enumerate}' file.tex` ?
- [ ] `ulem` present in the file or in the `\input` preamble?
- [ ] `grep -P '[\\x{1F300}-\\x{1F9FF}]' file.tex` returns empty?
- [ ] All tcolorbox titles are English or short Chinese, with no `[` and no ASCII comma inside?
- [ ] (summary) figure inventory complete, each figure referenced in the text?
- [ ] (exam files) every written response (简答/论述/计算/编程/案例) followed by `\vspace`?
- [ ] (exam files) no `grid`, `drawgrid`, or graph paper anywhere; scratch page is blank?
- [ ] (answer files) every MC question has a detailed explanation of all options?
- [ ] (exercises and solutions) can the short answer alone earn every listed point and satisfy each subpart?
- [ ] (answer files) every drawing question has a standard answer figure?
- [ ] Big questions match the discipline (calculation / proof / diagram / programming / case / material)?
- [ ] No 参考答案/评分标准 in exam files?
- [ ] Format matches Step 0 (not the 20+10+10+5 fallback)?

Check the assigned topics and question IDs against the brief before delivery.
```

**The per-chapter content list is the most important part.** Don't write "summarize Ch1" — enumerate every specific concept, formula, event, and term that must appear. The quality of this list determines the quality of the output.

## Step 5: Quality Check (BEFORE compiling)

Run checks on the current deliverables from their source directory, using the actual path to this skill's `references/` scripts. For partial updates check changed files and their dependent outputs. Include all papers when comparing stems.

```bash
python "<skill_dir>/references/quality_check.py" "*.tex"
```

If any check FAILS → fix with Edit, re-run check, THEN compile. The checker validates: enumerate balance, required packages (skipped when a `\input` preamble is used), nested `[` and ASCII commas in tcolorbox titles, table floats inside tcolorbox, Chinese in headers, emoji, answer space in exam files, and answers leaked into exam files.

## Step 5.5: Verify answers (before delivery)

Check the final paper against the answer file, including option order, question numbers, units and points. After editing a question, recheck its solution and any totals that depend on it.

- **选择与判断**：先独立作答再对照答案，检查单选是否仅有一个正确项、多选是否漏选。解释干扰项具体错在哪里。判断题若为错，给出改正后的说法。
- **简答**：遮住解析，逐问对照题干与课程依据，检查卷面作答能否独立拿到每个采分点。核对分值合计，补上只出现在解析里的必要推理。资料不足时标明具体待核实处，勿编引用或官方评分。
- **Calculation**: recompute with Python/sympy; record `已验算 YYYY-MM-DD` in the answer file.
- **Programming**: run the sample and at least one edge case; record `已跑样例`.
- **Proof / essay**: check the logic chain and citations; mark `待人工复核` if you cannot verify.
- If verification is impossible (no runtime, no data), say so explicitly in the answer file.

## Step 5.6: Exam lint (dedupe + difficulty)

Run:

```bash
python "<skill_dir>/references/exam_lint.py" "*模拟卷*.tex"
```

It checks:
- duplicate stems across papers (normalized length ≥20, similarity ≥0.85). Manually check shorter stems and paraphrases
- item count per paper
- difficulty tags `% D:easy|medium|hard` and their distribution (target 40/40/20, ±10)

Tag convention: put `% D:easy` (or `medium` / `hard`) on the line before each top-level question `\item` in exam files. Nested options do not need tags.

## Step 6: Compile and Verify

Compile only the requested standalone documents from the source directory. Pass the selected filenames explicitly (replace the examples). If the preamble changes, rebuild all dependent documents. A shared `preamble.tex` is an input.

```powershell
foreach ($file in '03_模拟卷A.tex', '04_模拟卷A_答案.tex') {
    foreach ($pass in 1, 2) {
        xelatex -interaction=nonstopmode -halt-on-error $file
        if ($LASTEXITCODE -ne 0) { throw "XeLaTeX failed for $file" }
    }
    pdfinfo ([System.IO.Path]::ChangeExtension($file, 'pdf')) | Select-String '^Pages:'
}
```

Check the final log for errors, missing glyphs, unresolved references and overflowing boxes. Recompile if the log requests another pass. Open the PDF at long answers, page breaks and question transitions to check clipping, separated prompts and actual writing space. Retain logs until verification succeeds.

## Step 7: Error Recovery

If compilation fails:
1. `grep '^!' *.log | head -5` — find first error
2. Common fixes: missing `\usepackage[normalem]{ulem}` → add to preamble; enumerate mismatch → remove stray `\end{enumerate}`; undefined command → add `\DeclareMathOperator` or `\newcommand`
3. Fix with Edit, re-run Step 5, re-compile
4. If a background agent is still writing, stop it first, then fix

---

## Mode C: Multi-exam command center (多科总控)

Use when there are **2+ exams**. Do not start by writing subject summaries; first build the calendar and the constraint model.

### C1. One-batch intake

Ask for (or extract from screenshots/notices) only what blocks scheduling:

1. 每门课的 **考试日期、开考时间、时长、地点**。
2. 每天**真实可用小时**（工作日 / 周末分开），以及是否有课/实习/通勤。
3. 每门课现在有什么：`无课件 / 有课件无复习包 / 有复习包 / 有往年题`。
4. 目标档位：及格 / 中上 / 冲高分；有没有“必须保”的课。
5. 已知题型/范围/命题依据（没有就标“待确认”，不要猜）。

If the user says “你看着办”, use: 工作日 6.5h、周末 8h、buffer 0.9、及格以上、按考试顺序 prioritization. Print these assumptions on the first page.

### C2. Inventory, then classify every course

For each course, scan the folder and assign one status:

| Status | Test | Consequence |
|---|---|---|
| `packet_ready` | `06_复习/` 有知识点 + 练习 + ≥3 套卷 + 答案 | 不重做，只审计/补缺 |
| `partial` | 有课件/笔记，但缺知识点汇总或模拟卷 | 补 1 个知识点 + 2–3 套卷 |
| `none` | 只有课件，或课件也不全 | 先产“速通包”，再学 |

Write the result into `00_总控/exams.json`. Use `est_hours` from topic estimates, not page count. If unknown, use 14 / 20 / 24 by status.

**Always add `topics` for each course** (`name` + `hours` + `level`). The planner consumes them in order and labels every block with the actual chapter (“精读：第5章 业务层战略”), not a generic “核心章”. 8–15 topics per course; D-1 stays generic. **Topics must be in study order (Chapter 1 first), not priority order**; use `level: red` for emphasis instead of moving a chapter to the front.

### C3. Run the planner

```bash
python references/make_multi_plan.py \
  --input 00_总控/exams.json \
  --out 00_总控
```

Outputs:

| File | Use |
|---|---|
| `考试日历.md` | 倒计时、地点、资料状态、工作量；贴墙 |
| `复习总计划.md` | 逐日三块 + 总览 + 风险；主计划 |
| `今日看板.md` | 每天只看这一页 |
| `复习总计划.tex` | 横版 A4 打印（可选编译） |
| `exam_schedule.ics` | 导入手机日历 |
| `plan.json` | 机器可读，供重排/复盘 |

**Read the warnings before accepting the plan.** If any course says “排不完”, do one of these — in this order:
1. 降该科 `est_hours`（砍非重点章）;
2. 降目标档位（冲高分 → 中上）;
3. 提高每天小时（只能小幅，且要用户确认）;
4. 删掉一套模拟卷（最后才做）。

Never silently accept a plan with a shortfall.

### C4. Material production queue

Generate packets in **exam order**, not subject order:

| Priority | Condition | Packet depth |
|---|---|---|
| P0 | ≤7 天且 `none` | 速通包：知识点 + 2 套卷 + 答案 + 速查卡 |
| P1 | ≤14 天且 `none/partial` | 完整包：知识点 + 练习 + 3 套卷 + 答案 |
| P2 | ≤21 天 | 知识点 + 1 套诊断卷；考前 7 天再补 2 套 |
| P3 | >21 天 | 只盘点，不生成，避免过期 |

Packet generation is **background work**, not a study block. Use Mode A for each `none` course; use Mode D for `packet_ready` courses. Keep a `00_总控/资料生产队列.md` with `[ ]/[x]` per course and the packet path.

### C5. Daily operation

- Morning: only `今日看板.md`; three blocks, in order.
- Evening: tick completed blocks; if <50% done, move the unfinished block to the next day's “机动” slot — never delete a D-1.
- Replan triggers: mock score below target, teacher adds scope, two consecutive zero days, or actual hours change by >20%. Edit `exams.json`, rerun, diff the plan.
- Weekly: one 30-minute “全科盘点” — which course is red, which packet is missing, which exam is next.

### C6. Hard rules

1. **D-1 review-only**: no new chapters after D-1; only 错题 + 速查卡 + 答题模板.
2. **Back-to-back**: if exams are ≤1 day apart, the later course's core pass must finish before the earlier exam. Mark it in the risk section.
3. **At most 3 blocks/day**; buffer 0.9; leave one “机动” block when possible.
4. **One primary course per block**; no “边看 A 边刷 B”.
5. **Packet audit before regeneration**; never overwrite a good packet.
6. **No plan without a daily dashboard**; a 29-day table alone will not be used.

### C7. Desktop widget (optional, recommended)

The skill ships a reusable Electron widget in `references/exam-widget/`. It reads `plan.json`, shows the countdown + today's three blocks with chapter detail, supports check-off, week view, and **manual editing of any date**.

```powershell
python references/exam-widget/install_widget.py --project "F:\path\to\00_总控"
```

Installs Electron on first run, copies the UI/shell, writes `HKCU\...\Run\ExamWidget`, and starts it. Controls: drag topbar, click circles to check, “编辑” to change date/time/course/chapter, “恢复自动” to discard manual overrides, “重载” after regenerating `plan.json`.

| File | Role |
|---|---|
| `plan.json` | auto schedule from `make_multi_plan.py` |
| `custom_schedule.json` | per-date manual override, survives replanning |
| `widget_state.json` | check state + window position |

Full README: `references/exam-widget/README.md`. If the user only needs the plan, skip the widget; if they ask “每天提醒我 / 悬浮窗 / 桌面看板”, install it.

Full method, anti-patterns and examples: `references/multi-exam-plan.md`.

---

## Mode D: Packet audit and incremental supplement (资料审计)

Use when `06_复习/` already exists. Goal: find gaps, add only what is missing, never regenerate a good packet.

### D1. Eight checks

| # | Check | Pass standard | If fail |
|---|---|---|---|
| 1 | 考试情报 | 日期/题型/分值/范围/命题依据齐全 | 补 `00_说明.md` 情报表 |
| 2 | 范围覆盖 | 每章有知识点；排除章明确标注 | 补缺失章 |
| 3 | 题型匹配 | 模拟卷题型 = 真题题型 | 加题型专练 |
| 4 | 答案质量 | 选择逐项解释；计算有步骤；画图有标准图 | 补答案 |
| 5 | 难度梯度 | 基础/提高/挑战分布合理 | 加 1 套提高卷 |
| 6 | 时效性 | 政策/数据/案例在 12 个月内 | 加“2026 更新页” |
| 7 | 使用路径 | 先看什么、做几套、考前看什么 | 补 1 页使用说明 |
| 8 | 考前急救 | 1 页速查卡/答题模板 | 补速查卡 |

### D2. Output

Write `06_复习/00_审计与补充.md`:

```markdown
# 复习包审计（YYYY-MM-DD）
## 结论
- 已合格：...
- 已补：...
- 建议但未做：...
## 缺口表
| 检查项 | 现状 | 动作 | 新增文件 |
```

Add supplements as **new files** (`补充_计算题专练.pdf`, `2026更新_案例.md`, `考前1页纸.pdf`), not by editing existing PDFs. If a `.tex` source exists, patch it and recompile, but keep the old PDF until the new one compiles.

### D3. When to regenerate instead

Regenerate only if: exam format changed completely, >50% chapters missing, or the packet is for a different course edition. Otherwise supplement.

---

---

## Mode B: Review & Remediate (复盘补弱)

Use when the student uploads a finished paper, lists wrong questions, or names a weak topic. Goal: **diagnose → map to knowledge points → generate a personalized remedial set**.

### B1. Intake (ask first)

1. **Upload**: 答卷照片 / PDF / 手写答案文本；有标准答案就一起给。
2. **Scope**: 只复盘这一套，还是指定章节 / 整套资料？
3. **Target**: 下次考试时间；想要多少题（默认每个错点 2 道变式 + 1 道综合）。
4. **Privacy**: 提醒先裁掉姓名、学号、班级再上传。

### B2. Diagnose each wrong question

For every wrong or blank question, record:

| 字段 | 说明 |
|---|---|
| 题号 / 考点 | 对应知识点汇总里的标签 |
| 你的答案 / 正确答案 | 没有标答就写“待确认” |
| 错因 | 见下表七类 |
| 置信度 | 确定 / 待确认（无标答时） |

| 错因 | 典型表现 | 补法 |
|---|---|---|
| 概念不清 | 定义、条件、适用范围混淆 | 知识点补丁 + 基础题 |
| 方法不会 | 知道考什么，但不知道从哪下手 | 例题拆步骤 + 同型题 |
| 计算失误 | 思路对，结果/单位错 | 限时计算训练 + 检查清单 |
| 审题偏差 | 答非所问、漏看条件 | 关键词训练 + 换问法变式 |
| 步骤缺失 | 结果对但丢步骤分 | 对照评分标准补步骤 |
| 时间不够 | 会做但没写完 | 分层限时卷，不加量 |
| 完全空白 | 没学过或放弃 | 从零讲解 + 最小练习 |

**No standard answer**: ask for it, or judge from the textbook and mark "待确认"。Never invent a score.

### B3. Map to knowledge points

Use the same tags as `知识点汇总`. Build a table: 知识点 → 错题数 → 掌握度（红 / 黄 / 绿）。自述薄弱点优先于统计推测。

### B4. Generate the remedial set

Structure:

- **Part A 知识点补丁**：每个红点 1 页（定义 / 公式 / 易错点 / 1 道例题）。
- **Part B 变式题**：每个红点 2 道（基础 + 变式，换数字 / 情境 / 问法，**不重复原题**）。
- **Part C 综合题**：1–2 道跨知识点。
- **答案**：步骤 + 该步对应的错因提醒。简答按 §3.5.2 给完整作答，并示范怎样补上原答漏掉的一步。

Rules:
- 不抄原题；变式必须换情境或问法。
- 难度递进：基础 → 变式 → 综合。
- “时间不够”只做限时训练，不加题量。
- 复盘卷也要留答题空间（§3.5.1）。

### B5. 错题本 (cross-session)

Maintain `错题本.md` in the course folder:

| 日期 | 来源卷 | 题号 | 知识点 | 错因 | 次数 | 最近一次 |
|---|---|---|---|---|---|---|

- Append every review; merge rows with the same 知识点 + 错因 (increment 次数).
- Recurrent rows (次数 ≥2) become red points for the next review.
- Regenerate `错题本.pdf` on request; the 速查卡 pulls the top 10 by 次数.

### B6. Outputs

- `复盘报告.pdf`：错题表 + 错因分布 + 知识点掌握度 + 下一步建议
- `补弱卷.pdf` + `补弱卷_答案.pdf`
- `错题本.pdf`（累积）
- 可选：`知识点补丁.pdf`、`考前速查卡.pdf`

## 17 Mandatory Rules (apply to the relevant outputs)

```
1. Document class follows the chosen preset: default `ctexart` 12pt; 省墨讲义 uses `ctexbook` with `zihao=5`. Always `fontset=fandol` so it compiles without fontconfig.
2. ZERO emoji — use [CORE][KEY][NOTE][EXAM][TIP] labels
3. Tables: \medskip\begin{center}\begin{tabular}... — NEVER \begin{table}[h] inside tcolorbox
4. Headers: ENGLISH ONLY in fancyhdr
5. Colors: ALL \definecolor{}{RGB}{...} in preamble
6. Compile: xelatex twice; clean aux
7. tcolorbox titles: English or SHORT Chinese. NEVER put `[` or an ASCII comma inside the optional title
8. \uline{} → MUST have \usepackage[normalem]{ulem} in preamble
9. \begin{enumerate} count MUST equal \end{enumerate} count — COUNT THEM after writing
10. Exam files: leave \vspace after every written response (简答按作答长度; 论述 9--12 cm; 计算 8--12 cm; 编程 20--30 行; 画图 10--12 cm blank; 案例每小问 3--4 cm); never put 参考答案 inside exam files
11. Big questions must match the discipline: calculation / proof / diagram / programming / case / material analysis — never all essays
12. Verify calculation and programming answers before delivery (sympy / sample run); mark 已验算 or 待人工复核 in the answer file
13. Use the format settled in Step 0; DOCX is best-effort from a Markdown mirror (never convert PDF→DOCX)
14. For 5 sets, generate in batches (A–B, C–D, E + artifacts) and keep progress.md for resume
15. 知识点汇总 MUST include the necessary diagrams by default: 6--10 for 5--9 chapters, 10--15 for 10+ chapters; plan a figure inventory, use TikZ, caption every figure, and never wait for the user to ask
16. NEVER use grid / graph paper / dot grid in exam answer areas or scratch pages. Drawing questions and 草稿区 are blank space only; if axes are truly required, draw axes and labels, not a full grid
17. Answer files MUST include: (a) a detailed explanation for every multiple-choice option (why each option is right or wrong); (b) a standard answer figure for every drawing question; (c) step-by-step calculation and rubric. For short answers in exercises and solutions, follow §3.5.2 and references/exam-blueprint.md §7 (完整作答 + 逐点给分依据 + 易错修正，按用户详略要求调整)
```

## Common Errors (quick reference)

| Error | Fix |
|-------|-----|
| `\uline` undefined | Add `\usepackage[normalem]{ulem}` |
| enumerate mismatch → blank PDF | Remove stray `\end{enumerate}` |
| `Missing $ inserted` from tcolorbox title | Use English title, no `[` inside `[...]` |
| `Package pgfkeys Error: I do not know the key` in a box title | Remove the ASCII comma from the title or wrap the title in braces |
| `\cov`/`\plim` undefined (quant. courses) | `\DeclareMathOperator{\cov}{Cov}` / `\newcommand{\plim}{\operatorname{plim}}` |
| `\E`/`\var` already defined | Use `\mathbb{E}` or skip (amsmath conflict) |
| Read tool says "password-protected" | Use `pdftotext` instead (Read tool bug) |
| Chinese in fancyhdr | English only |

## Anti-Patterns

| Mistake | Fix |
|---------|-----|
| "summarize Ch1" as agent prompt | List every specific topic/formula/event |
| Forcing quantitative template on history | Step 2 type detection |
| Answers inside mock_exam.tex | Separate answer file always |
| Skipping quality check before compile | Step 5 on every file |
| Using Read for PDF → false encryption error | `pdftotext` first |
| No blank space under essay/case questions | Add `\vspace` per Step 3.5.1 |
| Making D/E harder by obscure or out-of-scope wording | Raise integration/judgment per §3.6 |
| D/E adding new chapters | D/E re-test the same scope at a higher cognitive level |
| Case box split across pages from its questions | `\newpage` before 论述/案例分析 (Step 3.5.3) |
| Exam requires the textbook / original case PDF | Rewrite the case self-contained (500--900 字) |
| Exam says "见教材第 X 页" | Print all conditions and data in the paper |
| Using slide terminology when the textbook differs | Use the authoritative source's term + the other in parentheses (§0.2) |
| Assuming "textbook is authoritative" for every course | Record the source per course; many courses examine the PPT |
| Assuming an exam format when no intel exists | Ask the user for format + scope; state assumptions on page 1 |
| Using the humanities template for 思政 | Use the IDEOLOGICAL template: official wording + 踩点给分 (§2.1, course-types.md) |
| 思政 answers written in colloquial wording | Add a 表述对照表 (口语 → 规范) |
| Engineering paper without formula sheet / blank graph space | Add them per course-types.md §2 |
| Humanities answer presented as the only possible view | Give a supported example and acceptable alternatives |
| Generating 4 PDFs for a 3-exam course | 2 base + 2 per exam = 8 files |
| Generic 20+10+10+5 format for every course | Extract real format in Step 0 first |

## Special Handling

**Bilingual courses (English exam + Chinese understanding):**
All output: Chinese explanations + English technical terms. Exam questions in English. Answers bilingual.

**User-provided priority list:**
Deepen the specified topics with comparisons and worked examples. Keep the definitions and application conditions for the other examinable topics.

**Massive courses (10+ chapters, 1000+ pages):**
Use the Step 1 chapter index to locate all assessed sections, including worked examples and exceptions in the middle of long chapters. Record any gaps in coverage.

**Missing/inaccessible materials:**
- User-provided cheat sheets / topic lists → use as primary content outline
- Standard textbook knowledge → use for well-known courses with a standard textbook
- Flag uncertainty in output: "Based on standard course content; verify with your materials"

## Reference Files

- `references/latex-format-rules.md` — Full preamble, tcolorbox styles, color definitions, compilation
- `references/course-types.md` — Per-type playbook: 思政 / 工科 / 文科 / 商科 / 投资学·金融 / 计算机 / 法学 / 医学 (question types, marking, answer space, fatal mistakes)
- `references/exam-blueprint.md` — Exam brief table, answer-space table, case/answer templates, delivery checklist
- `references/review-mode.md` — 复盘补弱：intake card, diagnosis table, report outline, remedial paper skeleton
- `references/study-plan.md` — 倒计时复习计划：输入、加权算法、14/10/7/5/3/2/1 天骨架、重排规则、反模式
- `references/make_plan.py` — 生成 `复习计划.md/.tex/.plan.json` 的脚本（按考试日期、每天小时、红黄绿知识点）
- `references/templates/plan.example.json` — 计划输入模板（可直接改课程/日期/知识点）
- `references/output-formats.md` — PDF vs DOCX pipeline (pandoc, reference.docx, caveats)
- `references/layout-presets.md` — 省墨讲义 / 彩框版 / 双栏速查 / 题目册+答案册
- `references/templates/ink-saving.tex` — 省墨讲义模板（可直接编译）
- `references/templates/figures.tex` — TikZ 图模板：时间线/分类树/曲线/损益图/空白答题区
- `references/exam_lint.py` — 跨卷去重 / 题量 / 难度分布检查
- `references/quality_check.py` — Automated pre-compilation checker
