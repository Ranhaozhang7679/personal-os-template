---
description: 提取视频关键帧到 50-附件/media/ 并建关键帧清单(mp4/avi/mov/mkv/wmv/flv)
argument-hint: "[视频路径 | 目录 | --all]  缺省=扫 50-附件/ 全量视频"
---

你调用 `<kb-ops>/kb_extract_keyframes.py` 提取视频关键帧,建清单。

## 1. 解析参数 `$ARGUMENTS`

- 空 → `--all`(扫 `50-附件/` 全量视频)
- 路径(文件/目录)→ 原样传给脚本
- 路径须在 `<vault-root>/50-附件/` 下,否则拒绝并提示用户

## 2. 执行

```bash
py "<kb-ops>/kb_extract_keyframes.py" <参数>
```

## 3. 报告

读脚本 stdout,向用户报告:处理了几个视频、共抽几张关键帧、生成/更新了哪些关键帧清单。要点:

- 关键帧命名 `<视频名>-kf<序号>.png`,存 `50-附件/media/`
- 每视频上限 20 张(超量均匀采样,含首末),sha256 去重
- 清单在 `50-附件/media/_媒体清单/<视频名>-关键帧清单.md`,含每帧时间点
- 某视频 0 关键帧(损坏/纯音频伪装)时说明「该视频无 I 帧可抽」

## 4. 后续建议(可选)

- 关键帧 png 默认无笔记嵌入,会出现在 healthcheck「媒体-未解读图」段 —— 这是**预期状态**(关键帧待解读/嵌入相关笔记),不是 bug。若要消除,在相关解读笔记 `![[视频名-kfNN.png]]` 嵌入即可。
- 跑一次 `kb_healthcheck.py` 确认媒体对账段无新断链(关键帧清单已自带出链 `[[媒体索引]]`,且媒体索引会自动 glob 出关键帧清单提供入链,不会成孤岛)。
- 依赖 `imageio-ffmpeg`(自带 ffmpeg 二进制,无需系统装 ffmpeg)。首次用前确认已 `pip install imageio-ffmpeg`。
