# personal-os-template

> **个人 OS 知识库模板**——Agent 原生的个人操作系统架构骨架,可分享给他人。
> 从实例 vault 抽离脱敏骨架(Phase F,2026-07-04 起)。
> 方法论见 `30-领域/知识库工程/个人OS五层方法论.md`。

## 这是什么

把「个人知识库」从「项目级笔记夹」升级为「**Agent 原生的个人操作系统**」的架构骨架。包含:目录结构 + 元数据规范 + 模板 + 规则 + 脚本 + 安装指南 + 五层方法论。**只分享架构/方法论,不含个人内容**。

## 五层模型

| 层 | 职责 |
|----|------|
| Layer 0 身份上下文 | 懂我:角色/目标/关系/能力/决策史/偏好 |
| Layer 1 知识项目 | 懂项目/业务:PARA+Zettel + 代码地图桥接 |
| Layer 2 流程节奏 | 懂工作流程:SOP 库 + 决策日志 + 周月节奏 |
| Layer 3 数据度量 | 数据支撑:frontmatter 结构化 + 仪表盘 |
| Layer 4 Agent 接口 | 让 Agent 能用:规则 + memory + skills + 当前状态 + 查询地图 |
| Layer 5 架构外化 | 方法论可分享(本仓库) |

## 目录 scaffold

```
personal-os-template/
├── _枢纽/              中枢:架构设计/演进计划/代码接入指南/Obsidian配置指南(已抽取);HOME/MOC/身份中枢/查询地图/仪表盘(待用户自建)
├── 00-收件箱/          收件箱:未经处理的原始资料
├── 10-笔记/            永久笔记:原子化知识(Zettel)
├── 20-项目/            项目:入口笔记 + 代码地图 + 决策
│   └── _框架/          框架中枢:同框架多项目共通知识
├── 30-领域/            领域:长期维护主题(已含 知识库工程/)
├── 40-参考/            参考资料:调研结论/API/cheatsheet
├── 50-附件/            异构附件(docs/slides/sheets/diagrams/media)
├── 60-模板/            模板(已抽取 12 文件)
├── 90-归档/            归档
├── .claude/            Claude 规则:CLAUDE.md + CLAUDE-project-template.md + skills/(8) + commands/(7)(已抽取)
├── kb-ops/             脚本:kb_healthcheck/kb_inbox_convert/kb_ocr_media/kb_extract_media/kb_extract_keyframes/media_lib/kb-nightly + tests(已抽取)
├── docs/               install.md 安装指南(已抽取)
├── 联邦契约.md         团队多人接入基线(必须统一的 8 项 + 接入校验)
├── publish边界公约.md   什么内容该分享给团队(必须/鼓励/绝不 三级)
└── README.md           本文件
```

## 待抽取清单(extraction checklist)

- [x] **架构文档**(脱敏):架构设计 / 演进计划 / 代码接入指南 / Obsidian配置指南(2026-07-04 第一批)
- [x] **模板集**:`60-模板/` 12 文件(2026-07-04 复制,示例值已脱敏)
- [x] **五层方法论**:`30-领域/知识库工程/个人OS五层方法论.md`(2026-07-04 复制)
- [x] **CLAUDE.md 规则**(脱敏):`.claude/CLAUDE.md` + `CLAUDE-project-template.md`(2026-07-04 第二批)
- [x] **Skills**:`.claude/skills/` 8 个(arch-spec-html/pptx、agent-teams、device-debug-plan、ppt-workflow-skills 4 子)(2026-07-04 第二批)
- [x] **Commands**:`.claude/commands/` 7 个(kb-run/kb-parallel-ingest/kb-extract-media/kb-find-media/kb-extract-keyframes/facana/agent-teams)(2026-07-04 第二批)
- [x] **脚本**:`kb-ops/` 8 核心 + tests(2026-07-04 第二批,去硬编码路径,API key 改环境变量)
- [x] **安装指南**:`docs/install.md`(2026-07-04 第二批,8 章节)
- [x] **healthcheck 豁免配置**:随 `kb_healthcheck.py` `--exempt-config` 外部配置(2026-07-04 第二批)
- [x] **联邦契约**:`联邦契约.md` + `publish边界公约.md` + SOP 模板增强(2026-07-30 第三批,支撑多人 OS 联邦协作)

## 三层分享

| 层级 | 受众 | 内容 | 形态 |
|---|---|---|---|
| Tier 1 | 公开 | 纯方法论五层模型 + scaffold + 通用脚本 | GitHub 公开仓库 |
| Tier 2 | 内部同事 | + 机器视觉/运控领域模式 | 内部 GitLab |
| Tier 3 | 付费 | + 脱敏 worked example + 咨询支持 | 商业产品 |

## 安装

见 **`docs/install.md`**(8 章节:前置依赖 / 目录结构 / 环境变量 / 代理 / Obsidian 插件 / 夜间任务 / 静态站点发布 / 验证安装)。

快速开始:
1. 复制 scaffold 到目标位置,重命名为你的 vault
2. 配置环境变量(`VAULT_ROOT` 必填,见 install.md §3)
3. 安装 Obsidian + 必装插件(见 install.md §5)
4. (可选)配置夜间任务 + 静态站点发布(见 install.md §6-7)
5. 跑 `py kb_healthcheck.py --vault <vault-root>` 验证(见 install.md §8)

## 状态

- 2026-07-04(第一批):目录骨架 + 60-模板 12 文件 + 个人OS五层方法论 + 4 架构文档脱敏 + .gitignore/LICENSE。
- 2026-07-04(第一批审计):独立子 Agent 审计发现 11 处路径泄露 + 多处断链/过时标注,已修复。复验 Grep 零匹配。
- 2026-07-04(第二批):CLAUDE.md(2)+ Skills(8)+ Commands(7)+ 脚本(8+tests)+ install.md + healthcheck 豁免。PM 子 Agent 拆 24 Issue + 4 Dev 并行 + Review 子 Agent 审查 P1 全修。**复验 Grep 敏感词零匹配**(公司/人名/客户/产品/项目号/凭据/IP/路径)。
- 2026-07-30(第三批):**联邦契约**(`联邦契约.md` + `publish边界公约.md`)+ SOP 模板增强(version/owner/lifecycle 字段)。支撑多人各自维护独立 OS 通过统一基线实现"可聚合、可引用、可追溯"的联邦协作。详见 PR。
- 本仓库**不含个人内容**;个人实例在本地 vault(不分享)。

## 关联

- **联邦协作(团队多人接入)**:`联邦契约.md` + `publish边界公约.md`
- 安装指南:`docs/install.md`
- 方法论:`30-领域/知识库工程/个人OS五层方法论.md`
- 架构规格:`_枢纽/架构设计.md`
- 演进路线:`_枢纽/演进计划.md`
- 代码接入:`_枢纽/代码接入指南.md`
- Obsidian 配置:`_枢纽/Obsidian配置指南.md`
