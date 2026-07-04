# 安装指南

> personal-os-template 安装、配置、验证全流程。适用于想从零搭一套「Agent 原生个人 OS」知识库的用户。
>
> 全篇用占位符表示需用户自定义的路径/账号/凭据:
> `<vault-root>` `<code-root>` `<kb-ops>` `<python-path>` `<py-launcher-path>`
> `<代理地址>` `<内网-API>` `<API-key-env-var>` `<你的-GitHub-账号>` `<API-key>`

## 1. 前置依赖

### 1.1 Obsidian(可选,GUI 编辑用)

- 用途:vault 的可视化编辑、wikilink 跳转、Dataview 渲染、模板套用
- 版本:**≥1.8**(支持原生 Bases,Dataview 的官方继任者)
- 不装也能用:本仓库所有脚本、规则、模板都不依赖 Obsidian 运行,日常读写搜可走 Claude 原生工具(`Read`/`Grep`/`Glob`/`Edit`/`Write`)直接操作 `.md` 文件
- 下载:https://obsidian.md/

### 1.2 Claude Code CLI(必装)

- 用途:跑 `/kb-run`、`/kb-parallel-ingest` 等 commands;夜间 headless 任务靠 `claude -p` 接管
- 安装:见 Anthropic 官方文档
- 验证:终端跑 `claude --version` 能输出版本号
- 路径:默认自动探测;若不在 PATH,设环境变量 `CLAUDE_EXE` 指向 `claude.exe`(Windows)/ `claude`(Linux/Mac)绝对路径

### 1.3 Python 3.12+(必装)

- 用途:跑 `kb-ops/` 下所有脚本(healthcheck / 收件箱提取 / 媒体提取 / OCR / 关键帧)
- 安装:per-user 安装即可,不必全局
- launcher:**优先 `py` launcher**(Windows,不受商店 stub / PATH 顺序影响)
  - 验证:`py --version` 输出 `Python 3.12.x`
  - 若 `py` 不在 PATH(常见于 Git Bash):用全路径 `<py-launcher-path>\py.exe`
- Linux/Mac:用 `python3`,确认 ≥ 3.12

### 1.4 Python 依赖包

```bash
py -m pip install python-pptx PyYAML openpyxl pdfplumber pymupdf imageio-ffmpeg
```

包用途速查:

| 包 | 用途 |
|----|------|
| `python-pptx` | 提取 pptx 文本+图片(kb_inbox_convert.py / media_lib.py) |
| `PyYAML` | 解析 frontmatter |
| `openpyxl` | 读 xlsx 表格(kb_inbox_convert.py) |
| `pdfplumber` | 提取 PDF 文本层 |
| `pymupdf` | 渲染扫描页为高 dpi 图(OCR 前置,fitz 接口) |
| `imageio-ffmpeg` | 视频关键帧抽取(自带 ffmpeg 二进制,零系统依赖) |

可选包(本地 PaddleOCR 路线):

```bash
py -m pip install paddlepaddle-gpu paddleocr[doc-parser]
# 或 CPU 版:paddlepaddle(替换 paddlepaddle-gpu)
```

## 2. 目录结构

复制 personal-os-template scaffold 到目标位置,重命名为你的 vault:

```bash
# 示例(Windows PowerShell)
git clone https://github.com/<你的-GitHub-账号>/personal-os-template.git <vault-root>
```

仓库布局:

```
<vault-root>/
├── .claude/                  Claude 规则与能力
│   ├── CLAUDE.md             项目规则(脱敏模板,需按你的实际填)
│   ├── CLAUDE-project-template.md  项目级 CLAUDE.md 模板
│   ├── skills/               可复用 Skill(8 个,见 §5.3)
│   └── commands/             自定义 /命令(7 个,见 §5.3)
├── kb-ops/                   Python 脚本 + tests
│   ├── kb_healthcheck.py     健康检查(断链/孤岛/frontmatter)
│   ├── kb_inbox_convert.py   收件箱异构文件 → md 文本
│   ├── kb_extract_media.py   文档图片提取 + 媒体清单
│   ├── kb_extract_keyframes.py  视频关键帧抽取
│   ├── kb_ocr_media.py       图内文字 OCR(兜底召回)
│   ├── media_lib.py          提取底层库(pptx/docx/xlsx/pdf)
│   ├── kb-nightly.ps1        夜间 headless 调度(PowerShell)
│   ├── kb-nightly-prompt.md  夜间四阶段 prompt 模板
│   └── tests/                单元测试 + fixtures
├── 60-模板/                  笔记模板(12 文件)
├── _枢纽/                    架构文档(架构设计/演进计划/代码接入指南/Obsidian配置指南)
├── docs/                     本安装指南 + 后续架构文档
├── 00-收件箱/                未经处理的原始资料暂存
├── 10-笔记/                  永久笔记:原子化知识(Zettel)
├── 20-项目/                  项目:入口笔记 + 代码地图 + 决策
│   └── _框架/                同框架多项目共通知识
├── 30-领域/                  长期维护主题
├── 40-参考/                  参考资料
├── 50-附件/                  异构附件(docs/slides/sheets/diagrams/media)
├── 90-归档/                  归档
├── README.md
├── LICENSE
└── .gitignore
```

## 3. 环境变量配置

所有路径/凭据都走环境变量,脚本不硬编码。建议在用户级环境变量或 shell rc 文件(`~/.bashrc` / PowerShell `$PROFILE`)里持久化。

### 3.1 必填

| 变量 | 用途 | 示例 |
|------|------|------|
| `VAULT_ROOT` | vault 根目录(所有脚本的默认根) | `<vault-root>` |

### 3.2 可选(按需)

| 变量 | 用途 | 默认 | 示例 |
|------|------|------|------|
| `CODE_ROOT` | 代码根目录(SVN/Git 工作副本根,代码地图链接校验用);空则跳过 svn:// 文件存在性检查 | 空 | `<code-root>` |
| `KB_OPS` | kb-ops 脚本目录;默认仓库内 `<vault-root>/kb-ops/`,脚本挪到仓库外时才需设 | 仓库内 `<vault-root>/kb-ops/` | `<kb-ops>` |
| `CLAUDE_EXE` | `claude.exe` 绝对路径;夜间任务调度用;默认 `Get-Command claude` 自动探测 | 自动探测 | `<claude-exe-path>` |
| `HTTP_PROXY` / `HTTPS_PROXY` | 代理地址(境外站点访问);见 §4 | 空 | `http://<代理地址>` |
| `NO_PROXY` | 代理排除清单(内网 API、本机回环) | 空 | `localhost,<本机回环>,::1,<内网-API>` |
| `SILICONFLOW_API_KEY` | OCR 兜底 API key(图内文字识别);**用户自备,勿硬编码,勿入库**;空则 `kb_ocr_media.py` 启动报错退出 | 空 | `<API-key>` |
| `OCR_URL` | OCR API 端点(默认 siliconflow 兼容端点) | `https://api.siliconflow.cn/v1/chat/completions` | 自定端点 |
| `OCR_MODEL` | OCR 模型名 | `PaddlePaddle/PaddleOCR-VL-1.5` | 自定模型 |
| `PADDLEOCR_PYTHON` | 本地 PaddleOCR venv 的 `python.exe`(设了才启用本地 OCR,见 §5.4) | 空 | `<python-path>` |
| `PADDLEOCR_ENGINE` | 本地 PaddleOCR 引擎脚本路径 | 空 | `<engine-script-path>` |

### 3.3 配置示例(PowerShell,放 `$PROFILE`)

```powershell
$env:VAULT_ROOT = "<vault-root>"
$env:CODE_ROOT  = "<code-root>"
$env:CLAUDE_EXE = "<claude-exe-path>"
# OCR(可选,需时再设)
$env:SILICONFLOW_API_KEY = "<API-key>"
# 本地 PaddleOCR(可选,见 §5.4)
# $env:PADDLEOCR_PYTHON = "<python-path>"
```

### 3.4 配置示例(Bash,放 `~/.bashrc`)

```bash
export VAULT_ROOT="<vault-root>"
export CODE_ROOT="<code-root>"
export CLAUDE_EXE="<claude-exe-path>"
# OCR(可选)
export SILICONFLOW_API_KEY="<API-key>"
```

> **凭据红线**:`<API-key>` 只放进环境变量 / 系统密钥库,**绝不写入 CLAUDE.md / 脚本 / git 提交**。`.gitignore` 应排除任何含 key 的本地 env 文件(如 `.env.local` / `*.local.ps1`)。

## 4. 代理配置(可选,境外站点访问)

若本机直连 GitHub / PyPI / Anthropic API 等境外站点会超时或极慢,已运行本地代理(Clash/Mihomo 风格,地址如 `http://<代理地址>`),按下面三处统一注入。

### 4.1 git 全局代理

```bash
git config --global http.proxy  http://<代理地址>
git config --global https.proxy http://<代理地址>
```

### 4.2 子进程代理(Claude Code 启动的所有子进程继承)

编辑 `~/.claude/settings.json`,在 `env` 段注入:

```json
{
  "env": {
    "HTTP_PROXY": "http://<代理地址>",
    "HTTPS_PROXY": "http://<代理地址>",
    "NO_PROXY": "localhost,<本机回环>,::1,<内网-API>"
  }
}
```

> `NO_PROXY` 必须排除:**本机回环**(`localhost`/`<本机回环>`/`::1`)与**内网 API 端点**(`<内网-API>`,如内部 Claude 端点、内部 GitLab),否则本机/内网服务会被绕到代理反而失败。

### 4.3 临时单条命令强制走代理

```bash
# Bash
https_proxy=http://<代理地址> http_proxy=http://<代理地址> <命令>

# PowerShell
$env:HTTPS_PROXY="http://<代理地址>"; $env:HTTP_PROXY="http://<代理地址>"; <命令>
```

### 4.4 验证代理

```bash
curl -x http://<代理地址> -sS -o /dev/null -w "%{http_code}\n" https://github.com
# 应返回 200
```

## 5. Obsidian 插件清单 + 配置

### 5.1 必装插件

| 插件 | 用途 | 备注 |
|------|------|------|
| **Dataview** | 仪表盘/索引聚合(DQL 查询块) | 0.x.x 稳定版即可;若 Obsidian ≥1.8 可改用 Bases(见 §5.2) |
| **Templater** | 套模板(`60-模板/` 下 12 个模板) | 配置模板目录指向 `60-模板/` |
| **Smart Connections** | 语义检索(本地嵌入模型,纯本地不外发) | 隐私路线;装后下载本地嵌入模型,选项里关掉"远程嵌入" |

### 5.2 可选:Obsidian Bases(≥1.8 原生)

Obsidian 1.8+ 内置 **Bases**(Dataview 的官方继任者,语法不同但定位重合)。新装用户若用 ≥1.8 可直接走 Bases;迁移已有 Dataview 查询块的旧用户,详见 `_枢纽/Obsidian配置指南.md`。

### 5.3 其他常用插件(按需)

- **External File Embed and Link**:嵌入/链接 vault 外文件(代码片段、PDF)
- **OnlyOffice**:vault 内直接编辑 docx/xlsx/pptx(异构附件)
- **Excalidraw**:手绘流程图/示意图
- **Obsidian Git**:vault 自动 git 同步(若用 git 管 vault)

### 5.4 配置要点

#### community-plugins.json

`<vault-root>/.obsidian/community-plugins.json` 声明已启用插件清单(数组,值为插件目录名)。**注意:社区插件需 Obsidian UI 联网下载**,CLI 装不了,首次需在 Obsidian GUI 里浏览+安装。

#### Smart Connections 本地嵌入模型

装好后,设置 → Smart Connections → Embedding Model:
- 选**本地模型**(如 `all-MiniLM-L6-v2` 系)
- **关闭**"Remote Embedding" / "Smart Insight Connect" 等远程回传选项
- 首次会下载模型权重(几十~几百 MB)

#### Templater 模板目录

设置 → Templater → Template folder location:`60-模板`

### 5.5 Claude 规则与 Skills / Commands(已随仓库提供)

仓库已带:

- **规则**:`.claude/CLAUDE.md`(脱敏模板,按你自己的实际填 `<vault-root>` / `<code-root>` 等)
- **Skills**(`.claude/skills/`,8 个):
  - `agent-teams` — 多 agent 编排
  - `arch-spec-html` / `arch-spec-pptx` — 架构规格文档生成(HTML/PPTX)
  - `device-debug-plan` — 设备调试计划 Excel 排期
  - `ppt-workflow-skills/` 系列四个:`ppt-from-template` / `ppt-with-assets` / `ppt-from-markdown` / `knowledge-to-ppt`
- **Commands**(`.claude/commands/`,7 个):
  - `/kb-run` — 手动触发夜间 pipeline(白天随时跑)
  - `/kb-parallel-ingest` — 收件箱大批量并行入库
  - `/kb-extract-media` — 提取文档图片 + 媒体清单(可选 OCR)
  - `/kb-extract-keyframes` — 视频关键帧抽取
  - `/kb-find-media` — 找图四步查询
  - `/facana` — FACA 故障分析
  - `/agent-teams` — agent 编排命令

调用方式:Claude 会话里直接输 `/kb-run` 等命令名;或由 Claude 按 `description` 自动触发。

## 6. 夜间任务配置(可选)

让知识库「夜间自动生长」:headless Claude 跑四阶段 pipeline(监控收件箱 → 入库 → 反查防孤岛 → 加深 → 收尾 healthcheck)。

### 6.1 触发脚本

调度入口:`<kb-ops>/kb-nightly.ps1`(PowerShell)。

- 读 `VAULT_ROOT` / `CLAUDE_EXE` 环境变量(或 `-VaultRoot` / `-ClaudeExe` 参数)
- 喂 `kb-nightly-prompt.md`(四阶段 prompt 模板)给 `claude -p`
- **90min 硬超时**:`$timeoutMin = 90`,超时强制 `Kill()`(防止跑飞)
- 日志:`<kb-ops>/logs/nightly-run-<stamp>.log`

### 6.2 Windows Task Scheduler

```powershell
# 示例:每夜 23:00 触发
$action = New-ScheduledTaskAction `
    -Execute "powershell.exe" `
    -Argument "-NoProfile -ExecutionPolicy Bypass -File `"<kb-ops>\kb-nightly.ps1`""
$trigger = New-ScheduledTaskTrigger -Daily -At 23:00
Register-ScheduledTask -TaskName "kb-nightly" -Action $action -Trigger $trigger
```

### 6.3 Linux/Mac cron

cron 等价脚本需要自己写(调 `claude -p < kb-nightly-prompt.md`,设 `timeout 5400`,即 90min):

```cron
0 23 * * * cd <vault-root> && /usr/bin/timeout 5400 <claude-path> -p --output-format text < <kb-ops>/kb-nightly-prompt.md >> <kb-ops>/logs/nightly.log 2>&1
```

### 6.4 必须先设的环境变量

夜间任务会调用 OCR 脚本(`kb_ocr_media.py`),需在系统级环境变量(不是交互 shell rc)里设:

- `VAULT_ROOT`(必填)
- `CLAUDE_EXE`(若 claude 不在系统 PATH)
- `SILICONFLOW_API_KEY`(若需 OCR;不设则 OCR 阶段跳过)
- `HTTP_PROXY` / `HTTPS_PROXY` / `NO_PROXY`(若需代理)

### 6.5 prompt 模板替换

`kb-nightly-prompt.md` 是模板,含占位 `<vault-root>` / `<code-root>` / `<kb-ops>` / `<入口笔记名>` / `<中心节点笔记名>` 等。**首次使用前需按你的实际 vault 替换占位**(脚本顶部的注释说明了所有占位)。

## 7. 静态站点发布(可选,Quartz v5)

把 vault 发布为静态站点(GitHub Pages / GitLab Pages),让知识可分享。

### 7.1 Quartz v5 配置

- 仓库:https://github.com/jackyzha0/quartz
- 配置文件:`quartz.config.yaml`(v5 起 ts → yaml)
- 关键插件:`note-properties`(v5 唯一解析 frontmatter 的插件,**禁用则图谱全瘫**——必须 `enabled: true`)
- 隐藏属性面板:`hidePropertiesView: true`(保留解析,不显示)
- 插件市场:`npx quartz plugin add <plugin-name>`(v5 起)
- baseUrl:用相对 URL(优先级高于配置)

### 7.2 Obsidian Bases 兼容

Quartz v5 **原生支持 Obsidian Bases**(`bases-page` 插件),Dataview 不原生(需 `Quartz Syncer` 社区插件)。三路径:
1. **短期**:Quartz Syncer 零改造发布
2. **中期**:Dataview → Bases 迁移(本地 + 发布双生效)
3. **门户化**:用 folder/tag listings + `recent-notes` 搭静态卡片首页

### 7.3 附件策略(关键)

**原件不入库,只入库 media 图**:

- `50-附件/` 下 PPT/Word/Excel/PDF 原件 → `.gitignore` 排除,只 allow `50-附件/media/` 子树
- 仓库瘦身:从 GB 级降到 ~60MB,GitLab/GitHub 限额不再约束
- 原件链接预处理:vault 里 `[[xxx.pptx]]` 在发布侧改占位文字(指向归档说明)

### 7.4 CI

#### GitLab Pages(Windows shell runner 示例)

```yaml
pages:
  stage: deploy
  script:
    - if (Test-Path public) { Remove-Item public -Recurse -Force -ErrorAction SilentlyContinue }
    - npx quartz build -d public
  artifacts:
    paths:
      - public
  only:
    - main
```

> **PowerShell 5.1 陷阱**:`before_script` / `script` 块**必须单行纯 ASCII**(多行 / 中文 / 引号嵌套 → 整块 parse 炸且 CI 假绿,success 不可信)。中文文案放单独的 `.ps1` 文件里用 `-File` 调用。

#### GitHub Pages

详见 Quartz v5 官方文档 `hosting.md` 的 GitHub Pages 段。

## 8. 验证安装

按顺序跑下面四步,全部通过即安装成功。

### 8.1 健康检查(必跑)

```bash
py <kb-ops>/kb_healthcheck.py --vault <vault-root>
```

预期输出:断链 / frontmatter / 孤岛 / 无入链 / svn:// 文件存在性各项检查,**0 problem** 或仅余已知的豁免项(如媒体未解读图,真实状态)。

可选参数:

```bash
py <kb-ops>/kb_healthcheck.py --vault <vault-root> --code-root <code-root>
py <kb-ops>/kb_healthcheck.py --vault <vault-root> --exempt-config <vault-root>/exempt_dirs.json
```

`exempt_dirs.json` 示例(敏感目录豁免,作合法 wikilink 目标但跳过结构检查):

```json
["50-附件/原始记录归档", "30-领域/团队管理"]
```

### 8.2 脚本单元测试(必跑)

```bash
cd <kb-ops>
py -m pytest tests/ -v
```

预期:`test_media_lib.py` / `test_kb_ocr_media.py` 全过。

### 8.3 Claude CLI 可用性(必跑)

```bash
claude --version
# 或: <claude-exe-path> --version
```

预期:输出版本号。

### 8.4 /kb-run 试触发一次(推荐)

启动 Claude 会话,在会话里输:

```
/kb-run
```

预期:Claude 读 `<kb-ops>/kb-nightly-prompt.md`,按四阶段闭环执行(收件箱空则跳过阶段1,直接跑加深)。结束时追加日志到 `<vault-root>/90-归档/夜间探索日志.md`。

**首次跑前确认**:
- `VAULT_ROOT` 已设
- `kb-nightly-prompt.md` 里的占位已替换为你的实际值
- (可选)`SILICONFLOW_API_KEY` 已设(若需 OCR 兜底)

### 8.5 故障排查速查

| 症状 | 根因 | 修复 |
|------|------|------|
| `VAULT_ROOT not set` | 环境变量未设 | 设 `VAULT_ROOT` 或传 `--vault` |
| `claude.exe not found` | claude 不在 PATH | 设 `CLAUDE_EXE` |
| OCR 启动报 `SILICONFLOW_API_KEY` 空 | key 未设 | 设环境变量,或跳过 OCR(不跑 `kb_ocr_media.py`) |
| 境外站点超时 | 代理未配 | §4 配代理 |
| Quartz 图谱节点无名 | `note-properties` 插件被禁用 | `enabled: true` |
| CI 报 success 但产物空 | PowerShell script 块被多行/中文 parse 炸 | 改单行纯 ASCII |
| `py` 不在 PATH(Git Bash) | Windows py launcher 未注册到 Bash PATH | 用全路径 `<py-launcher-path>\py.exe` |
| 扫描件 OCR 输出乱码 | DeepSeek-OCR 纯文字模型对图形化扫描件失败 | 改 fitz 400dpi 渲染 + Qwen3-VL 图文理解模型(见 `kb_ocr_media.py` 顶部说明) |

---

## 下一步

- 阅读仓库 `_枢纽/架构设计.md` 了解五层模型与目录约定
- 阅读 `_枢纽/演进计划.md` 了解推进路线
- 阅读 `_枢纽/代码接入指南.md` 了解如何接入你自己的代码项目(代码本体不进 vault,只建代码地图)
- 阅读 `_枢纽/Obsidian配置指南.md` 了解 Obsidian 插件深度配置
- 阅读 `30-领域/知识库工程/个人OS五层方法论.md` 了解方法论全貌

有问题/改进建议:提 issue 到 `https://github.com/<你的-GitHub-账号>/personal-os-template/issues`。
