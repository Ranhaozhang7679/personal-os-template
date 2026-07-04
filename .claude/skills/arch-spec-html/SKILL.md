---
name: arch-spec-html
description: 生成单页、自包含、编辑级风格的中文技术架构/方案长文档 HTML（灰白纸张底 + 红色品牌强调 + 低饱和多色功能编码 + 系统字体 + 内联 SVG 架构图，无 JS / 无外部依赖）。当用户要求生成"架构方案 / 技术方案 / 平台规划 / 设计提案"这类需要分章节、含图示与表格的中文长文档网页时使用。复刻自一份技术架构方案 HTML（原方案名略）的视觉系统。
---

# 中文技术架构方案 HTML 生成器

> 复刻自一份技术架构方案 HTML（原方案名略）的视觉与写作系统。
> 目标:调用本 Skill 产出的 HTML,在配色、排版、组件、内容气质上与原方案**同一套风格**,只替换领域内容。

---

## 0. 何时用 / 产出什么

**用本 Skill**:用户要的是一份"架构方案、平台规划、技术提案、系统设计说明"类的**单页中文长文档网页**(不是营销 landing、不是博客、不是后台 UI)。

**产出**:一个 `.html` 文件,满足三条硬约束:

1. **完全自包含**——所有 CSS 内联在 `<style>` 里,**不引任何外部字体/CSS/JS**;图片用**内联 SVG** 手绘,不外链图片。
2. **可双击打开**、可直接打印(带 `@media print`)、移动端可用(带断点)。
3. **风格与原方案一致**——同一套设计令牌、同一套组件、同一套配色语义。

**不要做的事**:不要用 Tailwind / Bootstrap / 任何框架;不要加动画 JS;不要引入图标字体(用色块、色条、SVG 形状代替图标);不要用鲜艳 web2.0 色。

---

## 1. 设计气质(一眼原则)

把这 7 条刻进每一处决策:

1. **编辑级技术文档,不是营销页**。结构 > 装饰。每个观点一个 section,标题清晰、留白充足、信息密度高。
2. **纸张感**。`body` 是浅灰 `#eef2f5`,`.page` 是白纸浮在上面。章节用 `border-bottom` 一根细线分隔,不用阴影分割。
3. **一红为主,多色仅做功能编码**。红色 `#d71920` 是唯一品牌强调色,贯穿 eyebrow、论点框、关键判断。其余 5 色(teal/green/amber/blue/purple)**只用来给组件分类、分层、分卡**,不是装饰花色。
4. **低饱和、稳重**。所有色都偏灰、偏深,**禁止荧光/纯原色**。
5. **字重做对比,而非字号**。大量 `800/900` 字重用于 eyebrow、标签、卡片标题;正文 `400-500`。
6. **系统字体、中文优先**。无网络字体。
7. **色条编码**。卡片靠 `::before` 伪元素的 4–6px 顶边/左边色条来分类,这是本风格的核心视觉签名。

---

## ★ 反换皮原则(最重要，先读这条)

本 Skill 复刻的是**视觉系统**，不是**信息架构**。同一 Skill 产出两份不同主题的文档，读者第一眼该觉得"是同一套设计语言"，但**章节编排、图表类型、叙事节奏必须各不相同**——否则就是换皮，生硬。

**锁死(必须一致):**
- 12 个设计令牌(色值/命名)、字体栈、`line-height`、`clamp()` 字号体系。
- 组件的**视觉语言**:色条编码、强调框(左色条+浅底)、卡片栅格、深色表头表格、深色结论区。
- 配色语义编码(§6)、内容写作语气(§7)、自包含约束(无外部依赖)。

**放开(必须由内容驱动，禁止照搬原方案):**
- **章节顺序与数量**:不要套原方案的"Target→Deployment→Architecture→收敛表→Layering→Extensibility→Reliability→Usability→AI→Roadmap→Conclusion"。先想"这个主题的信息架构该是什么"，再排章节。8 章和 13 章都行。
- **组件取舍**:附录 B 是"按需挑"，不是"全量抄"。该主题不需要的组件就别硬塞；同一组件可重复用或换用法。**禁止一一对照原方案逐组件填空。**
- **图表类型**(最易暴露换皮的地方):原方案的架构图是"多层条带 + 站点横排"的**拓扑图**，不等于所有主题都画这种图。按内容选型——
  - 产线/系统组成 → 站点拓扑图
  - 控制流/数据流 → **闭环框图**(带反馈回路)
  - 过程/规划 → **曲线图、时序图**(梯形/S 曲线、状态时序)
  - 多维评估 → 矩阵图
  - 层级 → 层栈/阶梯
  - 映射/对比 → 表格

  原方案没出现的图(曲线、时序、闭环框图)，只要符合配色与文字层级规范，**应当主动用**——这正是风格适应力的体现，不是违规。
- **hero 右侧**:不必照搬"三层栈 + 接口卡 + 工位条"。放最能代表该主题核心模型的小图(控制环、数据流、层级缩略)。

**写之前自问三句:**
1. 把两份文档并排，除了文字，**结构上能看出是两个不同主题吗**？看不出 → 重排。
2. 我是不是在照原方案逐章换词？是 → 停下，回到"这个主题该讲什么"。
3. 有没有原方案没用过、但更贴合本主题的图表？有 → 用上。

> 一句话:**视觉要像同一支笔，结构要像两篇不同的文章。**

---

## 2. 设计令牌(必须原样使用)

**禁止改这些色值/命名**。这是风格的基因。生成新文档时只组合它们,不另造色。

```css
:root {
  --ink: #1d2733;       /* 主文字:深蓝灰 */
  --dark: #111827;      /* 大标题:近黑 */
  --slate: #4b5563;     /* 次级文字:灰蓝 */
  --muted: #6b7280;     /* 弱化文字/标签:灰 */
  --line: #d9e2ea;      /* 标准边框线 */
  --pale: #f6f8fa;      /* 浅底卡片背景 */
  --red: #d71920;       /* ★品牌主强调色(论点/必有项/关键判断) */
  --teal: #0f8b8d;      /* 青绿(基础/首要) */
  --green: #2f7d5a;     /* 绿(可靠/数据) */
  --amber: #b7791f;     /* 琥珀(扩展/版本) */
  --blue: #2f6f9f;      /* 蓝(技术底座/接口) */
  --purple: #6b5b95;    /* 紫(AI/智能) */
  --white: #ffffff;
}
```

**强调框背景的成对配色**(色条 + 极浅底,必须成对出现):

| 语义 | 边框/色条 | 浅底背景 | 文字 |
| --- | --- | --- | --- |
| 红色论点(关键判断/必有) | `--red` | `#fff7f7` | `#3b1e20` |
| 绿色补充 | `--green` | `#f0f7f3` | `#2f5e49` |
| 蓝色说明 | `--blue` | `#f7fafc` / `#eef6fb` | `--slate` |
| 紫(AI) | `--purple` | `#efeaf5` | `#4a3d6b` |

---

## 3. 排版与字号系统

- **字体栈(原样)**:
  ```css
  font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", "Segoe UI", sans-serif;
  ```
- **行高**:`body { line-height: 1.62; }` 标题 `1.04–1.20`。
- **响应式字号用 `clamp()`**(关键,不要写死 px):
  - `h1`:`clamp(42px, 6vw, 76px)`,`line-height:1.04`
  - `h2`:`clamp(30px, 3.4vw, 46px)`,`line-height:1.16`
  - hero lead:`clamp(18px, 2.1vw, 23px)`
  - 正文/卡片:15–17px;标签/eyebrow/tiny:11–13px
- **section 内边距**:`padding: 72px clamp(28px, 6vw, 92px);`(hero 略小:`56px ... 42px`)。
- **断点**:`@media (max-width:960px)` 与 `(max-width:640px)` 两档,栅格在窄屏降列(5→2→1、4→2→1、2→1)。

---

## 4. 页面骨架(整体结构)

每个文档都按这个骨架组装,**顺序固定**:

```html
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>【方案标题】</title>
  <style> ...见附录 A 的完整样式表... </style>
</head>
<body>
<main class="page">
  <header class="hero"> ...英雄区... </header>

  <section> ...观点 1:目标/支柱... </section>
  <section> ...观点 2:部署/形态... </section>
  <section> ...观点 3:总体架构 + SVG 图... </section>
  <section> ...更多章节(对比表/分层/扩展/可靠性/易用/AI/路线图)... </section>

  <section class="conclusion"> ...深色底结论... </section>
</main>
<footer>【方案名】 · vX · 一句话定位 · 日期</footer>
</body>
</html>
```

**结构约定**:

- 每个普通 `<section>` 内部都以 `<div class="section-head">` 开头(eyebrow + h2 + p),再跟内容组件。
- section 之间靠 `border-bottom:1px solid #e8eef3` 分隔,**不要用大色块切分**(结论区 `.conclusion` 是唯一例外)。
- 章节数量建议 8–13 个;太短不够分量,太长读者疲劳。

---

## 5. 组件库

> 每个组件给出**用途 / HTML 骨架 / 关键样式要点**。完整 CSS 见附录 A,生成时直接套类名。

### 5.1 Hero(英雄区,每个文档必有一个)

左右两栏 grid:左=品牌标 + h1 大主张 + lead + thesis 论点框;右=一个"系统示意图卡"(`.system-board`,用色块和文字拼出方案的核心模型)。

- `.brand` + `.brand-mark`(10×32 红色竖条)+ 品牌名(13px/700/slate)。
- `h1`:`clamp(42px,6vw,76px)`,**一句话主张,口语化、有比喻**(原例:"…应该像一套可复制的设备操作系统")。
- `.lead`:一句话展开主张。
- `.thesis`:`border-left:5px solid var(--red)` + `#fff7f7` 底,把核心论点压成一段。
- 右栏 `.system-board`:白卡 + `box-shadow:0 24px 60px rgba(17,24,39,.10)`,内部用 `.board-stack` 三层栈(顶红/中绿/底蓝)+ `.board-iface`(虚线边接口卡)+ 横排 `.station` 工位条,模拟"方案的核心抽象"。

**关键**:hero 右侧的示意图是**方案的视觉一句话**,要用方案自己的概念(层级/模块/工位)去拼,不是通用装饰图。

### 5.2 Section / Eyebrow / section-head

```html
<div class="section-head">
  <div class="eyebrow">Target</div>        <!-- 全大写英文小标签,红色 -->
  <h2>目标是可复制交付，不是功能堆叠</h2>     <!-- 观点型标题,带判断 -->
  <p>这一段 lead 文字，用一句话铺陈本章核心...</p>
</div>
```

- `.eyebrow`:13px / `font-weight:800` / `text-transform:uppercase` / `color:var(--red)` / 下边距 10px。**用一两个英文词概括章节性质**:Target / Deployment / Architecture / Layering / Reliability / Usability / Roadmap / Conclusion 等。
- `h2`:`clamp(30px,3.4vw,46px)`,**必须是一个带判断的观点句**,不是名词短语(✅"目标是可复制交付,不是功能堆叠";❌"项目目标")。

### 5.3 thesis / note / *-note(强调框家族)

本风格的高频签名组件。**左边粗色条 + 浅底 + 加粗文字**,用来放"关键判断、人机边界、对外口径"等需要读者记住的结论。

- `.thesis` / `.deployment-note` / `.agent-note` / `.board-thesis`:红色系(`#fff7f7` + `--red` 左边框)。
- `.note`:蓝色系(`#f7fafc` + `--blue` 左边框 4px),用于架构图旁的说明列表(`.note-list`)。
- `.bspan` 绿、`.bedge` 灰虚线——次要强调。

**用法**:每个 section 末尾常放一个红色 `*-note` 收一句"关键判断",形成节奏。

### 5.4 卡片网格(本风格的主体)

一组高度一致的卡片,靠**顶部或左侧色条**做分类编码。生成时按内容数量选栅格:

| 组件类 | 栅格 | 色条位置 | 典型用途 |
| --- | --- | --- | --- |
| `.pillar-grid` | 5 列 | `border-top:4px` 轮换 5 色 | 目标支柱/价值主张 |
| `.deployment-grid` | 2 列 | `::before` 左侧 6px 色条 | 形态对比(必有 vs 可选) |
| `.agent-grid` | 3 列 | `::before` 顶部 4px 色条 | 智能体/角色/流程 |
| `.usability-grid` | 4 列 | `::before` 左侧 5px 色条 | 能力维度 |
| `.roadmap` | 4 列 | 无色条,带 `.tag` 阶段标 | 路线图阶段 |
| `.final-grid` | 5 列 | 深色底,白色描边 | 结论要点(在 `.conclusion` 内) |

**卡片内部统一模式**:`<small/标签> + <h3 标题> + <p/列表/dl 说明>`。数字用 `.num`(如 01/02/03)做编号点缀。

**色条轮换写法**(核心签名,务必保留):
```css
.usability-card::before { background: var(--teal); }
.usability-card:nth-child(2)::before { background: var(--blue); }
.usability-card:nth-child(3)::before { background: var(--green); }
.usability-card:nth-child(4)::before { background: var(--amber); }
```

### 5.5 figure + 内联 SVG 架构图(关键能力)

架构图、矩阵图**全部手写内联 SVG**,包在 `.figure` 里,顶部一个 `.figure-title` 两端对齐横条。

```html
<div class="figure">
  <div class="figure-title"><span>【图名】</span><span>【副标/视角】</span></div>
  <svg viewBox="0 0 1120 640" role="img" aria-label="【图说明】">
    <defs>
      <marker id="arrow" ...><path d="M0,0 L0,6 L9,3 z" fill="#64748b"/></marker>
      <style>
        .box{fill:#fff;stroke:#cfd9e2;stroke-width:2}
        .title{font:700 25px sans-serif;fill:#1d2733}
        .nodeTitle{font:700 20px sans-serif;fill:#1d2733}
        .small{font:500 17px sans-serif;fill:#4b5563}
        .tiny{font:600 14px sans-serif;fill:#64748b}
        .darkText{font:700 18px sans-serif;fill:#fff}
        .line{stroke:#64748b;stroke-width:2.4;fill:none;marker-end:url(#arrow)}
        .dash{stroke:#94a3b8;stroke-width:2;stroke-dasharray:7 7;fill:none;marker-end:url(#arrow)}
      </style>
    </defs>
    <!-- 外框底色 #f8fafc;实线=强依赖/数据流;虚线=可选/管理关系 -->
    ...矩形 + 文字 + 连线...
  </svg>
</div>
```

**SVG 风格约定**:

- 背景 `#f8fafc` 大框 + `#e2e8f0` 描边;节点白底 + `#cfd9e2` 描边。
- **语义填色块**:红块=可选驾驶舱/强调;`#1f2937` 深块=外部/客户系统;分层条用对应语义色(`#fff1f2` 红/`#eef7f5` 绿 等)。
- **连线**:`.line` 实线=强耦合/数据流;`.dash` 虚线=可选/管理/弱依赖。箭头统一用 `#arrow` marker。
- 文字层级:`title(25) > nodeTitle(20) > small(17) > tiny(14)`,全部 `sans-serif`。
- 配合右侧 `.note-list`(蓝边 `.note` 列表)做图文双栏(`.diagram-wrap` / `.split`)。

**矩阵图**:用 `m-title(22)/m-text(15)/m-small(13,白)` 三级文字,每格顶部一条语义色块做标题,见原方案"可靠性设计矩阵"。

### 5.6 software-table(对比/映射表)

```html
<table class="software-table">
  <thead><tr><th>现状（各自独立的软件）</th><th>收进平台后</th><th>是什么</th></tr></thead>
  <tbody>
    <tr><td>运控软件</td><td>设备平台</td><td>运控模块</td></tr>
    ...
  </tbody>
</table>
```

- 表头:`background:#1f2937`(深灰)、白字、左对齐。
- 首列:`font-weight:800` + `color:var(--dark)` + 固定宽(~18%),做行标题。
- 单元格:`vertical-align:top`,`border-top:1px solid #e7edf2`。
- 用于"现状→目标"映射、失效影响矩阵等。

### 5.7 layer-stack(层级栈)

分层架构用横条栈:每层 = 色块编号 + 层名 + 说明,三列 grid(80px 编号 / 230px 标题 / 1fr 说明)。

```html
<div class="layer-stack">
  <div class="layer">
    <div class="layer-code" style="background:#D71920">L5</div>
    <div class="layer-title">统一入口与智能辅助层</div>
    <div class="layer-desc">...</div>
  </div>
  ...
</div>
```

层级色按"从顶到底"用:`红 L5 → 青绿 L4 → 绿 L3 → 蓝 L2 → 琥珀 L1`(高频对外→底层硬件)。

### 5.8 ladder(扩展阶梯)

横向 5 级 `→` 串联的演进/组合关系(基元→模块→配方→设备→线体),每级 `.rung` 顶部 4px 色条 + 小标签 + 大词 + 例。

- 色条按"由弱到强":`--slate → --blue → --green → --amber → --red`。
- 级间用 `.arr`(灰、`→`、22px/900)分隔;`@media(max-width:860px)` 时换行并旋转箭头 90°。

### 5.9 module-strip(模块标签条)

一行 4 列小方块,列出模块名(如"操作员界面/工程师界面/平台底座/配方…")。灰底 `#f4f7f9` + `#dfe7ed` 描边,12px/800。用于卡片内"包含哪些模块"的速览。

### 5.10 conclusion(深色结论区,每个文档必收尾)

整段反色:`background:#151c25`,白字,eyebrow 变 `#ffb4b8`。内含 `.final-grid`(5 列要点卡,半透明白描边 `rgba(255,255,255,.18)` + `rgba(255,255,255,.04)` 底)。**全文唯一的深色块**,用来做强收束。

### 5.11 footer

白底、`--muted` 灰、13px。一行:`【方案名】 · vX · 【一句话定位】 · 日期`。

---

## 6. 配色语义编码表(颜色 = 含义)

**生成时按语义选色,不要凭喜好**:

| 色 | 语义 | 典型落位 |
| --- | --- | --- |
| `--red` 红 | 品牌/核心论点/必有项/关键判断/AI 警示 | brand-mark、eyebrow、thesis/note、conclusion eyebrow、L5 顶层、ladder 终点、必有部署卡 |
| `--teal` 青绿 | 基础/首要/异常恢复 | 第一支柱、核心部署卡、usability 首卡、L4 |
| `--green` 绿 | 可靠/数据/闭环 | 可靠支柱、board-stack 中层、L3、数据可靠 |
| `--amber` 琥珀 | 扩展/版本/路线 | 可复制支柱、agent 第三、L1、版本可控 |
| `--blue` 蓝 | 技术底座/接口/说明 | layer-code、board-stack 底层、`.note` 左边框、L2、实时控制 |
| `--purple` 紫 | AI/智能/可观测 | board-ai、agent 卡顶条、运行可观测 |
| `--slate/muted/ink/dark` | 中性文字与边框 | 正文/标签/线 |

**一句话**:红=主张,蓝=技术,绿=可靠,青绿=基础,琥珀=演进,紫=AI。

---

## 7. 内容写作规范(中文技术方案语气)

风格不仅在 CSS,更在文字。遵守:

1. **标题写判断,不写名词**。✅"可靠性来自清晰边界、本地闭环和可观测运行";❌"可靠性设计"。
2. **eyebrow 用一个英文概念词**:Target / Deployment / Architecture / Layering / Extensibility / Reliability / Usability / Roadmap / Conclusion。中文文档里夹英文 eyebrow 是本风格签名。
3. **正文短句、口语化、有对比**。常用"不是 A,而是 B""对外…对内…""换 X 只换 Y"这类对照结构。
4. **每个观点先给结论,再给支撑**:section-head 的 lead 先下判断,组件再展开。
5. **关键判断用红色 note 收口**:每章末尾压一句"关键判断:…"。
6. **术语保留英文/缩写**:HMI、PLC、AOI、SFC、SN、CT、UPH、RPO 等不翻译。
7. **数字与编号**:支柱用 `01/02/03`;阶段用"阶段 1/2/3/4";层级用 `L1–L5`。
8. **列表用 `<ul>` 短项**,每项一句,不写长段落;表格用"现状→目标→是什么"三段式。

---

## 8. 生成流程(调用本 Skill 时按此执行)

1. **先定信息架构(不要照搬原方案章节)**:先想"这个主题该讲什么、配什么图",排出**属于该主题**的章节(8–13 个),而不是套原方案的固定顺序。详见 ★ 反换皮原则。
2. **列大纲并选图**:先输出"eyebrow + h2"清单 + 每章打算用什么组件/图表,让用户先对**结构与图表选型**确认,再写代码。
3. **拷附录 A 的完整 `<style>`**:作为 `<head>` 里唯一的样式,**不增删类名、不改色值**(确有新组件才新增类,且沿用令牌)。
4. **按骨架组装 body**:hero → 若干 section(每个 = section-head + 组件)→ conclusion → footer。
5. **画 SVG**:需要架构图/矩阵时手写内联 SVG,遵循 §5.5 的 class 与配色。
6. **配色按语义**:查 §6 表选色,不要随机分配。
7. **核对断点**:确保 960/640 两档栅格降列正常。
8. **自检**:跑一遍 §9 清单。

> 若用户只要"某一节"或"换个主题的整篇",同样套本系统;若是营销页/后台/dashboard,**不要用本 Skill**。

---

## 9. 自检清单(交付前逐条核对)

- [ ] 单文件、零外部依赖(无 CDN、无外链字体/图、无 JS)。
- [ ] `<html lang="zh-CN">`、`<meta viewport>`、`<title>` 齐全。
- [ ] `:root` 12 个令牌变量**一字未改**。
- [ ] 字体栈与 `line-height:1.62` 原样。
- [ ] hero 有左主张 + 右示意图卡;h1 是带比喻的判断句。
- [ ] 每个 section 都有 `eyebrow(红/英文) + h2(判断句) + p`。
- [ ] 至少用到 3 种卡片栅格,且色条 `nth-child` 轮换正确。
- [ ] 至少 1 张内联 SVG 架构图,实线/虚线、`#arrow` marker、文字三级层级正确。
- [ ] 至少 1 张 `software-table`(深色表头 + 首列加粗)。
- [ ] 配色严格按 §6 语义,**没有**荧光色/纯原色/多余新色。
- [ ] 红色 `*-note` 强调框用于"关键判断",不过度堆砌。
- [ ] 全文以 `.conclusion` 深色块 + `.final-grid` 收尾。
- [ ] footer 一行:方案名 · 版本 · 定位 · 日期。
- [ ] `@media (960px / 640px / print)` 三段都在。

---

## 10. 常见陷阱与避坑指南(实战沉淀)

> 本章节来自真实项目踩坑经验，每一条都对应过线上 bug。新增组件或修改样式前必读。

### 10.1 CSS 媒体查询陷阱

| 陷阱 | 后果 | 避坑方案 |
|---|---|---|
| **同一断点内属性重复定义** | 如 `960px` 断点内 `.layer` 的 `grid-template-columns` 写两次，后者覆盖前者，导致移动端布局失效 | 媒体查询内每个属性只写一次；写完后 grep 检查同一属性是否重复 |
| **断点覆盖不全** | 只做了 960px，640px 没跟上，导致手机端溢出 | 每次新增栅格组件，必须同步在 960px 和 640px 两个断点加降列规则 |
| **忘记 `print` 断点** | 打印时分页错乱、hero 占整页、section 被截断 | 所有长文档必须有 `@media print`，核心规则：`body { background: #fff; }` + `.hero { min-height: auto; }` + `section { break-inside: avoid; }` |

### 10.2 颜色语义与令牌约束

| 陷阱 | 后果 | 避坑方案 |
|---|---|---|
| **私自新增色值** | 破坏视觉一致性，出现"为什么这张卡颜色怪怪的" | 只允许用 §2 的 12 个设计令牌；新增色必须是语义需要且补到 `:root` |
| **CSS 变量降级不足** | 旧版浏览器(如某些内嵌 WebView)不支持 `var(--rc)` 动态色条，ladder 全白 | 用 CSS 变量做动态色条时，必须补 `nth-child` 降级方案：见附录 A `.rung` 后的降级样例 |
| **色条语义不匹配** | 如"门禁层"用了绿色、"基础层"用了红色，用户读反 | 严格按 §6 配色语义编码表；写完后整体扫一遍：红=关键/门禁，绿=可靠/数据，蓝=技术底座 |

### 10.3 表格与数据一致性

| 陷阱 | 后果 | 避坑方案 |
|---|---|---|
| **表头与表格行数不匹配** | 如"10 个 Issue"只列了 6 行，用户疑惑剩下 4 个去哪了 | 表格顶部标注数量时，必须确保 tbody 行数一致；展示不全加"(部分展示)"标注 |
| **首列宽度写死过小** | 中文文字折成竖排，严重影响阅读 | `.software-table td:first-child { width: 18%; min-width: 120px; }` 给保底宽度 |
| **长表格 640px 以下横向溢出** | 手机端右部内容被切掉 | 640px 断点加：`.software-table { display: block; overflow-x: auto; }` + 字体缩小到 12–13px |

### 10.4 SVG 架构图常见坑

| 陷阱 | 后果 | 避坑方案 |
|---|---|---|
| **SVG 文字在小屏被挤成一团** | 手机端字号 25px → 实际显示只有 5px，完全不可读 | SVG 内部 `<style>` 也必须加媒体查询断点：`@media (max-width: 640px) { .title { font-size: 14px; } .nodeTitle { font-size: 12px; } }` |
| **箭头 marker 重复定义** | 多个 SVG 各定义一个 `#arrow`，ID 冲突导致后加载的图箭头失效 | 所有 SVG 统一用同一个 marker ID；或每个图加前缀 `#arrow-xxx` |
| **viewBox 宽高比与显示区域不匹配** | 图被拉伸变形或两边留白过多 | viewBox 建议 1120×640(1.75:1)，与大多数显示区域比例一致 |
| **线宽太细打印看不清** | 打印输出后虚线变成"断断续续" | 实线至少 `stroke-width: 2`，虚线至少 `stroke-width: 2`，`stroke-dasharray` 用 `7 7` 不要太密 |

### 10.5 响应式栅格降列规则

| 组件 | 960px 降列 | 640px 降列 | 易错点 |
|---|---|---|---|
| pillar-grid (5 列) | → 2 列 | → 1 列 | 5→2 时第 5 个单独占一行，是正常的 |
| final-grid (5 列) | → 2 列 | → 1 列 | 同上，结论区 5 张卡在手机端垂直堆叠 |
| usability-grid (4 列) | → 2 列 | → 1 列 | 不要 4→1 直接跳，中间 2 列过渡 |
| agent-grid (3 列) | → 2 列 | → 1 列 | 3→2 时第 3 个单独占一行 |
| kanban (4 列) | → 2 列 | → 1 列 | 看板泳道降列后必须同步缩小卡片内文字字号 |

### 10.6 文案与数据校验(最后一步必做)

交付前花 3 分钟做一次"数据一致性巡检"：

1. **数量核对**：所有提到"共 N 个/共 X 项"的地方，跟实际表格/卡片数量对一遍
2. **前后一致**：hero 里说的"6 周路线图"，后面 roadmap 是不是真有 6 周内容
3. **数字单位**：工期是"人周"还是"人天"，有没有写错单位
4. **术语统一**：同一概念前后不要一会儿叫"看板"一会儿叫"任务面板"
5. **链接检查**：所有内部引用(如"见 §3.2")是不是真有对应章节

---

### 附录 A:完整基础 `<style>`(可直接整段复制到 `<head>`)

> 这是风格的"真源"。生成新文档时,**原样粘贴**,再按需复用类名组合内容。已按组件分组加中文注释。配色变量见 §2。

```css
:root {
  --ink: #1d2733;
  --dark: #111827;
  --slate: #4b5563;
  --muted: #6b7280;
  --line: #d9e2ea;
  --pale: #f6f8fa;
  --red: #d71920;
  --teal: #0f8b8d;
  --green: #2f7d5a;
  --amber: #b7791f;
  --blue: #2f6f9f;
  --purple: #6b5b95;
  --white: #ffffff;
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", "Segoe UI", sans-serif;
  color: var(--ink);
  background: #eef2f5;
  line-height: 1.62;
}
.page { background: var(--white); }

/* ===== Hero 英雄区 ===== */
.hero {
  min-height: 88vh;
  display: grid;
  grid-template-columns: minmax(0, 1.02fr) minmax(420px, 0.98fr);
  gap: 48px;
  align-items: center;
  padding: 56px clamp(28px, 6vw, 92px) 42px;
  background: linear-gradient(120deg, rgba(255,255,255,.98) 0%, rgba(255,255,255,.92) 54%, rgba(242,246,249,.96) 100%);
  border-bottom: 1px solid #e5ebf0;
}
.brand { display: flex; align-items: center; gap: 12px; margin-bottom: 34px; color: var(--slate); font-size: 13px; font-weight: 700; }
.brand-mark { width: 10px; height: 32px; background: var(--red); display: inline-block; }
h1 { margin: 0; max-width: 860px; font-size: clamp(42px, 6vw, 76px); line-height: 1.04; color: var(--dark); }
.hero .lead { margin: 26px 0 30px; max-width: 760px; font-size: clamp(18px, 2.1vw, 23px); color: var(--slate); }
.thesis { padding: 20px 22px; border-left: 5px solid var(--red); background: #fff7f7; max-width: 780px; font-size: 17px; color: #3b1e20; }
.hero-visual { min-height: 540px; display: flex; align-items: center; justify-content: center; }

/* hero 右侧系统示意图卡(按方案核心模型自定义内部结构) */
.system-board { width: min(100%, 640px); border: 1px solid #dbe4ea; background: #fff; box-shadow: 0 24px 60px rgba(17, 24, 39, .10); padding: 26px; }
.board-title { display: flex; justify-content: space-between; align-items: center; margin-bottom: 18px; font-size: 13px; color: var(--muted); font-weight: 700; }
.board-thesis { margin-top: 10px; padding: 11px 13px; border-left: 4px solid var(--red); background: #fff7f7; font-size: 12.5px; font-weight: 600; color: #3b1e20; line-height: 1.55; }
.board-thesis b { color: var(--red); }
.board-main { display: grid; grid-template-columns: minmax(0, 1fr) 132px; gap: 10px; align-items: stretch; margin-top: 12px; }
.board-stack { display: grid; gap: 8px; }
.stk { border: 1px solid #d9e2ea; padding: 14px; }
.stk strong { display: block; color: var(--ink); font-size: 15px; margin-bottom: 5px; }
.stk span { display: block; color: var(--slate); font-size: 12px; line-height: 1.5; }
.stk small { display: block; color: var(--muted); font-size: 11px; font-weight: 800; margin-bottom: 6px; letter-spacing: .04em; }
.stk-top { background: #fff1f2; border-color: #f2c8cb; border-left: 5px solid var(--red); }
.stk-mid { background: #f0f7f3; border-color: #b9ddd0; border-left: 5px solid var(--green); }
.stk-base { background: #eef6fb; border-color: #c9d8e5; border-left: 5px solid var(--blue); }
.board-iface { border: 1px dashed #94a3b8; background: #f1f5f9; padding: 12px 10px; display: flex; flex-direction: column; align-items: center; gap: 7px; text-align: center; }
.board-iface strong { color: var(--ink); font-size: 14px; }
.board-iface > span { color: var(--slate); font-size: 11px; font-weight: 600; }
.board-iface .ifchip { background: #fff; border: 1px solid #cfd9e2; padding: 5px 0; width: 100%; font-size: 12px; font-weight: 700; color: #334155; }
.board-iface .ifnote { margin-top: 2px; color: #991b1b; font-weight: 700; }
.board-ai { margin-top: 8px; border-left: 4px solid var(--purple); background: #efeaf5; padding: 9px 13px; font-size: 12px; font-weight: 700; color: #4a3d6b; }
.board-ai b { color: var(--purple); }
.board-flow { margin-top: 14px; display: grid; grid-template-columns: repeat(5, 1fr); gap: 8px; }
.station { background: #f4f7f9; border: 1px solid #dfe7ed; padding: 10px 6px; text-align: center; font-size: 12px; font-weight: 700; color: var(--slate); }

/* ===== Section / section-head / eyebrow ===== */
section { padding: 72px clamp(28px, 6vw, 92px); border-bottom: 1px solid #e8eef3; }
.section-head { max-width: 1000px; margin-bottom: 34px; }
.eyebrow { color: var(--red); font-size: 13px; font-weight: 800; text-transform: uppercase; margin-bottom: 10px; }
h2 { margin: 0; font-size: clamp(30px, 3.4vw, 46px); line-height: 1.16; color: var(--dark); }
.section-head p { margin: 16px 0 0; color: var(--slate); font-size: 17px; max-width: 920px; }

/* ===== pillar-grid 五色支柱 ===== */
.pillar-grid { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 18px; }
.pillar { border-top: 4px solid var(--teal); background: var(--pale); padding: 22px; min-height: 245px; }
.pillar:nth-child(2) { border-top-color: var(--green); }
.pillar:nth-child(3) { border-top-color: var(--amber); }
.pillar:nth-child(4) { border-top-color: var(--blue); }
.pillar:nth-child(5) { border-top-color: var(--red); }
.pillar .num { color: var(--muted); font-size: 13px; font-weight: 800; margin-bottom: 24px; }
.pillar h3 { font-size: 26px; margin: 0 0 12px; color: var(--dark); }
.pillar h4 { margin: 0 0 10px; font-size: 17px; color: var(--ink); }
.pillar p { margin: 0; font-size: 15px; color: var(--slate); }

/* ===== deployment-grid 形态对比卡 ===== */
.deployment-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px; align-items: stretch; }
.deployment-card { border: 1px solid var(--line); background: #fff; padding: 26px; min-height: 310px; position: relative; overflow: hidden; }
.deployment-card::before { content: ""; position: absolute; left: 0; top: 0; width: 6px; height: 100%; background: var(--teal); }
.deployment-card:nth-child(2)::before { background: var(--red); }
.deployment-card .mode { color: var(--muted); font-size: 13px; font-weight: 800; margin-bottom: 10px; }
.deployment-card h3 { margin: 0 0 14px; color: var(--dark); font-size: 27px; }
.deployment-card p { margin: 0; color: var(--slate); font-size: 16px; }
.module-strip { margin-top: 22px; display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; }
.module-strip span { display: block; min-height: 40px; padding: 10px 6px; background: #f4f7f9; border: 1px solid #dfe7ed; color: var(--slate); text-align: center; font-size: 12px; font-weight: 800; }
.deployment-note { margin-top: 22px; border-left: 5px solid var(--red); background: #fff7f7; padding: 16px 18px; color: #3b1e20; font-weight: 700; }

/* ===== figure + note-list 图文双栏 ===== */
.diagram-wrap { display: grid; grid-template-columns: minmax(0, 1.2fr) minmax(320px, .8fr); gap: 28px; align-items: stretch; }
.figure { background: #fff; border: 1px solid var(--line); padding: 22px; overflow: hidden; }
.figure-title { display: flex; justify-content: space-between; color: var(--muted); font-size: 13px; font-weight: 700; margin-bottom: 10px; }
svg { max-width: 100%; height: auto; display: block; }
.note-list { display: grid; gap: 14px; }
.note { border-left: 4px solid var(--blue); background: #f7fafc; padding: 16px 18px; color: var(--slate); font-size: 15px; }
.note strong { color: var(--dark); display: block; margin-bottom: 4px; font-size: 16px; }

/* ===== split 双面板 ===== */
.split { display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }
.plain-panel { border: 1px solid var(--line); background: #fff; padding: 24px; }
.plain-panel h3 { margin: 0 0 14px; color: var(--dark); font-size: 22px; }
.plain-panel p, .plain-panel li { color: var(--slate); font-size: 15px; }
.plain-panel ul { margin: 0; padding-left: 20px; }

/* ===== software-table 对比/映射表 ===== */
.software-table { width: 100%; border-collapse: collapse; background: #fff; border: 1px solid var(--line); font-size: 15px; }
.software-table th { text-align: left; background: #1f2937; color: #fff; padding: 15px 18px; font-size: 14px; }
.software-table td { padding: 16px 18px; border-top: 1px solid #e7edf2; vertical-align: top; color: var(--slate); }
.software-table td:first-child { color: var(--dark); font-weight: 800; width: 18%; }
.software-table td:nth-child(2) { width: 20%; color: #334155; }

/* ===== layer-stack 层级栈 ===== */
.layer-stack { display: grid; gap: 10px; max-width: 1120px; }
.layer { display: grid; grid-template-columns: 80px 230px minmax(0, 1fr); align-items: center; gap: 14px; border: 1px solid #e1e8ee; background: #fff; padding: 14px 18px; }
.layer-code { font-weight: 900; color: #fff; text-align: center; padding: 7px 0; background: var(--blue); }
.layer-title { font-weight: 800; color: var(--dark); }
.layer-desc { color: var(--slate); font-size: 15px; }

/* ===== ladder 扩展阶梯 ===== */
.ladder { display: flex; align-items: stretch; gap: 0; margin: 4px 0 26px; max-width: 1180px; }
.rung { flex: 1; border: 1px solid var(--line); border-top: 4px solid var(--rc); background: #fff; border-radius: 11px; padding: 14px 14px 13px; box-shadow: 0 8px 22px rgba(20,30,50,.05); display: flex; flex-direction: column; gap: 5px; }
.rung .lv { font-size: 11px; font-weight: 800; color: var(--rc); letter-spacing: .02em; }
.rung b { font-size: 17px; font-weight: 900; color: var(--ink); }
.rung .ex { font-size: 12px; color: var(--muted); line-height: 1.5; }
.arr { display: flex; align-items: center; font-size: 22px; color: #c2cdd9; font-weight: 900; padding: 0 9px; flex: 0 0 auto; }
@media (max-width: 860px) { .ladder { flex-wrap: wrap; } .arr { transform: rotate(90deg); padding: 4px 0; } }

/* ===== agent-grid 智能体/角色卡 ===== */
.agent-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 18px; align-items: stretch; }
.agent-card { border: 1px solid var(--line); background: #fff; padding: 22px; min-height: 300px; position: relative; }
.agent-card::before { content: ""; position: absolute; left: 0; top: 0; width: 100%; height: 4px; background: var(--purple); }
.agent-card:nth-child(2)::before { background: var(--teal); }
.agent-card:nth-child(3)::before { background: var(--amber); }
.agent-card h3 { margin: 0 0 10px; font-size: 21px; color: var(--dark); }
.agent-card p { margin: 0 0 14px; color: var(--slate); font-size: 15px; }
.agent-card dl { margin: 0; display: grid; gap: 10px; }
.agent-card dt { font-weight: 800; color: var(--dark); font-size: 14px; }
.agent-card dd { margin: -8px 0 0; color: var(--muted); font-size: 14px; }
.agent-note { margin-top: 18px; border-left: 5px solid var(--red); background: #fff7f7; padding: 16px 18px; color: #3b1e20; font-weight: 700; }

/* ===== usability-grid 能力维度卡 ===== */
.usability-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 18px; }
.usability-card { border: 1px solid var(--line); background: #fff; padding: 22px; min-height: 235px; position: relative; }
.usability-card::before { content: ""; position: absolute; left: 0; top: 0; width: 5px; height: 100%; background: var(--teal); }
.usability-card:nth-child(2)::before { background: var(--blue); }
.usability-card:nth-child(3)::before { background: var(--green); }
.usability-card:nth-child(4)::before { background: var(--amber); }
.usability-card h3 { margin: 0 0 12px; color: var(--dark); font-size: 20px; }
.usability-card p { margin: 0; color: var(--slate); font-size: 15px; }

/* ===== roadmap 路线图 ===== */
.roadmap { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }
.phase { background: #fff; border: 1px solid #dfe7ed; padding: 22px; min-height: 220px; }
.phase .tag { display: inline-block; padding: 4px 9px; margin-bottom: 18px; background: #f2f5f8; color: var(--slate); font-size: 12px; font-weight: 800; }
.phase h3 { margin: 0 0 10px; font-size: 20px; color: var(--dark); }
.phase p { margin: 0; font-size: 15px; color: var(--slate); }

/* ===== conclusion 深色结论区 ===== */
.conclusion { background: #151c25; color: #f8fafc; }
.conclusion h2, .conclusion .eyebrow { color: #fff; }
.conclusion .eyebrow { color: #ffb4b8; }
.conclusion p { color: #d5dde5; }
.final-grid { display: grid; grid-template-columns: repeat(5, 1fr); gap: 18px; margin-top: 34px; }
.final-item { border: 1px solid rgba(255,255,255,.18); padding: 22px; min-height: 180px; background: rgba(255,255,255,.04); }
.final-item strong { display: block; color: #fff; margin-bottom: 10px; font-size: 18px; }
.final-item span { color: #cfd8e3; font-size: 14px; }

/* ===== footer ===== */
footer { padding: 28px clamp(28px, 6vw, 92px); color: var(--muted); font-size: 13px; background: #fff; }

/* ===== 响应式断点 ===== */
@media (max-width: 960px) {
  .hero, .diagram-wrap, .split, .deployment-grid { grid-template-columns: 1fr; }
  .hero { min-height: auto; }
  .pillar-grid, .roadmap, .final-grid, .usability-grid { grid-template-columns: 1fr 1fr; }
  .layer { grid-template-columns: 64px 1fr; }
  .layer-desc { grid-column: 2; }
}
@media (max-width: 640px) {
  section { padding: 48px 20px; }
  .hero { padding: 38px 20px; }
  .pillar-grid, .roadmap, .final-grid { grid-template-columns: 1fr; }
  .board-flow, .module-strip { grid-template-columns: 1fr 1fr; }
  .agent-grid, .usability-grid { grid-template-columns: 1fr; }
  .software-table { font-size: 13px; }
  .software-table th, .software-table td { padding: 12px; }
}
@media print {
  body { background: #fff; }
  .hero { min-height: auto; }
  section { break-inside: avoid; }
}
```

---

## 附录 B:组件 → 用途速查(写内容时按需挑)

| 想表达 | 用哪个组件 |
| --- | --- |
| 一句话核心主张 + 方案模型图 | Hero(左主张 / 右 `.system-board`) |
| N 个并列价值/目标(3–5) | `.pillar-grid`(顶边五色) |
| 两种形态对比(必有 vs 可选) | `.deployment-grid` + `.module-strip` + `.deployment-note` |
| 总体架构图 + 要点说明 | `.diagram-wrap`(`.figure`+SVG / `.note-list`) |
| 现状→目标 映射、失效影响 | `.software-table` |
| 分层架构(L1–L5) | `.layer-stack` |
| 演进/组合阶梯(基元→线体) | `.ladder` |
| 两个并列说明面板 | `.split` + `.plain-panel` |
| N 个角色/智能体/流程(3) | `.agent-grid`(顶边色条) |
| N 个能力维度(4) | `.usability-grid`(左侧色条) |
| 阶段路线(4) | `.roadmap` + `.phase` |
| 关键判断/人机边界/对外口径 | `.thesis` / `.deployment-note` / `.agent-note`(红色) |
| 收尾要点(5) | `.conclusion` + `.final-grid` |

**这是菜单，不是套餐**:按主题按需挑用——允许只用其中三四样、允许重复用、允许为该主题新增图表类型(曲线/时序/闭环框图等),**就是不要把整张表照抄一遍**。全量照抄 = 换皮 = 生硬。

---

*本 Skill 的视觉系统提取自一份技术架构方案 HTML（原方案名略）。保持令牌与组件不变,换任何技术主题都能产出同款风格的方案页。*
