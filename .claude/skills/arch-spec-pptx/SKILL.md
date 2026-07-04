---
name: arch-spec-pptx
description: "技术方案类 PPT 自动化生成 Skill。从结构化 YAML 数据一键生成专业风格的技术方案 PPT，支持 7 种布局模板：封面页、支柱网格、方案对比、多维度对比表、决策矩阵、实施路线图、结论页。v2.1 修复所有硬编码：动态列数、动态字段映射、可扩展颜色系统、统一配置中心。"
---

# arch-spec-pptx - 技术方案 PPT 自动化生成 Skill（v2.1 通用版）

## 概述

本 Skill 用于从结构化 YAML 数据快速生成专业风格的技术方案 PPT，特别适用于技术方案对比、架构设计文档、项目规划报告等场景。

**v2.1 核心改进（硬编码漏洞全部修复）**：
- ✅ **动态列数**：`table`/`matrix`/`conclusion` 不再固定 3-4 列，支持任意列数
- ✅ **动态字段映射**：不再固定 `opt1_label`/`opt2_label`/`dim`，支持自定义 `field_mapping`
- ✅ **可扩展颜色系统**：不再只有 `high/mid/low` 三级，支持 `green/teal/blue/purple/amber/red` 等自定义语义颜色
- ✅ **统一配置中心**：80+ 硬编码 `Inches()` 统一到 `LayoutConfig` 类
- ✅ **列宽自适应**：支持自定义 `col_width_ratios`，默认平均分配
- ✅ **响应式布局**：`conclusion` 页超过 `max_cols` 自动换行，支持任意数量要点

---

## 快速开始

### 1. 环境准备

```bash
pip install python-pptx PyYAML
```

### 2. 三步生成 PPT

```bash
# 1. 按模板写 YAML
# 参考下方 YAML 数据结构规范

# 2. 调用通用渲染器
python render_universal.py your-spec.yaml output.pptx

# 3. 打开 PPT，微调完成
```

---

## 7 种布局模板速查

| 布局 ID | 用途 | 最佳元素数量 |
|---|---|---|
| `hero` | 封面页 | 1 个 |
| `pillar-grid` | 背景/设计原则/约束 | 4-5 个支柱（≤6 均分，>6 自动 4 列换行） |
| `deployment-grid` | 方案对比/技术选型 | 2 张卡片 |
| `table` | 多维度量化对比（**支持任意列数**） | 8-12 行 |
| `matrix` | 场景决策矩阵（**支持任意列数**） | 6-8 行 |
| `roadmap` | 分阶段实施路线 | 4 个阶段 |
| `conclusion` | 最终结论（**支持任意点数，超 4 自动换行**） | 4-6 个要点卡 |

---

## YAML 数据结构规范（v2.1 通用版）

### 完整模板

```yaml
meta:
  title: "方案主标题"
  subtitle: "方案副标题"
  version: "v1.0"
  date: "2026-06-17"
  author: "作者名称"
  footer: "页脚显示文字"

slides:
  # ===== 封面页 =====
  - id: hero
    layout: "hero"
    eyebrow: "TECHNICAL PROPOSAL"
    title: "大标题"
    lead: "副标题说明文字"
    thesis: "核心论点红框内文字"
    visual:
      title: "架构卡标题"
      subtitle: "架构卡副标题"
      layers:
        - name: "第一层名称"
          color: "blue"      # 可选：red/green/teal/blue/amber/purple
          title: "第一层标题"

  # ===== 支柱网格页 =====
  - id: background
    layout: "pillar-grid"
    eyebrow: "BACKGROUND"
    title: "页面大标题"
    lead: "页面引导说明文字"
    pillars:
      - num: "01"
        color: "teal"
        title: "支柱标题"
        desc: "支柱详细描述文字"

  # ===== 方案对比页 =====
  - id: comparison
    layout: "deployment-grid"
    eyebrow: "ARCHITECTURE"
    title: "页面大标题"
    lead: "页面引导说明文字"
    cards:
      - color: "blue"
        mode: "方案一标签"
        title: "方案一标题"
        desc: "方案一简要描述"
        pros: "优势描述文字"
        cons: "劣势描述文字"
        modules:
          - title: "模块1标题"
            desc: "模块1描述"
    note: "底部红色关键判断框文字"

  # ===== 对比表页（v2.1 支持任意列数） =====
  - id: comparison-table
    layout: "table"
    eyebrow: "COMPARISON"
    title: "表格标题"
    lead: "表格引导说明文字"
    table:
      # 【v2.1 新增】自定义列宽比例（可选，不写平均分配）
      col_width_ratios: [0.3, 0.25, 0.25, 0.2]
      # 【v2.1 新增】自定义字段映射（可选，不写自动推断）
      # 字段名由用户在 rows 中自定义，field_mapping 告诉渲染器哪个字段显示在哪列
      # 格式：[第一列字段, 数据列1, 数据列1颜色, 数据列2, 数据列2颜色, ...]
      field_mapping: ["dim", "status_label", "status_level", "target_label", "target_level"]
      # 表头（列数决定了表格的列数）
      headers: ["维度", "现状基线", "2026目标", "提升幅度"]
      rows:
        - dim: "对比维度名称"
          status_label: "现状值"
          status_level: "low"          # 颜色级别：high/green/teal/blue/mid/amber/low/red/purple
          target_label: "目标值"
          target_level: "high"
          improve_label: "提升幅度文字"  # 第4列数据，字段名与 field_mapping 对应

  # ===== 决策矩阵页（v2.1 支持任意列数） =====
  - id: decision-matrix
    layout: "matrix"
    eyebrow: "DECISION MATRIX"
    title: "矩阵标题"
    lead: "矩阵引导说明文字"
    matrix:
      # 【v2.1 新增】自定义图标映射（可选，不写用默认）
      icon_mapping:
        yes: {icon: "✓", color: "green"}
        no: {icon: "✗", color: "red"}
        maybe: {icon: "?", color: "amber"}
        new: {icon: "✨", color: "teal"}
      headers: ["场景", "方案A", "方案B", "方案C"]
      rows:
        - scenario: "场景名称"
          option1: { state: "yes", text: "✓ 推荐" }
          option2: { state: "no", text: "✗ 不适用" }
          option3: { state: "maybe", text: "? 待定" }
    notes:
      - title: "要点标题"
        color: "amber"
        text: "要点说明文字"

  # ===== 路线图页 =====
  - id: roadmap
    layout: "roadmap"
    eyebrow: "ROADMAP"
    title: "路线图标题"
    lead: "路线图引导说明文字"
    phases:
      - phase: "阶段一"
        duration: "0-4 周"
        color: "teal"
        title: "阶段一标题"
        tasks: ["任务1", "任务2", "目标：xxx"]

  # ===== 结论页（v2.1 支持任意数量要点，自动换行） =====
  - id: conclusion
    layout: "conclusion"
    eyebrow: "CONCLUSION"
    title: "结论标题"
    lead: "结论引导说明文字"
    final_points:
      - icon: "🎯"
        title: "要点1标题"
        text: "要点1详细说明"
      - icon: "💰"
        title: "要点2标题"
        text: "要点2详细说明"
      # 任意数量，超过 4 个自动换行显示
```

---

## 颜色语义规范（v2.1 可扩展）

### 内置颜色级别映射

| 颜色级别 | 等效名称 | 典型用途 |
|---|---|---|
| `high` / `green` / `good` | ✅ 绿色 `#2F7D5A` | 已完成、指标达标、推荐、优势 |
| `mid` / `amber` / `warning` | ⚠ 橙色 `#B7791F` | 进行中、待优化、混合、警告 |
| `low` / `red` / `bad` / `danger` | ✗ 红色 `#D71920` | 未开始、风险项、不推荐、劣势 |
| `teal` | ◆ 青色 `#0F8B8D` | 新增特性、技术创新、基础能力 |
| `blue` | ● 蓝色 `#2F6F9F` | 架构改进、技术底座、说明文字 |
| `purple` | ★ 紫色 `#6B5B95` | AI 特性、智能化、自动化 |

### 卡片/标签颜色（`color` 字段）

| 颜色名 | 用途 |
|---|---|
| `red` | 关键判断、警示、高风险 |
| `amber` | 中性、混合状态、待确认 |
| `green` / `teal` | 优势、可靠、已完成 |
| `blue` | 技术底座、说明 |
| `purple` | 智能化、AI 特性 |

---

## 内容字数建议

| 位置 | 建议最大字数 |
|---|---|
| 页面大标题 | 25 字 |
| 卡片标题 | 15 字 |
| 卡片描述 | 40 字 |
| 表格单元格 | 12 字 |
| pros/cons | 30 字 |
| 路线图任务 | 15 字 |

---

## 核心技术坑点与避坑

### 坑 1：中文显示为 Calibri / 方块

**根因**：python-pptx 默认只设置 `<a:latin>` 字体，中文需要 `<a:ea>` (East Asian) 字段

**解决方案（已内置）**：
```python
def _set_chinese_font(run, font_name="Microsoft YaHei"):
    run.font.name = font_name
    rPr = run._r.get_or_add_rPr()
    latin = rPr.makeelement(qn("a:latin"), {"typeface": font_name})
    ea = rPr.makeelement(qn("a:ea"), {"typeface": font_name})
    cs = rPr.makeelement(qn("a:cs"), {"typeface": font_name})
    rPr.extend([latin, ea, cs])
```

### 坑 2：GBK 编码输出异常

**现象**：Windows Git Bash 下 print emoji 报 `UnicodeEncodeError: 'gbk' codec can't encode character`

**解决方案（已修复）**：渲染器输出信息已改用纯 ASCII，不再包含 emoji

### 坑 3：表格列数不对应，数据丢失

**根因**：旧版硬编码 3 列结构，4 列数据第 4 列全空

**解决方案（v2.1 已修复）**：`field_mapping` 动态映射列数与数据，支持任意列数

### 坑 4：文本框溢出、重叠、挤压

**解决方案**：
1. YAML 编写时控制字数（参考上表）
2. 渲染时给每个元素足够的固定高度
3. 字号分级：标题 > 正文 > 标签 > 表格内容

### 坑 5：页脚与内容重叠

**解决方案**：卡片高度计算时预留 1cm 给页脚

---

## 最佳实践

### ✅ 推荐工作流
```
1. 方案讨论 → 写 Markdown 大纲
2. 大纲 → 转 YAML spec
3. 生成 PPT 预览，快速迭代
4. 微调细节 → 交付
```

### ❌ 不要做的事
- 不要在表格里放长句子（单元格限 12 字）
- 不要一屏塞超过 5 个要点
- 不要期望 100% 像素级与 HTML 一致（风格一致即可）
- **不要在 YAML 中包含 emoji 文本节点**（YAML 解析可能报编码错误）

---

## 渲染器脚本使用

### 推荐（新）：通用渲染器 v2.1

脚本位置：随本 skill 附带的 `render_universal.py`（放在 skill 目录下）

```bash
python render_universal.py your-spec.yaml output.pptx
```

### 旧版（v1.0，仅兼容旧 YAML 格式，不推荐新项目使用）

脚本位置：随本 skill 附带的 `render_fixed.py`（放在 skill 目录下）

```bash
python render_fixed.py your-spec.yaml output.pptx
```

---

## v2.1 通用渲染器升级说明

### 解决的问题

| 问题 | 旧版 v1.0 | 新版 v2.1 |
|---|---|---|
| 表格列数 | 固定 3 列 | 动态，由 `headers` 决定 |
| 数据字段名 | 固定 `dim/opt1_label/opt1_level` | 自定义 `field_mapping` |
| 颜色级别 | 仅 `high/mid/low` 三级 | 6 种语义颜色可扩展 |
| 矩阵列数 | 固定 3 列（场景+方案一+方案二） | 任意列数 |
| 结论点数 | 固定 4 点 | 任意点数，超 4 自动换行 |
| 列宽比例 | 硬编码 40%/30%/30% | 自定义 `col_width_ratios` |
| 布局参数 | 80+ 分散 `Inches()` | 统一 `LayoutConfig` 配置中心 |
| 图标映射 | 固定 yes/no/maybe | 可扩展 `icon_mapping` |

### 旧 YAML 兼容性

v2.1 渲染器**完全向后兼容**旧版 YAML 格式（`dim`/`opt1_label`/`opt2_label`/`scenario`/`option1`/`option2`），旧 spec 无需修改即可使用新渲染器。

---

## 参考资源

- 完整使用手册：随 skill 附带的使用手册
- 技术调研报告：随 skill 附带的调研报告
- python-pptx 官方文档：https://python-pptx.readthedocs.io/
