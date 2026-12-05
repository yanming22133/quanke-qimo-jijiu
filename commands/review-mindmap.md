---
name: review-mindmap
description: 单独生成 XMind 风格 4 级交互思维导图（离线 HTML / 矢量 SVG / 可选 PNG），支持左右导图/逻辑图切换、单章 4 级专注、背诵遮罩与移动端双指缩放
argument-hint: "<课程材料目录或大纲文件> [输出路径，默认 unit/mindmap.html]"
---

# `/review-mindmap` · 单独生成 XMind 风格 4 级交互思维导图

调用 `skills/mindmap-skill/SKILL.md` 及其零依赖渲染器 `skills/mindmap-skill/scripts/render.py`，将课程材料、复习站 `unit/*.html`、Markdown 大纲或 JSON 树，渲染为可离线打开的 **XMind 4 级交互思维导图（HTML / SVG / PNG）**。

## 执行步骤

1. **确认来源边界与考点范围**：
   - 明确读取范围（如：仅基于 `unit/*.html`，或融合教材/课件/补充稿），跳过明确不考章节。
2. **多章并行撰写 4 级知识树**：
   - 当章节数 $\ge 4$ 时，按 1–2 章/组启动并行子 Agent 分别生成各章 JSON 分片，加快完成速度。
   - 严格遵循 `skills/mindmap-skill/references/structure-rules.md` 两条铁律：
     - **三级单一原子考点**：每个 Level 3 节点仅对应 1 个独立知识点，严禁多主题拼接。
     - **四级逐条详写**：每条 Level 4 节点独立展开具体定义、要素、公式、阈值或案例（18–55 字），严禁只列标题串。
3. **质检与渲染输出**：
   - 运行 `python skills/mindmap-skill/scripts/render.py`（支持 `-i <md/json>` 或 `--merge <part1.json> <part2.json> ...`）：
     - 自动校验唯一 ID、各层级数量、疑似复合三级标题与压缩四级列表；
     - 输出离线交互式 HTML（`-o`），按需同步导出矢量 SVG（`--svg`）与高清 PNG（`--png`）。
4. **验收与挂载**：
   - 用 `node --check` 核验生成 HTML 的内嵌脚本无语法错误；
   - 若项目已有复习网站（`index.html` / `site.js`），可一键挂载到首页按钮与侧栏导航。
