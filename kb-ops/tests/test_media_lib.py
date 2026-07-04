# -*- coding: utf-8 -*-
import sys, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from media_lib import (extract_pptx_media, extract_docx_media, extract_xlsx_media,
                       extract_pdf_media, collect_loose_images, dedup_items, MediaItem)

FIX = Path(__file__).parent / "fixtures"

def test_pptx_extracts_images_with_caption():
    items = extract_pptx_media(FIX / "sample.pptx")
    assert len(items) > 0, "pptx 应提取出至少 1 张图"
    first = items[0]
    assert isinstance(first, MediaItem)
    assert first.blob and len(first.blob) > 100, "图二进制非空"
    assert first.location.startswith("slide"), f"定位应为 slideN, got {first.location}"
    assert first.source_doc == "sample", f"来源文档名去扩展名, got {first.source_doc}"
    assert first.filename.startswith("sample-slide"), f"文件名前缀, got {first.filename}"
    assert isinstance(first.caption, str)

def test_pptx_filename_unique_per_slide():
    items = extract_pptx_media(FIX / "sample.pptx")
    names = [i.filename for i in items]
    assert len(names) == len(set(names)), "同文档内文件名不应重复"

def test_docx_extracts_images():
    items = extract_docx_media(FIX / "sample.docx")
    assert len(items) > 0, "docx 应提取出图"
    first = items[0]
    assert first.location.startswith("doc-"), f"定位 doc-段N, got {first.location}"
    assert first.filename.startswith("sample-doc-"), f"文件名前缀, got {first.filename}"
    assert first.source_doc == "sample"

def test_xlsx_media_runs_without_error():
    xlsx = FIX / "sample.xlsx"
    if not xlsx.exists():
        return
    items = extract_xlsx_media(xlsx)
    for i in items:
        assert i.filename.startswith("sample-sheet"), i.filename
        assert i.location.startswith("sheet"), i.location

def test_pdf_extracts_images_with_page_text():
    items = extract_pdf_media(FIX / "sample.pdf")
    for i in items:
        assert i.location.startswith("p"), i.location
        assert i.filename.startswith("sample-p"), i.filename
        assert i.source_doc == "sample"
        assert isinstance(i.caption, str)

def test_dedup_by_content_hash():
    a = MediaItem("a-slide1-图1.png", b"\x89PNG\r\n\x1a\n" * 10, "slide1", "cap", "src")
    b = MediaItem("b-p2-图1.png", b"\x89PNG\r\n\x1a\n" * 10, "p2", "cap2", "src2")
    c = MediaItem("c-p3-图1.png", b"different", "p3", "cap3", "src3")
    out = dedup_items([a, b, c])
    assert len(out) == 2, "同内容去重,保留首次"

def test_collect_loose_images():
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "x.png").write_bytes(b"pngdata")
        (Path(d) / "y.txt").write_text("not image")
        items = collect_loose_images(Path(d))
        assert len(items) == 1
        assert items[0].filename.endswith(".png")
