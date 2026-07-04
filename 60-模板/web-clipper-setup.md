---
created: {{date:YYYY-MM-DD}}
updated: {{date:YYYY-MM-DD}}
tags: [捕获入口, web-clipper, 配置]
status: active
type: reference
---

# Obsidian Web Clipper 配置

把网页内容一键剪藏到收件箱,夜间 pipeline 或 `/kb-run all` 自动入库。三捕获入口之一(另两个:[[速记-template]] / 飞书 `/kb-lark-import`)。

## 1. 装扩展

Obsidian 官方 Web Clipper,Chrome / Firefox / Edge 商店搜「Obsidian Web Clipper」安装(obsidian.md/clipper)。

## 2. vault 与目标文件夹

- **Vault**:vault 名填**你的 vault basename**(即文件夹名,不是完整路径)。Web Clipper 构造 `obsidian://new?vault=<名字>` URI 交给 Obsidian 创建笔记,名字不匹配会报 `Vault not found - Unable to find a vault for the URL`。设置位置:Clipper 齿轮 → General → Vaults(其说明:*Vault names must exactly match the name of the Obsidian vault*)。
- **目标文件夹**:`00-收件箱`(Clipper 通过 Obsidian vault 识别,剪藏落到 `<vault-root>/00-收件箱/` 顶层)。

## 3. Clip 模板

新建一个 Clip 模板(Setting → Templates),关键字段:

- **笔记名模板**:`[<编号或前缀>] {{title}}`
  - 提示:剪藏后**手动改前缀**——属项目写 `[<项目编号>] xxx`,语义归属写 `[框架]`/`[平台]`/`[<领域>]`,留空 = 通用速记。前缀约定见 `00-收件箱/README.md`「文件名前缀约定」段。
- **frontmatter 注入**:
  ```yaml
  source: web
  clip_url: {{url}}
  clip_date: {{date|date:"YYYY-MM-DD"}}
  status: inbox
  type: 速记
  ```
- **正文**:`{{content}}`(网页正文)。

## 4. 使用流程

浏览器打开目标网页 → 点 Clipper 图标 → 选本 vault + 上述模板 → (按需改前缀)→ 落 `00-收件箱/` → 夜间 pipeline 或 `/kb-run all` 入库。

## 关联

- 前缀约定 → `00-收件箱/README.md`
- 其他捕获入口 → [[速记-template]] / 飞书 `/kb-lark-import`
- 入库 pipeline → [[演进计划]]
