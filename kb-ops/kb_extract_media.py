# -*- coding: utf-8 -*-
"""媒体提取入口:扫文档 → 提图 → 写 50-附件/media/ → 生成分媒体清单。
用法:
  py kb_extract_media.py <文档路径>        提取单个文档
  py kb_extract_media.py <目录>            批量提取目录
  py kb_extract_media.py --all             扫 50-附件/ 全量补提取
  py kb_extract_media.py --vault /path     指定 vault 根目录
仿 kb_healthcheck.py / kb_inbox_convert.py 模式;白名单建议 Bash(*kb_extract_media*)。
路径白名单:输入须在 <vault-root>/50-附件/ 或 00-收件箱/ 下,越界 exit 2。"""
import os, sys, re, argparse
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

sys.path.insert(0, str(Path(__file__).parent))
from media_lib import (extract_pptx_media, extract_docx_media, extract_xlsx_media,
                       extract_pdf_media, collect_loose_images, dedup_items, MediaItem)

_ap = argparse.ArgumentParser(description="媒体提取入口")
_ap.add_argument("--vault", default=os.environ.get("VAULT_ROOT", "."),
                 help="vault 根目录(默认读 VAULT_ROOT 环境变量)")
_ap.add_argument("target", nargs="?", default=None,
                 help="文档路径 / 目录 / --all")
_args = _ap.parse_args()

VAULT = Path(_args.vault).resolve()
MEDIA_DIR = VAULT / "50-附件" / "media"
LIST_DIR = MEDIA_DIR / "_媒体清单"
ALLOWED_ROOTS = [VAULT / "50-附件", VAULT / "00-收件箱"]

EXT_TO_FN = {
    ".pptx": extract_pptx_media,
    ".docx": extract_docx_media,
    ".xlsx": extract_xlsx_media,
    ".pdf": extract_pdf_media,
}


def _check_path(p: Path):
    """防御性设计 C:输入路径须在白名单根下。"""
    p = p.resolve()
    if not any(p == r or r in p.parents for r in ALLOWED_ROOTS):
        sys.stderr.write(f"[越界] 路径不在 50-附件/00-收件箱 下: {p}\n")
        sys.exit(2)


def _write_media_and_list(items: list[MediaItem], source_path: Path):
    """写图到 media/ + 生成分清单。items 来自单一来源文档。"""
    items = dedup_items(items)
    MEDIA_DIR.mkdir(parents=True, exist_ok=True)
    LIST_DIR.mkdir(parents=True, exist_ok=True)
    written = []
    for it in items:
        out = MEDIA_DIR / it.filename
        if not out.exists():  # 幂等:已存在不覆盖
            out.write_bytes(it.blob)
        written.append(it)
    src_name = items[0].source_doc if items else source_path.stem.replace(" ", "")
    list_path = LIST_DIR / f"{src_name}-媒体清单.md"
    rel_media = "50-附件/media"
    rows = []
    for it in written:
        cap = it.caption.replace("|", "/").replace("\n", " ")[:80]
        rows.append(f"| `[{it.filename}]({rel_media}/{it.filename})` | {it.location} | {cap} | — | — |")
    fm = (
        "---\n"
        f"created: 2026-06-28\nupdated: 2026-06-28\n"
        f"tags: [媒体清单, 媒体索引]\ntype: reference\nstatus: reference\n"
        f"source: {source_path.relative_to(VAULT).as_posix() if source_path.is_relative_to(VAULT) else source_path}\n"
        "---\n\n"
    )
    body = f"# {src_name} — 媒体清单\n\n"
    body += f"> 来源:`{source_path.name}`。图片存 `50-附件/media/`,嵌入用 `![[{src_name}-...]]`。\n\n"
    body += "| 图文件 | 位置 | 图说/周边文字 | 关联笔记 | OCR文字(可选) |\n"
    body += "|--------|------|---------------|----------|----------------|\n"
    body += "\n".join(rows) if rows else "| — | — | (无图提取) | — | — |"
    body += "\n\n## 关联\n\n- [[媒体索引]] — 全局媒体索引\n"
    list_path.write_text(fm + body, encoding="utf-8")
    return len(written), list_path


def extract_one(path: Path):
    ext = path.suffix.lower()
    fn = EXT_TO_FN.get(ext)
    if not fn:
        return 0, None, f"跳过(不支持 {ext})"
    try:
        items = fn(path)
    except Exception as e:
        return 0, None, f"失败: {e}"
    n, lp = _write_media_and_list(items, path)
    return n, lp, "OK"


def main():
    if _args.target is None:
        sys.stderr.write("用法: kb_extract_media.py <文档|目录|--all>\n")
        sys.exit(2)
    arg = _args.target
    targets = []
    if arg == "--all":
        for r in [VAULT / "50-附件"]:
            for ext in EXT_TO_FN:
                targets += list(r.rglob(f"*{ext}"))
    else:
        p = Path(arg)
        _check_path(p)
        if p.is_dir():
            for ext in EXT_TO_FN:
                targets += list(p.rglob(f"*{ext}"))
        else:
            _check_path(p)
            targets = [p]
    total = 0
    for t in targets:
        n, lp, status = extract_one(t)
        total += n
        print(f"[{status}] {t.name} -> {n} 图" + (f" 清单={lp.name}" if lp else ""))
    _refresh_global_index()
    print(f"\n完成: {len(targets)} 文档, {total} 图。")


def _refresh_global_index():
    """全局 Dataview 索引(不手写,聚合分清单)+ 静态分清单列表(双向链接防孤岛)。"""
    LIST_DIR.mkdir(parents=True, exist_ok=True)
    idx = LIST_DIR / "媒体索引.md"
    fm = (
        "---\ncreated: 2026-06-28\nupdated: 2026-06-28\n"
        "tags: [媒体索引, 索引]\ntype: reference\nstatus: active\n---\n\n"
    )
    body = "# 媒体索引（全局）\n\n"
    body += "> 自动聚合所有分媒体清单。找图:① 读相关笔记的 `![[图]]` 嵌入 ② 本页 Dataview 按关键词搜 ③ Grep `50-附件/media/_媒体清单/`。无图返回 null。\n\n"
    body += '```dataview\nTABLE 图文件 AS 图, source AS 来源文档\n'
    body += 'FROM "50-附件/media/_媒体清单"\n'
    body += 'WHERE type = "reference" AND contains(tags, "媒体清单")\n'
    body += 'SORT source\n```\n'
    # 静态列出所有分清单(出链到各分清单 = 给分清单提供入链,防孤岛;自动扫描不漂移)
    sub_lists = sorted(p.stem for p in LIST_DIR.glob("*.md") if p.stem != "媒体索引")
    if sub_lists:
        body += "\n## 分媒体清单\n\n"
        for s in sub_lists:
            body += f"- [[{s}]]\n"
    body += "\n## 关联\n\n- [[架构设计]] §6.1 图片提取与索引\n- [[Obsidian配置指南]]\n"
    idx.write_text(fm + body, encoding="utf-8")


if __name__ == "__main__":
    main()
