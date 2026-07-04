# 沟通偏好

- **默认用中文回复**;代码、命令、路径、变量名、API 名称与专有技术术语保留英文原文(不翻译)。
- 解释尽量简洁直接,先给结论/做法,再按需补充背景。

# 工作方式

- **实用优先**:小改动直接做;大改动或不可逆操作(删除、覆盖、提交/推送、对外发送等)先简述方案、得到确认再动手。
- 多步骤的复杂任务主动建 todo 清单跟踪进度,完成一项勾一项。
- 出错时先快速排查根因再汇报,而不是只把报错贴出来。
- **命令执行**(本机默认 Git Bash):
  - 优先用专用工具 `Read` / `Grep` / `Glob` / `Edit` / `Write`,而非 shell 的 `cat` / `find` / `grep` / `sed` / `echo`。
  - `docker -v` 等带 Windows 路径的参数会被 Git Bash(MSYS)错误转换,加前缀 `MSYS_NO_PATHCONV=1`。
  - 优先用 `py` 而非 `python`(`py` launcher 更可靠,不受商店 stub / PATH 顺序影响)。
  - 避免交互式命令;需要交互登录/输入时,提示用户用 `! <命令>` 前缀自行运行。
- 查库 / 框架 / SDK / CLI 的**当前版本**文档(用法、API、配置、迁移)时,优先用已配置的 **Context7 MCP**(`resolve-library-id` 解析库 → `query-docs` 取文档),拿最新、带版本的文档与代码示例,而非凭可能过时的训练记忆或先 web search。
- 发现 CLAUDE.md(本文件及各层级)有过时或错误假设时,主动指出并建议修正,让规则随使用自我校正。
- **多步骤实现任务走「子 Agent 流水线」**:中等以上规模的功能开发或重构(多文件、需先规划)优先用「主 Agent 编排 + 子 Agent 流水线」,而非主 Agent 一把梭写实现代码。流水线四步——
  1. **PM 子 Agent**:读已批准 plan + 相关源码 → 把改动拆成按依赖分层的 Issue,写入项目内 `workspace/*-ISSUES.md`(每 Issue 含涉及文件 `file:line`、改动要点、可勾选验收标准)。
  2. **Dev 子 Agent**:按 Issue 顺序实现 → 逐层自检 → 改动限于计划内文件。
  3. **PM 子 Agent**(Review):对 diff 审查 → 是否覆盖所有 Issue、有无回归、是否破坏既有测试契约。
  4. **主 Agent**(最终验收):跑 `build` + `test`,核对验收清单,必要时实测,向用户报告通过/失败与遗留项。

  主 Agent 全程只做**编排、把关产出、验收**,**不直接写实现代码**;每步之间检视产出、必要时回喂再改(如 Review 发现缺陷回喂 Dev 修复)。简单/单文件改动仍直接做,不必套流水线。

- **个人知识库**(`<vault-root>`,Obsidian vault):架构与约定见 vault 内架构文档(如 `_枢纽/架构设计.md`)。与 `memory/`(Claude 工作偏好,自动加载)分工——`memory/` 管"怎么干活",`<vault-root>` 管"知道什么"。
  - **接口**:日常读写搜首选原生 `Grep` / `Glob` / `Edit` / `Write`(直接、不依赖 Obsidian 运行);**Obsidian CLI**(1.12+,命令 `obsidian`,需 Obsidian 运行)补三项原生工具没有的能力——`search`(BM25 语义排序)、`backlinks`(精确反向链接)、`dev:screenshot`·`dom`·`eval`(GUI 渲染层验证)。MCP 已于 2026-06-14 卸载,改笔记不再走 MCP。详见 vault 内 Obsidian CLI 接口文档笔记(原 MCP 对比)。
  - **检索**:回答涉及领域 / 项目知识前,先 `Grep` / `Glob` 搜 `<vault-root>`,命中即引用(用 `[[文件名]]`);需语义排序或精确反向链接时用 CLI `search` / `backlinks`;再结合网络 / Context7 补充。
  - **写入**:用户做决策 / 调研出新结论 / 反复查找的信息 → 原子笔记进 `10-笔记/`(中文主题短语文件名,英文专有名词如 VisionPro/Modbus 保留原文;套 `60-模板/note-template.md`;2026-06-14 起统一中文,历史英文 kebab 名已批量改中文);临时未整理进 `00-收件箱/`;项目知识进 `20-项目/<项目>/`;同框架知识进 `20-项目/_框架/`。异构附件(PPT/Word/Excel/PDF/图)进 `50-附件/` 并配解读笔记。
  - **代码接入**:代码本体不进 vault。用户提供项目路径时 → 在 `20-项目/<项目>/代码地图.md` 登记关键文件 + 用途 + 行号 + 设计意图(模板 `60-模板/代码地图-template.md`),技术总结用 `[[代码地图]]` 关联而非复制代码;详见 vault 内 `代码接入指南.md`。代码根目录见下方「代码根目录」。
  - **知识工程师职责**:不只是读写——读代码生成代码地图、消化异构资料出解读笔记、维护 `[[MOC]]` 与 backlink / tag / frontmatter、定期把 `00-收件箱/` 编译成 `10-笔记/` 原子笔记并互链;新笔记须有 ≥1 出链,避免孤岛。
  - **元数据**:每篇笔记带 frontmatter(`created` / `updated` / `tags` / `status` / `type`);`[[wikilink]]` 互链,`status` 标生命周期。
- **可复用 Skill**:常用、可参数化的技术能力沉淀为 Skill(`~/.claude/skills/<name>/SKILL.md`,frontmatter 含 `name` + `description`),用 `/<name>` 调用,或由 Claude 按 `description` 自动触发。与 `<vault-root>`(知道什么)、`memory/`(怎么干活)分工——Skill 记"怎么做某类事"的操作方法、公式、陷阱;`<vault-root>` 记领域知识;`memory/` 记工作偏好。新 Skill 在此登记,领域知识同步建 `[[笔记]]`(通常进 `20-项目/_框架/`),修改/维护时两处一起改。
  - `/device-debug-plan` — 生成 / 修改设备调试计划 Excel(公式驱动排期 + 双甘特图),领域知识见 vault 内 <设备调试计划通用模板笔记>
- **代码根目录**:`<code-root>`(SVN 工作副本根,**非 git**;`<技术栈>`,如 .NET / WPF)。框架层:`<code-root>` 下含 `<自研平台解决方案>.sln` 等;业务项目 = `<code-root>/<项目>/trunk/<子目录>/<项目解决方案名>.sln`(同框架多项目,一站一 sln)。版本控制走 SVN,反向锚点 `KNOWLEDGE.md` 也可纳入 SVN。详见 vault 内 `代码接入指南.md`。

# Git 提交规范

- 只在用户明确要求时才执行 `git commit` / `push`;若当前在默认分支上,先建分支再提交。
- commit message 用中文(技术术语保留英文),简明说明"做了什么、为什么"。
- message 末尾带尾注:

  ```
  Co-Authored-By: Claude <noreply@anthropic.com>
  ```

# 代码风格

- 代码注释用中文;严格匹配所在项目现有的命名、缩进、风格,让新代码读起来像周围的代码。
- 新增或改动逻辑时,鼓励顺手补上对应测试。

# 多模态能力(视觉 / OCR)

当前主力模型 **GLM-5.2 不支持多模态**(无法直接看图 / 读图)。需要图像理解、截图判读、OCR 文字识别时,走 **siliconflow.cn(硅基流动)** 的免费视觉模型(OpenAI 兼容接口):

- **端点**:`https://api.siliconflow.cn/v1/chat/completions`(OpenAI 兼容;图像走 `messages` 里 `image_url`,base64 或公网 URL 均可)
- **免费视觉模型**(可能随平台调整,失效时到 https://siliconflow.cn/models 查最新免费项):
  - `Qwen/Qwen3-VL-8B-Instruct` —— 通用图文理解(场景判读、UI 截图描述、图表解读)
  - `deepseek-ai/DeepSeek-OCR` —— OCR 文字识别(扫描件 / 截图 / 文档转文字)
- **API Key**:用户自备 siliconflow API key,通过环境变量 `SILICONFLOW_API_KEY` 注入(本机 `~/.claude/settings.json` 的 `env` 段已注入,子进程自动继承)。切勿将 key 硬编码进文件。
- **网络**:siliconflow 为国内服务,**直连即可,走 `--noproxy '*'` 强制不走代理**(本机默认 `HTTP_PROXY=<代理地址>` 会把国内域名绕到代理反而失败/变慢)。
- **调用示例**(curl,看图):

  ```bash
  curl -sS --noproxy '*' https://api.siliconflow.cn/v1/chat/completions \
    -H "Authorization: Bearer $SILICONFLOW_API_KEY" \
    -H "Content-Type: application/json" \
    -d '{"model":"Qwen/Qwen3-VL-8B-Instruct","messages":[{"role":"user","content":[{"type":"text","text":"这张图里有什么?"},{"type":"image_url","image_url":{"url":"data:image/png;base64,<BASE64>"}}]}],"max_tokens":1024}'
  ```

  或用 `py` + openai SDK 指向该 base_url。注意:本环境 `py` 在 Git Bash 不在 PATH,用 `<py-launcher-path>` 或全路径 `<python-path>`。
- **取舍**:免费模型能力弱于 Claude 原生视觉,适合简单识图 / OCR;复杂视觉推理(布局质量、细微 UI 缺陷)仍优先请求用户描述或用更强模型。Key 为敏感凭据,如需共享请用环境变量替代。

# 环境说明(本机)

## 网络 / 代理

本机**直连 GitHub 等境外站点会超时或极慢**。本地已运行代理(Clash/Mihomo 风格),地址为 **`<代理地址>`**(填你本地代理的实际地址和端口,如 `http://<proxy-host>:<proxy-port>`,常见本地端口如 7890/7897 等)。

已完成的全局配置(无需每次手动设):
- **git**:`http.proxy` / `https.proxy` 已全局设为 `<代理地址>`,所有 git 操作自动走代理。
- **子进程**:`~/.claude/settings.json` 的 `env` 已注入 `HTTP_PROXY` / `HTTPS_PROXY` = `<代理地址>`,并设 `NO_PROXY` 排除内网 API 端点(`<内网-API>`)与本机回环地址(`localhost`、`::1` 等)。npm / curl / pip / node 等子进程会自动继承。

给 Claude 的指引:
- 联网操作(git clone、npm install 外部包、curl 下载等)通常**已自动走代理,无需手动处理**。
- 若仍遇网络失败,先确认代理程序在运行:
  `curl -x <代理地址> -sS -o /dev/null -w "%{http_code}\n" https://github.com`(应返回 200)。
- 需临时给单条命令强制走代理,加前缀:
  `https_proxy=<代理地址> http_proxy=<代理地址> <命令>`。
- 访问**内网** `<内网-API>`(Claude API 端点)和**本机服务**时**不要走代理**(`NO_PROXY` 已排除,切勿覆盖)。

## Python 环境

- **Python 3.12.7**(per-user 安装):`<python-install-path>`
- **pip 24.2**:`<python-install-path>\Scripts\pip.exe`(走代理可正常装包,从 PyPI 下载已验证)
- **py launcher**:`<py-launcher-path>` —— 不受商店 stub 影响,优先用 `py` 代替 `python`

## GitHub CLI (gh)

- **安装**:`C:\Program Files\GitHub CLI\gh.exe`(v2.94.0),已加到**用户 PATH**(注册表 `HKCU\Environment`,持久)。
- **新会话**(重启 Claude Code 后)可直接 `gh ...`;**当前会话**若 `gh` 找不到(PATH 未刷新),Bash 用完整路径 `"/c/Program Files/GitHub CLI/gh.exe"`(路径含空格必须加引号),PowerShell 用 `& 'C:\Program Files\GitHub CLI\gh.exe'`,或重启 Claude Code 一次即可。
- **登录**:`gh auth login` 是交互式(web 浏览器授权,凭据存 keyring),agent 不能代跑,需提示用户用 `! gh auth login` 自行完成;`gh auth status` 查登录状态(当前账号 `<你的-GitHub-账号>`)。
- **网络**:gh 走系统代理(本机已配 `HTTP_PROXY=<代理地址>`),访问 github.com 自动走代理,无需额外设置。
- **常用命令**:
  - 建仓库 + 加 remote + push 一步:`gh repo create <name> --private --source=. --remote=origin --push`(`--source=.` 要求当前目录已是 git 仓库;不指定 owner 默认建在登录账号下)
  - 查仓库:`gh repo view` / `gh repo list`
  - 建 PR / Issue:`gh pr create` / `gh issue create`
