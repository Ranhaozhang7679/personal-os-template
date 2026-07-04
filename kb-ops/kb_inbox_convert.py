# -*- coding: utf-8 -*-
# 收件箱异构文件文本提取器:docx/xlsx/pdf/pptx/html → md 文本到 stdout。
# 夜间 pipeline(阶段1)调用:把收件箱异构文件提取为 md 文本,供 headless claude 消化。
# 仿 kb_healthcheck.py 模式;白名单 Bash(*kb_inbox_convert*)。
#
# 输出协议(防御性设计 A):stdout 首行是确定性状态哨兵,不靠语义识别:
#   #CONVERT:OK format=<ext>                  成功,首行之后是 md 正文
#   #CONVERT:SCAN_NEEDED format=pdf chars=<N> 扫描件(无/极少文本层),exit 0,跳过
# 失败走 exit 1 + stderr(双重信号,不进 stdout,避免污染消化流)。
#
# 防御性设计 C:输入路径必须位于 <vault-root>/00-收件箱/ 下,越界 exit 2,
# 防被诱导读取 vault / 代码根外文件并输出到 claude 上下文 / 夜间日志。
#
# 退出码:0=成功(OK 正文 / SCAN_NEEDED 跳过);1=失败(不支持/损坏/读取异常);
#        2=参数错误 / 路径越界。
import os, sys, argparse
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')   # 错误信息也走 UTF-8(Windows 默认 CP936,headless 读 stderr 会乱码)

_ap = argparse.ArgumentParser(description="收件箱异构文件文本提取器")
_ap.add_argument("--vault", default=os.environ.get("VAULT_ROOT", "."),
                 help="vault 根目录(默认读 VAULT_ROOT 环境变量)")
_ap.add_argument("src", help="收件箱内文件绝对路径")
_args = _ap.parse_args()

VAULT = Path(_args.vault).resolve()
INBOX = VAULT / "00-收件箱"
SCAN_MIN_CHARS = 50    # pdf 非空白字符少于此 → 判扫描件(A 协议阈值,可调)
XLSX_MAX_ROWS = 500    # xlsx 每 sheet 最多输出行数,防巨表爆 stdout


def fail(msg, code=1):
    """失败:错误到 stderr + exit;绝不进 stdout。"""
    print(msg, file=sys.stderr)
    sys.exit(code)


def emit_ok(ext, body, src):
    """成功:首行哨兵 + 正文 + 源文件尾注到 stdout,exit 0。"""
    print(f"#CONVERT:OK format={ext.lstrip('.')}")
    out = body.rstrip() + f"\n\n---\n_源文件: {src.name}({ext} 提取自 kb_inbox_convert)_\n"
    sys.stdout.write(out)
    sys.exit(0)


def emit_scan(ext, chars):
    """扫描件:哨兵 + 提示到 stdout,exit 0(让 claude 跳过并记日志)。"""
    print(f"#CONVERT:SCAN_NEEDED format={ext.lstrip('.')} chars={chars}")
    print(f"[扫描件] 该 {ext} 无/极少文本层(提取到 {chars} 个非空白字符),疑为图片型扫描件。")
    print("当前 pipeline 不做 OCR,请人工转文本或等待 v3.2(tesseract OCR)支持。")
    sys.exit(0)


# ---------- 各格式提取 ----------

def from_docx(p):
    import docx
    d = docx.Document(str(p))
    out = [f"# {p.stem}\n"]
    paras = [par.text for par in d.paragraphs if par.text.strip()]
    if paras:
        out.append("\n".join(paras))
    for i, tbl in enumerate(d.tables, 1):
        rows = tbl.rows
        if not rows:
            continue
        out.append(f"\n\n## 表格 {i}\n")

        def cell(c):
            return c.text.strip().replace("\n", " ").replace("|", "\\|")
        head = [cell(c) for c in rows[0].cells]
        out.append("| " + " | ".join(head) + " |")
        out.append("|" + "|".join(["---"] * len(head)) + "|")
        for r in rows[1:]:
            out.append("| " + " | ".join(cell(c) for c in r.cells) + " |")
    return "\n".join(out)


def from_xlsx(p):
    import openpyxl
    wb = openpyxl.load_workbook(str(p), read_only=True, data_only=True)
    out = [f"# {p.stem}\n"]
    for ws in wb.worksheets:
        out.append(f"\n## Sheet: {ws.title}\n")
        rcount = 0
        for r in ws.iter_rows(values_only=True):
            cells = [("" if v is None else str(v)).replace("\n", " ").replace("|", "\\|") for v in r]
            if not any(c.strip() for c in cells):
                continue
            if rcount == 0:
                out.append("| " + " | ".join(cells) + " |")
                out.append("|" + "|".join(["---"] * len(cells)) + "|")
            else:
                out.append("| " + " | ".join(cells) + " |")
            rcount += 1
            if rcount >= XLSX_MAX_ROWS:
                out.append(f"\n_(表格过大,已截断前 {XLSX_MAX_ROWS} 行,完整数据见原件)_")
                break
        if rcount == 0:
            out.append("_(空 sheet)_")
    wb.close()
    return "\n".join(out)


def from_pdf(p):
    import pdfplumber
    pages_text = []
    with pdfplumber.open(str(p)) as pdf:
        for page in pdf.pages:
            pages_text.append(page.extract_text() or "")
    full = "\n\n".join(s for s in pages_text if s.strip())
    nonblank = len("".join(full.split()))   # 去所有空白后的字符数
    if nonblank < SCAN_MIN_CHARS:
        emit_scan(".pdf", nonblank)         # 内部 sys.exit(0)
    out = [f"# {p.stem}\n"]
    for i, t in enumerate(pages_text, 1):
        if t.strip():
            out.append(f"\n## 第 {i} 页\n\n{t.strip()}")
    return "\n".join(out)


def from_pptx(p):
    import pptx
    prs = pptx.Presentation(str(p))
    out = [f"# {p.stem}\n"]
    for i, slide in enumerate(prs.slides, 1):
        texts = []
        for shape in slide.shapes:
            if shape.has_text_frame:
                for para in shape.text_frame.paragraphs:
                    line = "".join(run.text for run in para.runs).strip()
                    if line:
                        texts.append(line)
        if slide.has_notes_slide:
            notes = slide.notes_slide.notes_text_frame.text.strip()
            if notes:
                texts.append(f"_备注: {notes}_")
        if texts:
            out.append(f"\n## 幻灯片 {i}\n\n" + "\n".join(texts))
        else:
            out.append(f"\n## 幻灯片 {i}\n\n_(无文本,可能为图片)_")
    return "\n".join(out)


def from_html(p):
    raw = p.read_text(encoding="utf-8", errors="replace")
    try:
        import trafilatura
        text = trafilatura.extract(raw, include_tables=True, include_links=False, include_images=False)
        if text and text.strip():
            return f"# {p.stem}\n\n" + text.strip()
    except Exception:
        pass
    # 降级 bs4(已有):粗暴去 script/style/nav 后 get_text
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(raw, "html.parser")
    for tag in soup(["script", "style", "nav", "header", "footer"]):
        tag.decompose()
    lines = [ln.strip() for ln in soup.get_text(separator="\n").splitlines() if ln.strip()]
    return f"# {p.stem}\n\n" + "\n".join(lines)


DISPATCH = {
    ".docx": from_docx,
    ".xlsx": from_xlsx,
    ".pdf": from_pdf,
    ".pptx": from_pptx,
    ".html": from_html,
    ".htm": from_html,
}


def main():
    src = Path(_args.src).resolve()
    # 防御性设计 C:路径白名单校验
    try:
        src.relative_to(INBOX.resolve())
    except ValueError:
        fail(f"输入路径越界: {src} 不在 {INBOX} 下(仅允许收件箱内文件)", code=2)
    if not src.is_file():
        fail(f"文件不存在或非文件: {src}", code=1)

    ext = src.suffix.lower()
    if ext in (".md", ".txt"):           # 透传(统一入口,prompt 一般直接读不走脚本)
        emit_ok(ext, src.read_text(encoding="utf-8", errors="replace"), src)

    fn = DISPATCH.get(ext)
    if not fn:
        fail(f"不支持的格式: {ext}(支持 .docx/.xlsx/.pdf/.pptx/.html/.htm/.md/.txt)", code=1)
    try:
        body = fn(src)
    except SystemExit:
        raise                            # emit_scan 的 exit 0 透传,不当失败
    except Exception as e:
        fail(f"转换失败 [{ext}]: {e}", code=1)
    emit_ok(ext, body, src)


if __name__ == "__main__":
    main()
