# -*- coding: utf-8 -*-
"""kb_ocr_media 单测:mock OCR HTTP 接口(_http_post_json),不真实调用,不费配额。"""
import os, sys, json
from pathlib import Path
from unittest.mock import patch

# 设必需的环境变量(在 import kb_ocr_media 之前)
os.environ.setdefault("VAULT_ROOT", str(Path(__file__).resolve().parent.parent))
os.environ.setdefault("SILICONFLOW_API_KEY", "test-key-placeholder-not-real")

sys.path.insert(0, str(Path(__file__).parent.parent))
import kb_ocr_media as M


# ---- ocr_image:mock HTTP,验证请求构造与响应解析 ----

def _fake_resp(content: str):
    """构造 OCR 风格的响应 bytes。"""
    return json.dumps({"choices": [{"message": {"content": content}}]}).encode("utf-8")


def test_ocr_image_returns_text():
    """mock _http_post_json 返回正常 JSON,ocr_image 解析出文字。"""
    with patch("kb_ocr_media._http_post_json", return_value=_fake_resp("图内识别文字")):
        text = M.ocr_image(b"\x89PNG\r\n\x1a\n" * 10, "image/png")
    assert text == "图内识别文字"


def test_ocr_image_failure_returns_empty():
    """HTTP 异常时 ocr_image 返回空串,不抛。"""
    with patch("kb_ocr_media._http_post_json", side_effect=Exception("network down")):
        text = M.ocr_image(b"bad", "image/png")
    assert text == ""


def test_ocr_image_filters_model_chatter():
    """OCR 模型偶发返回对话式输出,应丢弃(当失败处理,防污染清单)。"""
    chatter = "这段文字是否完整地呈现了图中图标和文字的内容？如果您需要进一步的帮助,请随时告诉我！"
    with patch("kb_ocr_media._http_post_json", return_value=_fake_resp(chatter)):
        text = M.ocr_image(b"img", "image/png")
    assert text == ""


def test_is_model_chatter():
    assert M._is_model_chatter("请随时告诉我")
    assert M._is_model_chatter("xxx 是否完整地呈现了图 yyy")
    assert not M._is_model_chatter("A-axis C-axis Y-axis")  # 真实图内文字不误杀


def test_ocr_image_uses_no_proxy_opener():
    """模块级 _opener 不走代理:build_opener(ProxyHandler({})) 跳过默认 ProxyHandler,
    空 proxies 的 ProxyHandler 不注册 <proto>_open → http/https 链无代理拦截 → 直连。"""
    from urllib.request import ProxyHandler
    # http/https 路由链里不应含任何 ProxyHandler(否则会被代理拦截)
    for proto in ("http", "https"):
        chain = M._opener.handle_open.get(proto, [])
        assert not any(isinstance(h, ProxyHandler) for h in chain), \
            f"{proto} 链含 ProxyHandler → 会走代理"


def test_no_proxy_opener_ignores_env(monkeypatch):
    """关键:env 设了代理,build_opener(ProxyHandler({})) 仍不走代理(siliconflow 国内直连)。
    默认 ProxyHandler 被跳过(不读 env/注册表),空 proxies 的不注册 → https 直连。"""
    from urllib.request import ProxyHandler, build_opener
    monkeypatch.setenv("HTTP_PROXY", "http://proxy.test.example:9999")
    monkeypatch.setenv("HTTPS_PROXY", "http://proxy.test.example:9999")
    opener = build_opener(ProxyHandler({}))
    https_chain = opener.handle_open.get("https", [])
    assert not any(isinstance(h, ProxyHandler) for h in https_chain), \
        "env 有代理时 https 链仍含 ProxyHandler → 会走代理(违反直连要求)"


# ---- find_list_for_image:文件名 → 分清单 反查 ----

def test_find_list_for_image_doc():
    p = Path("中框轮廓提取技术交底书-p2-图1.png")
    lst = M.find_list_for_image(p)
    assert lst is not None
    assert "中框轮廓提取技术交底书-媒体清单" in lst.name


def test_find_list_for_image_slide():
    p = Path("FACA报告-slide3-图1.png")
    lst = M.find_list_for_image(p)
    assert lst is not None
    assert lst.name == "FACA报告-媒体清单.md"


def test_find_list_for_image_unparseable():
    """无法解析命名(无定位段)返回 None。"""
    p = Path("散图无命名.png")
    assert M.find_list_for_image(p) is None


# ---- _clean_ocr_text:清洗 | 换行 + 截断 ----

def test_clean_ocr_text_strips_pipe_and_newline():
    assert M._clean_ocr_text("a|b\nc") == "a/b c"


def test_clean_ocr_text_truncates():
    long = "字" * (M.OCR_TEXT_MAX + 50)
    assert len(M._clean_ocr_text(long)) == M.OCR_TEXT_MAX


def test_clean_ocr_text_empty():
    assert M._clean_ocr_text("   ") == ""


# ---- _replace_ocr_col:只替换第5列(末列),不碰第4列 ----

def test_replace_ocr_col_targets_last_only():
    """第4列(关联笔记)与第5列(OCR)同为 —,只替换第5列。"""
    line = "| `[x.png](x)` | p1 | 图说 | — | — |"
    new, did = M._replace_ocr_col(line, "OCR文字")
    assert did
    assert new == "| `[x.png](x)` | p1 | 图说 | — | OCR文字 |"


def test_replace_ocr_col_idempotent_on_text():
    """第5列已有文字(非 —),不匹配 → 幂等。"""
    line = "| `[x.png](x)` | p1 | 图说 | — | 旧OCR |"
    new, did = M._replace_ocr_col(line, "新OCR")
    assert not did
    assert new == line


# ---- update_list_ocr:端到端写回(用 tmp_path 不碰真实清单)----

def test_update_list_ocr_replaces_dash(tmp_path):
    lp = tmp_path / "test-媒体清单.md"
    lp.write_text(
        "---\ncreated: 2026-06-28\nupdated: 2026-06-28\ntags: [媒体清单]\n---\n\n"
        "| `[test-doc-段1-图1.png](50-附件/media/test-doc-段1-图1.png)` | doc-段1 | 目录 | — | — |\n",
        encoding="utf-8")
    ok = M.update_list_ocr(lp, "test-doc-段1-图1.png", "图内识别文字")
    assert ok
    content = lp.read_text(encoding="utf-8")
    assert "图内识别文字" in content
    # 第4列(关联笔记)的 — 保留,第5列已替换 → 整行只剩 1 个 —
    row = [l for l in content.split("\n") if "test-doc" in l][0]
    assert row.count("—") == 1


def test_update_list_ocr_idempotent(tmp_path):
    """OCR 列已有文字,不覆盖,不写盘。"""
    lp = tmp_path / "test-媒体清单.md"
    row = "| `[test-doc-段1-图1.png](x)` | doc-段1 | 目录 | — | 旧OCR |"
    lp.write_text(row, encoding="utf-8")
    ok = M.update_list_ocr(lp, "test-doc-段1-图1.png", "新OCR")
    assert not ok
    assert "旧OCR" in lp.read_text(encoding="utf-8")


def test_update_list_ocr_no_match_file(tmp_path):
    """图文件名不在清单 → 不写。"""
    lp = tmp_path / "test-媒体清单.md"
    lp.write_text("| `[other.png](x)` | p1 | c | — | — |", encoding="utf-8")
    ok = M.update_list_ocr(lp, "test-doc-段1-图1.png", "文字")
    assert not ok


def test_update_list_ocr_empty_text_no_write(tmp_path):
    """OCR 空文字不写(OCR 失败保护)。"""
    lp = tmp_path / "test-媒体清单.md"
    lp.write_text("| `[x.png](x)` | p1 | c | — | — |", encoding="utf-8")
    ok = M.update_list_ocr(lp, "x.png", "   ")
    assert not ok


def test_update_list_ocr_bumps_updated(tmp_path):
    """改了内容同步刷新 frontmatter updated(架构§4)。"""
    lp = tmp_path / "test-媒体清单.md"
    lp.write_text(
        "---\ncreated: 2026-06-28\nupdated: 2026-01-01\ntags: [媒体清单]\n---\n\n"
        "| `[x.png](x)` | p1 | c | — | — |", encoding="utf-8")
    M.update_list_ocr(lp, "x.png", "文字")
    from datetime import date
    assert f"updated: {date.today().isoformat()}" in lp.read_text(encoding="utf-8")


def test_update_list_ocr_escapes_pipe(tmp_path):
    """OCR 文字含 | → 清洗为 /,不破坏表格。"""
    lp = tmp_path / "test-媒体清单.md"
    lp.write_text("| `[x.png](x)` | p1 | c | — | — |", encoding="utf-8")
    M.update_list_ocr(lp, "x.png", "左|右")
    row = [l for l in lp.read_text(encoding="utf-8").split("\n") if "x.png" in l][0]
    assert "左/右" in row
    assert row.count("|") == 6  # 仍是 5 数据列(6 个 |)


# ---- _should_ocr:阈值与幂等判定 ----

def test_should_ocr_empty_caption():
    run, _ = M._should_ocr("", "—", False)
    assert run  # 空 caption → 跑


def test_should_ocr_short_caption():
    run, _ = M._should_ocr("短说明", "—", False)
    assert run  # ≤20 → 跑


def test_should_ocr_long_caption_skipped():
    run, reason = M._should_ocr("这是一段超过二十个字的图说周边文字描述用于测试阈值跳过逻辑", "—", False)
    assert not run
    assert "caption" in reason


def test_should_ocr_all_flag_overrides_threshold():
    caption = "这是一段超过二十个字的图说周边文字描述用于测试阈值跳过逻辑"
    run, _ = M._should_ocr(caption, "—", True)
    assert run  # --all 强制跑


def test_should_ocr_idempotent_skips_existing():
    run, reason = M._should_ocr("短", "已有OCR文字", False)
    assert not run
    assert "已有OCR" in reason


# ---- _parse_list_rows:清单解析 ----

def test_parse_list_rows(tmp_path):
    lp = tmp_path / "x-媒体清单.md"
    lp.write_text(
        "| 图文件 | 位置 | 图说/周边文字 | 关联笔记 | OCR文字(可选) |\n"
        "|--------|------|---------------|----------|----------------|\n"
        "| `[a-p1-图1.png](x)` | p1 | 短 | — | — |\n"
        "| `[b-p2-图1.png](x)` | p2 | 这是一段很长的图说超过二十个字用于测试 | [[笔记]] | 旧OCR |\n",
        encoding="utf-8")
    rows = M._parse_list_rows(lp)
    assert len(rows) == 2
    assert rows[0] == ("a-p1-图1.png", "短", "—")
    assert rows[1][2] == "旧OCR"
