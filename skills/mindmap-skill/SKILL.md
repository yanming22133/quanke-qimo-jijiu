---
name: mindmap-skill
description: >-
  Generate interactive XMind-style 4-level knowledge mind maps (HTML, standalone SVG, or PNG)
  from course materials, textbooks, Markdown outlines, or JSON trees. Use this skill whenever
  the user asks to create a mind map, XMind diagram, chapter knowledge tree, or exam-cramming
  visual outline covering chapters and detailed sub-points.
---

# Mindmap Skill — XMind 风格知识思维导图制作工作流

将任意课程资料、项目文档、Markdown 大纲或 JSON 数据，转化为**结构严谨、4 级详尽、可交互、适合考前冲刺与知识梳理**的 XMind 风格思维导图（支持零依赖离线 HTML、矢量 SVG、可选 PNG）。

## 1. 触发条件
当用户提出以下任意需求时激活本 Skill：
- 要求将项目/文档/课程章节整理为 **XMind 风格思维导图**、知识树或全景导图；
- 要求制作**考前冲刺速记导图**（需含背诵遮罩、单章聚焦、搜索定位、手机双指缩放）；
- 提供 Markdown 多级列表或 JSON 大纲，希望渲染为美观的 HTML / SVG / PNG 思维导图。

## 2. 参考文档（按需加载）
- 层级规范、三级原子化铁律、JSON/Markdown 输入格式：[references/structure-rules.md](./references/structure-rules.md)
- 视觉配色、布局、字体与已验证的 CSS/移动端防坑指南：[references/style-guide.md](./references/style-guide.md)
- 输入 $\to$ 输出完整示例与渲染命令：[references/examples.md](./references/examples.md)
- 渲染脚本与模板：[scripts/render.py](./scripts/render.py)、[assets/template.html](./assets/template.html)

## 3. 标准工作流程（6 步闭环）

### Step 1：明确来源边界与目标受众
- 确认素材来源（例如：仅读 `unit/*.html`，或融合教材与补充稿；排除不考章节）。
- 确认核心用途（考前冲刺 / 汇报总览 / 精读笔记），据此决定是否启用 `tag`（`hot` / `star` / `trap`）和速记口诀 `note`。

### Step 2：提取全量目录并规划分片
- 列出所有一级模块（建议 6–10 个，左右平衡分配 `side: "left" | "right"`）。
- **多章并发提速策略**：当章节数 $\ge 4$ 时，按 1–2 章/组拆分，启动多个并行子 Agent（`invoke_subagent`）同时撰写各分片 JSON 到临时目录，最后统一合并校验。

### Step 3：按 4 级规范撰写大纲（JSON 或 Markdown）
严格遵守 [references/structure-rules.md](./references/structure-rules.md) 的两条铁律：
1. **三级标题单一化（原子考点）**：每个 Level 3 节点只能是一个独立知识点，**严禁**把多个概念用 `·` 或 `&` 混写在同一三级标题里（如禁止 `"概念特点 · 对手选择 · 先动与跟进"`）。
2. **四级内容逐条详写**：每个 Level 4 节点只写一条具体知识（定义/要素/公式/阈值/案例/避坑），**严禁**把多条要素压缩成无解释的标题串（如禁止 `"4特点：A · B · C · D"`）。

### Step 4：结构校验与质量审计
调用 [scripts/render.py](./scripts/render.py) 内置校验（`--validate-only` 或渲染时自动执行）：
- 确认 JSON/Markdown 解析无误、所有 `id` 严格唯一；
- 检查各层级节点数量分布，自动告警含 `·` / `&` 的疑似复合三级标题与疑似压缩四级行；
- 若发现不达标节点，立即拆分修正后再进入渲染。

### Step 5：渲染输出（HTML / SVG / PNG）
使用 [scripts/render.py](./scripts/render.py) 一键生成产物：
```bash
# 渲染交互式 XMind HTML（默认，零外部依赖，离线秒开）
python scripts/render.py -i outline.json -o output/mindmap.html --title "课程冲刺导图" --badge "XMind 冲刺版"

# 同时导出独立矢量 SVG（可嵌入文档或打印）
python scripts/render.py -i outline.md -o output/mindmap.html --svg output/mindmap.svg

# 可选导出高清 PNG（需本机安装 cairosvg 或 playwright）
python scripts/render.py -i outline.json -o output/mindmap.html --svg output/mindmap.svg --png output/mindmap.png
```

### Step 6：验收与集成
- 若输出为 HTML，用 `node --check` 校验内嵌脚本无语法错误；
- 确认交互特性完备：左右导图 / 向右逻辑图切换、1–4 级展开、顶部章节一键单章 4 级专注、背诵遮罩自测、关键词搜索、手机端双指缩放、4 级横向自动换行；
- 如项目存在主站导航（如 `index.html` / `site.js`），按需挂载入口链接。

## 4. 输出规范 Checklist
- [ ] **覆盖完整**：所有要求章节与分支知识点无遗漏，已排除明确不考内容。
- [ ] **三级原子化**：每个三级节点仅对应一个独立知识点。
- [ ] **四级详写**：每条四级节点有实质解释、公式、数字阈值或经典案例，单条控制在 18–55 字。
- [ ] **离线可用**：生成的 HTML 零 CDN 依赖，双击或部署 GitHub Pages 均可直接使用。
- [ ] **多端适配**：桌面端滚轮缩放+拖拽顺畅，移动端双指缩放不跳屏，4 级节点不坍塌成竖条。
