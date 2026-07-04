---
name: ppt-from-markdown
description: "Markdown 快速转 PPT 工作流。1分钟生成培训PPT初稿。支持大纲自动分页、自动配图、样式模板。触发词：生成PPT、快速PPT、md转ppt、培训PPT。"
---

# Markdown PPT 快速生成工作流

## 快速开始

```
用户说：生成一份<主题>培训 PPT
↓
1. 生成结构化 Markdown 大纲
2. Pandoc 转换为 PPTX
3. 自动搜索配图插入
4. 导出最终文件
```

## 步骤 1: 生成结构化大纲

标准 Markdown 格式：

```markdown
# 培训主标题

## 第1页：封面
- 副标题：新员工入职培训系列
- 日期：2026年6月
- 部门：技术部

## 第2页：目录
- 一、产品概述
- 二、核心功能
- 三、操作指南
- 四、常见问题

## 第3页：产品概述
### 什么是<产品名>
- <产品描述>
- <产品特性>
- 节拍 2s/圈
```

## 步骤 2: Pandoc 转换

使用 FileSystem MCP 保存 `.md` 文件，然后：

```bash
pandoc training.md -o training.pptx
```

高级选项：
```bash
# 使用公司模板
pandoc training.md -o training.pptx --reference-doc=company-template.pptx

# 指定幻灯片大小
pandoc training.md -o training.pptx -V geometry:16x9
```

## 步骤 3: 自动配图优化

对关键页面使用 Brave Search MCP：

```
搜索关键词：
- "工业检测设备 自动化"（封面）
- "多轴联动 机械臂"（技术页）
- "质量检测 工厂"（应用页）
```

## 触发词

- "生成 PPT" / "快速生成 PPT"
- "Markdown 转 PPT" / "md 转 ppt"
- "培训材料" / "培训 PPT"
- "做一份汇报"
