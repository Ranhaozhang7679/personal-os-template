# -*- coding: utf-8 -*-
"""媒体提取库:从 Office/PDF 文档提取图片 + 周边文字,产出 MediaItem 列表。
Office 走 zipfile(零依赖);PDF 走 pymupdf。
命名:<来源文档名>-<定位>-<序号>.<ext>,扁平存 50-附件/media/。"""
import re, zipfile, hashlib
from dataclasses import dataclass
from pathlib import Path


@dataclass
class MediaItem:
    filename: str    # 目标文件名(含前缀,无目录)
    blob: bytes      # 图片二进制
    location: str    # 定位:slideN / pN / doc-段N / sheet名
    caption: str     # 周边文字(图说/所在页文本),可空
    source_doc: str  # 来源文档名(去扩展名去空格)


def _source_name(path: Path) -> str:
    """来源文档名:去扩展名 + 去空格 + 去 wikilink/文件名不友好字符。
    # ? [ ] | ^ 等会破坏 Obsidian [[wikilink]] 解析或 Windows 文件名,替换为空。
    例:C#运动控制程序设计规范.docx → C运动控制程序设计规范(去 #)。"""
    name = path.stem.replace(" ", "")
    for ch in "#?[]|^\\":
        name = name.replace(ch, "")
    return name


def _ext_from_media_name(name: str) -> str:
    """从 zip 内 media 文件名取扩展名(pptx 内可能 image1.png/jpeg/gif)。"""
    return Path(name).suffix.lower() or ".png"


IMG_EXTS = (".png", ".jpg", ".jpeg", ".gif", ".webp")


def extract_pptx_media(path: Path) -> list[MediaItem]:
    """pptx:解 zip 取 ppt/media/ 图片,按 slideN.xml.rels 映射到幻灯片号,
    周边文字 = 该幻灯片所有文本框文本。"""
    src = _source_name(path)
    items = []
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        slide_rels = [n for n in names if re.match(r'ppt/slides/_rels/slide\d+\.xml\.rels$', n)]
        slide_rels.sort(key=lambda n: int(re.search(r'slide(\d+)', n).group(1)))
        media_blobs = {}
        for n in names:
            if re.match(r'ppt/media/[^/]+$', n):
                media_blobs[n] = z.read(n)
        slide_text = {}
        for n in slide_rels:
            num = int(re.search(r'slide(\d+)', n).group(1))
            xml = z.read(f'ppt/slides/slide{num}.xml').decode('utf-8', 'ignore')
            xml = xml.replace('</a:p>', '\n')
            t = re.sub(r'<[^>]+>', '', xml)
            t = re.sub(r'\n{2,}', '\n', t).strip()
            slide_text[num] = t
        per_slide_count = {}
        for rel in slide_rels:
            num = int(re.search(r'slide(\d+)', rel).group(1))
            rxml = z.read(rel).decode('utf-8', 'ignore')
            targets = re.findall(r'Target="\.\./media/([^"]+)"', rxml)
            for tgt in targets:
                key = f'ppt/media/{tgt}'
                if key not in media_blobs:
                    continue
                per_slide_count[num] = per_slide_count.get(num, 0) + 1
                idx = per_slide_count[num]
                ext = _ext_from_media_name(tgt)
                fname = f"{src}-slide{num}-图{idx}{ext}"
                items.append(MediaItem(
                    filename=fname, blob=media_blobs[key],
                    location=f"slide{num}", caption=slide_text.get(num, ""),
                    source_doc=src,
                ))
    return items


def extract_docx_media(path: Path) -> list[MediaItem]:
    """docx:解 zip 取 word/media/ 图片。定位用图片在 document.xml 中出现的顺序
    (段N = 第 N 个出现的图)。周边文字 = 解析 document.xml 段落,取图所在段落 +
    前一段落文本(zipfile 无法精确锚定图在段落中的位置,取相邻两段做上下文)。"""
    src = _source_name(path)
    items = []
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        media_blobs = {n: z.read(n) for n in names if re.match(r'word/media/[^/]+$', n)}
        doc = z.read('word/document.xml').decode('utf-8', 'ignore')
        rels_xml = z.read('word/_rels/document.xml.rels').decode('utf-8', 'ignore')
        rid_to_media = {}
        for m in re.finditer(r'Id="(rId\d+)"[^>]*Target="media/([^"]+)"', rels_xml):
            rid_to_media[m.group(1)] = f'word/media/{m.group(2)}'
        paras = doc.split('</w:p>')
        paras_text = []
        for p in paras:
            t = re.sub(r'<[^>]+>', '', p)
            t = re.sub(r'\s+', ' ', t).strip()
            paras_text.append(t)
        embeds = re.findall(r'r:embed="(rId\d+)"', doc)
        seen = {}
        for i, rid in enumerate(embeds):
            media_key = rid_to_media.get(rid)
            if not media_key or media_key not in media_blobs:
                continue
            seen[rid] = seen.get(rid, 0) + 1
            idx = seen[rid]
            ext = _ext_from_media_name(media_key)
            fname = f"{src}-doc-段{i+1}-图{idx}{ext}"
            ctx = next((t for t in reversed(paras_text[:i+1]) if t), "")
            items.append(MediaItem(
                filename=fname, blob=media_blobs[media_key],
                location=f"doc-段{i+1}", caption=ctx, source_doc=src,
            ))
    return items


def extract_xlsx_media(path: Path) -> list[MediaItem]:
    """xlsx:解 zip 取 xl/media/ 图片。xlsx 图片到单元格的精确映射需解析 drawing,
    本实现取所有 media 图片,location 标 sheet 名(从 workbook.xml 取),caption=sheet 名。
    精确单元格定位留后续。"""
    src = _source_name(path)
    items = []
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        media = [n for n in names if re.match(r'xl/media/[^/]+$', n)]
        if not media:
            return items
        sheet_names = []
        if 'xl/workbook.xml' in names:
            wb = z.read('xl/workbook.xml').decode('utf-8', 'ignore')
            sheet_names = re.findall(r'<sheet [^>]*name="([^"]+)"', wb)
        sheet_label = sheet_names[0] if sheet_names else "sheet1"
        for i, n in enumerate(media, 1):
            ext = _ext_from_media_name(n)
            fname = f"{src}-sheet{sheet_label}-图{i}{ext}" if sheet_names else f"{src}-sheet1-图{i}{ext}"
            items.append(MediaItem(
                filename=fname, blob=z.read(n),
                location=f"sheet{sheet_label}", caption=sheet_label, source_doc=src,
            ))
    return items


def extract_pdf_media(path: Path) -> list[MediaItem]:
    """PDF:用 pymupdf 按页提取图片,周边文字 = 该页 get_text()。
    去重:同页同图(PDF 常重复引用)按 sha256 去重,保留首次。"""
    import fitz
    src = _source_name(path)
    items = []
    seen_hashes = set()
    doc = fitz.open(path)
    try:
        per_page_count = {}
        for pno in range(len(doc)):
            page = doc[pno]
            text = page.get_text().strip()
            for img_info in page.get_images(full=True):
                xref = img_info[0]
                try:
                    blob = doc.extract_image(xref)["image"]
                except Exception:
                    continue
                h = hashlib.sha256(blob).hexdigest()
                if h in seen_hashes:
                    continue
                seen_hashes.add(h)
                per_page_count[pno+1] = per_page_count.get(pno+1, 0) + 1
                idx = per_page_count[pno+1]
                ext = "." + (img_info[8] if len(img_info) > 8 and img_info[8] else "png")
                ext = ext.lower()
                if ext not in (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp"):
                    ext = ".png"
                fname = f"{src}-p{pno+1}-图{idx}{ext}"
                items.append(MediaItem(
                    filename=fname, blob=blob,
                    location=f"p{pno+1}", caption=text, source_doc=src,
                ))
    finally:
        doc.close()
    return items


def dedup_items(items: list[MediaItem]) -> list[MediaItem]:
    """按 sha256(blob) 去重,保留首次出现的(同图多来源只留首份)。"""
    seen = set()
    out = []
    for it in items:
        h = hashlib.sha256(it.blob).hexdigest()
        if h in seen:
            continue
        seen.add(h)
        out.append(it)
    return out


def collect_loose_images(dir: Path) -> list[MediaItem]:
    """扫目录下散图(png/jpg/jpeg/gif/webp),不提取只登记。
    caption = 文件名 + 所在目录名(上下文线索)。"""
    src = dir.name.replace(" ", "")
    items = []
    for p in sorted(dir.rglob("*")):
        if p.suffix.lower() in IMG_EXTS:
            items.append(MediaItem(
                filename=p.name,
                blob=p.read_bytes(),
                location=str(p.parent.name),
                caption=f"{p.parent.name}/{p.name}",
                source_doc=src,
            ))
    return items
