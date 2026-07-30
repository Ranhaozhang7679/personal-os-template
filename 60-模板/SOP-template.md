---
created: 2026-07-04
updated: 2026-07-30
tags: [模板, SOP]
type: template
status: active
owner: <邮箱>              # 责任人(联邦契约必填)
publish: team              # SOP 是团队资产,默认 team
version: 1.0               # 语义化版本,重大改版 +1.0,小修订 +0.1
last-reviewed: 2026-07-30  # 上次 review 日期
next-review: 2026-10-30    # 下次 review 截止(默认 +3 月),超期触发归档告警
---

# <SOP 名称>

> 标准操作流程。<一句话目的>。
> 套本模板填,存 `30-领域/工作流程/`,打 `SOP` tag,自动进 [[30-领域/工作流程/README]] 聚合。
> SOP 是**团队共享资产**,发布前须 owner + 另一人 review;变更须升 version 并记录。

## 目的
<这个 SOP 解决什么问题、为什么需要标准化>

## 适用范围 / 触发条件
<什么时候用,前置条件,不适用的情况>

## 步骤
1. <步骤 1>
2. <步骤 2>
   - <子步骤 / 注意事项>
3. <步骤 3>

## 输出 / 产物
<流程产出什么:文档 / 代码 / 决策 / 记录>

## 关联
- 技能 / 命令:`</command>`
- 模板:`[[模板]]`
- 相关 SOP:`[[...]]`
- 相关笔记:`[[...]]`

## 改进记录
- 2026-07-30 v1.0 初版(owner: <邮箱>,reviewer: <邮箱>)

<!--
SOP 生命周期提醒(用完删本注释):
- 发布前:owner 起草 → reviewer review → owner 定稿,version 置 1.0
- 小修订:改步骤/补充说明 → version +0.1,更新 last-reviewed
- 重大改版:流程根本性变化 → version +1.0,旧版降为 status: archive 并在新版"前置版本"列链接
- 季度 review:next-review 到期前 owner 复核 → 仍适用则更新 last-reviewed 顺延 next-review;过时则 status: deprecated 触发归档
- 被替代:新版发布后旧版 status 改 archive,publish 改 private(避免团队 KB 出现两个版本)
-->
