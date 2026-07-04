---
created: 2026-07-04
updated: 2026-07-04
tags: [obsidian, 指南]
type: 指南
status: active
---

# Obsidian 配置指南

> 首次使用:用 Obsidian 打开 `<vault-root>` 作为 vault,再按本文配置。

## 1. 基础设置(Settings → Files & Links)
- **Default location for new attachments** → "In subfolder under vault folder",填 `50-附件`。
- **Detect all file extensions** → **开**(让 `.docx` / `.xlsx` / `.pptx` / `.py` 等在文件树可见)。
- **媒体目录**:`50-附件/media/` 为提取图片存放(扁平 + 来源前缀命名),`_媒体清单/` 子目录存分清单 + 全局媒体索引;开 Detect all file extensions 才能在文件树看见 png/jpg。详见 [[架构设计]] §6.1。
- 新建笔记默认位置:按需(建议 "Same folder as current file")。

## 2. 必装社区插件(Settings → Community plugins → Browse)
| 插件 | 作用 |
|------|------|
| **Dataview** | 动态查询 / 聚合。HOME 仪表盘、框架中枢列表都靠它。**核心**。 |
| **Templater** | 模板自动化(新建笔记套模板、自动填日期)。 |
| **External File Embed and Link** | 链接 vault 外代码 / 文件。见 [[代码接入指南]]。 |
| **Office Viewer** | vault 内查看 Word / Excel / PPT / PDF(作者 cumany)。**市场搜「Office Viewer」**。 |
| **Excalidraw** | 手绘 / 白板 / 复杂流程图。 |
| **Obsidian Git** | vault 版本控制 + 自动备份。**市场搜「Git」**(作者 Vinzent03)。 |
| **Smart Connections** | **语义检索**。本地向量模型,找"语义近邻"而非关键词匹配,解决 Grep 召回不到的问题(如查"运动控制"能召回"伺服调试")。 |

可选:Better File Link、PathLinker、Admonitions、Iconize、Mind Map。

> ⚠️ **搜不到插件怎么办**
> - **Obsidian Git**:市场里名字就是 **「Git」**(作者 Vinzent03),搜全名「Obsidian Git」反而搜不到。
> - **OnlyOffice**:社区市场**无此插件**(所以怎么搜都搜不到)。两条路:
>   - **推荐**:装 **Office Viewer**(cumany),市场可直接搜,零配置,够「在 Obsidian 看 Office 文件」用。
>   - **坚持 OnlyOffice 内核**:手动装 [PixeroJan/obsidian-onlyoffice](https://github.com/PixeroJan/obsidian-onlyoffice),且需另装 [OnlyOffice 桌面端](https://www.onlyoffice.com/desktop.aspx)。
> - **手动装通用法**:下 GitHub release 的 `main.js` / `manifest.json` / `styles.css` → 放 `<vault-root>/.obsidian/plugins/<插件id>/` → 重启 Obsidian → 启用。嫌麻烦可装 **BRAT** 插件,用 GitHub URL 一键装。

## 3. 插件关键配置
- **Dataview**:默认即可(需要 JS 查询时再开 Enable JavaScript Queries)。
- **Templater**:模板目录指向 `60-模板`;绑定「新建笔记套模板」快捷键。
- **External File Embed and Link**:注册虚拟目录(如 `@code → <code-root>`),见 [[代码接入指南]]。
- **Obsidian Git**:设自动 commit 间隔(如 30 min)+ 远程私有 repo(可选备份)。
- **Smart Connections**:首次启动自动选**本地嵌入模型**(如 `all-MiniLM-L6-v2` 或 `Xenova` 系列,纯本地不联网,隐私安全);建库时全量索引 vault(几分钟,视文件数);开启右侧栏 "Smart Chat / Connections" 面板即可用。

## 4. 预置配置文件
- `.obsidian/app.json`:附件目录等基础项
- `.obsidian/community-plugins.json`:声明上述插件清单(实际安装需在 UI 点「Browse」)

> 社区插件本体需联网下载,无法在 CLI 直接装。在 Obsidian 里点「Browse」安装最快(几秒),装完自动写入 `plugins/` 目录。

## 5. 外观 / 快捷键
- 主题按喜好(Dark / Minimal 等)。
- 建议绑定快捷键:新建笔记、命令面板、全局搜索、打开今日笔记。

## 6. 同步与备份
- 推荐 **Obsidian Git** 自动备份到私有 GitHub 仓库(若网络受限,配置 HTTP/HTTPS 代理为 `<代理地址>`)。
- 多设备可选 Obsidian Sync(官方付费)或 Syncthing / Git。

## 7. OCR / 图像理解(可选)

> 视觉模型调用涉及 API 凭据,**凭据绝对不入库**——使用环境变量或本地未追踪配置文件,不要硬编码到笔记 / 脚本 / 配置中。

需要 OCR 文字识别或图像理解时,可选:
- **本地**:PaddleOCR / Tesseract(离线,无凭据,适合批量)
- **API**:OpenAI 兼容接口的视觉模型(自备 API key,走环境变量注入)

扫描件 / 图形化资料优先**高分辨率渲染(400dpi)+ 图文理解模型**;纯文字扫描件可用 OCR 专用模型。

## 关联
- 架构背景:见 [[架构设计]]
- 代码桥接:见 [[代码接入指南]]
- 模板集:`60-模板/`
