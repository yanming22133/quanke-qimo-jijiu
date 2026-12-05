# 输入 $\to$ 输出完整示例（Examples）

下面提供 3 个从输入到最终渲染产物的完整实战示例，供快速复用。

---

## 示例 1：Markdown 大纲 $\to$ 交互式 HTML + 矢量 SVG

### 输入文件：`sample.md`
```markdown
# 商业分析速记总图
> 期末冲刺版 · 4级详尽考点

## 01 外部环境分析 [star:★★★★★]
### 宏观环境 PEST 模型
#### P 政治与法律环境
- 核心地位：具有强制性与直接性，构成企业生存发展的宏观制度边界
- 关键指标：税收政策、反垄断监管、知识产权法、环保与产业扶持政策
#### E 经济环境
- 核心地位：最直接影响市场供需关系、居民消费能力与企业融资成本
- 关键指标：GDP增速、利率、汇率、通货膨胀率与收入分配结构

## 02 业务层竞争战略 [hot:🔥 最高重点]
### 波特三大基本竞争战略
#### 低成本定位战略（成本领先） [hot:必考大题]
- 核心误区：绝不等于低质量与最低价，必须守住顾客可接受的基础质量底线
- 降本路径：通过规模经济、供应链整合与价值链再造使总成本低于竞争对手
- 经典案例：蜜雪冰城依托自建原料厂、全国冷链仓配与标准化爆款SKU构筑低价护城河
#### 产品差异化战略
- 核心前提：顾客愿意支付的品牌溢价必须大于创造差异化所付出的额外成本
- 核心风险：定价过高、差异失效（全员标新）、被低价平替模仿以及扩量稀释品牌调性
```

### 执行命令
```bash
python scripts/render.py -i sample.md -o out/business-mindmap.html --svg out/business-mindmap.svg --badge "考前冲刺版"
```

### 预期输出
1. `out/business-mindmap.html`：独立离线 XMind 交互页（自动分配左右侧与章节色板、支持双指缩放、背诵遮罩、搜索定位）。
2. `out/business-mindmap.svg`：干净的矢量贝塞尔思维导图，可直接拖入 PPT、Word 或浏览器打印。

---

## 示例 2：标准 JSON（含速记口诀 `note` 与精确配色）$\to$ 考前冲刺 HTML

### 输入文件：`strategy_ch5.json`
```json
{
  "id": "root",
  "label": "第五章 业务层战略冲刺图",
  "sub": "最高重点 · 4级原子考点",
  "note": "<strong>背诵主线：</strong>定位目标客群 → 价值链落地 → 五力防卫优势 → 风险 → 组织保障。",
  "children": [
    {
      "id": "b1",
      "side": "left",
      "short": "💰 低成本定位",
      "color": "#2563eb",
      "label": "低成本定位战略（成本领先）",
      "tag": { "type": "hot", "text": "必考" },
      "note": "<strong>记忆锚点：</strong>脑中想<strong>蜜雪冰城</strong>！",
      "children": [
        {
          "id": "b1-1",
          "label": "战略特征与获取路径",
          "children": [
            {
              "id": "b1-1-1",
              "label": "构建成本优势的五大关键领域",
              "children": [
                { "id": "b1-1-1-1", "label": "① 生产与物流优化：规模经济、高产能利用率、自动化产线与集中冷链配送" },
                { "id": "b1-1-1-2", "label": "② 供应链采购管控：大批量集采压价、长期战略协作，必要时自建原料厂" },
                { "id": "b1-1-1-3", "label": "③ 数字化提效赋能：用 ERP、大数据与 AI 精准预测销量并降低人力损耗" }
              ]
            }
          ]
        }
      ]
    },
    {
      "id": "b2",
      "side": "right",
      "short": "🌊 蓝海 ERRC",
      "color": "#dc2626",
      "label": "独特性定位（蓝海战略）",
      "tag": { "type": "star", "text": "高频论述" },
      "note": "<strong>口诀：</strong>剔减降本，增创蓝海（例：瑞幸咖啡）。",
      "children": [
        {
          "id": "b2-1",
          "label": "价值链重构框架",
          "children": [
            {
              "id": "b2-1-1",
              "label": "ERRC 四步动作框架",
              "children": [
                { "id": "b2-1-1-1", "label": "① 剔除（Eliminate）：彻底取消行业冗余要素（如瑞幸剔除昂贵大堂食第三空间）" },
                { "id": "b2-1-1-2", "label": "② 减少（Reduce）：将非核心要素降至行业以下（缩小门店面积、取消人工收银）" },
                { "id": "b2-1-1-3", "label": "③ 增加（Raise）：将痛点要素提至行业以上（高密度快取点位、高频爆款风味研发）" },
                { "id": "b2-1-1-4", "label": "④ 创造（Create）：创造行业从未提供的新价值（数字化裂变+高性价比现磨场景）" }
              ]
            }
          ]
        }
      ]
    }
  ]
}
```

### 执行命令
```bash
python scripts/render.py -i strategy_ch5.json -o out/ch5.html --storage-key strategy_ch5_v1
```

---

## 示例 3：多子 Agent 并发分片合并模式（适合整本书 / 500+ 节点）

当处理包含 6–10 个大章的整本教材时，推荐按如下流水线执行：
1. 启动 4–5 个并行子 Agent，每个子 Agent 只负责 1–2 章，输出独立的 JSON 数组分片（如 `part_1.json`、`part_2.json`……）。
2. 使用 `render.py` 的 `--merge` 参数一次性合并分片、执行结构质检（唯一 ID + 三级原子性审计）并生成最终 HTML：
```bash
python scripts/render.py \
  --merge part_0_1.json part_2_3.json part_5.json part_6.json part_7_8_9.json \
  --root-label "《战略管理》期末冲刺总图" \
  --root-sub "4级详尽考点 · 考前速记版" \
  -o unit/mindmap.html \
  --svg out/mindmap.svg
```
3. 检查终端打印的层级统计与审计报告，确保 `Duplicate IDs: 0` 且无复合三级标题告警即可交付。
