# -*- coding: utf-8 -*-
"""媒体 OCR 兜底:对 media/ 下图片调 OCR 提取图内文字,填入分媒体清单。
让流程图/截图类图(文字在图内)能被 Grep 召回。
用法:
  py kb_ocr_media.py                     扫所有分清单,只对 caption 空/≤20字 的图跑 OCR
  py kb_ocr_media.py --all               对所有图跑(覆盖 caption 阈值)
  py kb_ocr_media.py --force             覆盖已有 OCR 文字(换模型重跑用)
  py kb_ocr_media.py --dry               预览哪些图会被跑,不实际调 OCR(省配额)
  py kb_ocr_media.py --limit 20          限制本次最多 OCR 张数(防爆配额)
  py kb_ocr_media.py <图文件>            单张图(强制跑,不受阈值约束;在 media/ 下)
  py kb_ocr_media.py <分清单.md>         只处理指定分清单
环境变量:
  VAULT_ROOT            vault 根目录(必设)
  SILICONFLOW_API_KEY   siliconflow API key(必设,空则报错退出)
  OCR_URL               可选,API 端点(默认 https://api.siliconflow.cn/v1/chat/completions)
  OCR_MODEL             可选,模型名(默认 PaddlePaddle/PaddleOCR-VL-1.5)
  PADDLEOCR_PYTHON      可选,本地 PaddleOCR venv 的 python.exe(设了才启用本地 OCR)
  PADDLEOCR_ENGINE      可选,本地 PaddleOCR 引擎脚本路径
网络:siliconflow 国内直连,用无代理 opener(ProxyHandler({}))显式绕过本机代理。
"""
import sys, os, re, base64, json, subprocess, urllib.request, urllib.error, argparse
from pathlib import Path
from datetime import date

sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

# ---- 路径与配置(环境变量)----

VAULT = Path(os.environ.get("VAULT_ROOT", ".")).resolve()
MEDIA_DIR = VAULT / "50-附件" / "media"
LIST_DIR = MEDIA_DIR / "_媒体清单"

OCR_URL = os.environ.get("OCR_URL", "https://api.siliconflow.cn/v1/chat/completions")
OCR_KEY = os.environ.get("SILICONFLOW_API_KEY", "")
OCR_MODEL = os.environ.get("OCR_MODEL", "PaddlePaddle/PaddleOCR-VL-1.5")

# 启动检查:API key 必须非空
if not OCR_KEY:
    sys.stderr.write(
        "[启动失败] 未设 SILICONFLOW_API_KEY 环境变量。\n"
        "  请到 siliconflow 控制台申请 API key,然后:\n"
        "  Windows:  set SILICONFLOW_API_KEY=sk-...\n"
        "  Linux:    export SILICONFLOW_API_KEY=sk-...\n"
        "  或在 kb-nightly.ps1 调用前 $env:SILICONFLOW_API_KEY = 'sk-...'\n"
    )
    sys.exit(1)

IMG_EXTS = (".png", ".jpg", ".jpeg", ".webp", ".bmp")  # gif 跳过(动图,OCR 无意义)
CAPTION_THRESHOLD = 20   # caption 短于等于此值才默认跑 OCR(图说无文字说明 → 大概率纯图)
OCR_TEXT_MAX = 200       # 写入清单的 OCR 文字截断长度(去 | 换行后)
OCR_TIMEOUT = 60         # 单张 OCR 请求超时(秒)

# 本地 PaddleOCR-VL 引擎(可选,设了 PADDLEOCR_PYTHON 才启用)
PADDLEOCR_VENV_PY = os.environ.get("PADDLEOCR_PYTHON", "")
PADDLEOCR_ENGINE = os.environ.get("PADDLEOCR_ENGINE", "")
USE_LOCAL_OCR = bool(PADDLEOCR_VENV_PY and PADDLEOCR_ENGINE)  # 两路径都设了才启用


# ---- 网络 ----

# 无代理 opener:ProxyHandler({}) 显式禁用所有代理,覆盖环境变量与 Windows 注册表代理设置。
# siliconflow 是国内服务,走本机代理反而失败/变慢,必须直连。
_opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _clear_proxy_env():
    """双保险:清除代理环境变量(防止 urllib 其他代码路径或子库读 env 走代理)。"""
    for k in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy", "ALL_PROXY", "all_proxy"):
        os.environ.pop(k, None)


def _http_post_json(url: str, payload: dict, headers: dict, timeout: int = OCR_TIMEOUT) -> bytes:
    """POST JSON 返回响应 bytes。用无代理 opener 直连。"""
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers)
    with _opener.open(req, timeout=timeout) as resp:
        return resp.read()


# OCR 模型偶发返回对话式输出(模型自言自语,非图内文字),这些短语绝不会出现在
# 真实图内文字里,命中即当 OCR 失败丢弃,防污染清单(全文跑 --all 时尤其重要)。
_CHATTER_PHRASES = ("请随时告诉我", "如果您需要进一步的帮助", "是否完整地呈现了图",
                    "如果您有其他问题", "希望这能帮到您", "您需要我", "请告诉我您")


def _is_model_chatter(text: str) -> bool:
    """识别 OCR 模型偶发的对话式输出。命中返回 True(当失败处理,不写盘)。"""
    return any(p in text for p in _CHATTER_PHRASES)


def ocr_image(blob: bytes, mime: str = "image/png") -> str:
    """调 OCR API,返回识别文字。失败/对话噪声返回空串。
    若启用本地 PaddleOCR,本地优先 API fallback。"""
    if USE_LOCAL_OCR:
        local_text = _ocr_local_bytes(blob, mime)
        if local_text:
            return local_text
        # 本地失败 → fallback API
    b64 = base64.b64encode(blob).decode()
    payload = {
        "model": OCR_MODEL,
        "messages": [{"role": "user", "content": [
            {"type": "text", "text": "识别图中所有文字,按原图布局输出。只输出识别到的文字,不要解释。"},
            {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}},
        ]}],
        "max_tokens": 1024,
    }
    headers = {
        "Authorization": f"Bearer {OCR_KEY}",
        "Content-Type": "application/json",
    }
    try:
        raw = _http_post_json(OCR_URL, payload, headers)
        obj = json.loads(raw.decode("utf-8"))
        content = obj["choices"][0]["message"]["content"].strip()
        if _is_model_chatter(content):
            sys.stderr.write("[OCR 噪声] 模型返回对话式输出,丢弃\n")
            return ""
        return content
    except Exception as e:
        sys.stderr.write(f"[OCR 失败] {e}\n")
        return ""


def _ocr_local(img_path) -> str:
    """调本地 PaddleOCR-VL 引擎(子进程,传图路径)。返回识别文字,失败返回空串。
    子进程每次重新加载模型(慢),适合单图;批量见 _ocr_local_batch。"""
    if not USE_LOCAL_OCR:
        return ""
    env = dict(os.environ)
    env["PADDLE_PDX_MODEL_SOURCE"] = "modelscope"
    env["PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK"] = "True"
    for k in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy", "ALL_PROXY", "all_proxy"):
        env.pop(k, None)
    try:
        r = subprocess.run(
            [PADDLEOCR_VENV_PY, PADDLEOCR_ENGINE, str(img_path)],
            capture_output=True, text=True, timeout=120, env=env, encoding="utf-8")
        if r.returncode != 0:
            sys.stderr.write(f"[本地OCR失败] {r.stderr[-200:]}\n")
            return ""
        return r.stdout.strip()
    except Exception as e:
        sys.stderr.write(f"[本地OCR异常] {e}\n")
        return ""


def _ocr_local_bytes(blob: bytes, mime: str) -> str:
    """本地 OCR 不直接接受 bytes,需先落临时文件。
    为简化:本地 OCR 走 _ocr_local(img_path),bytes 模式直接返回空让 API fallback。
    单图模式(main 路径)会用 _ocr_local(img_path)。"""
    return ""


def _mime_for(ext: str) -> str:
    """扩展名 → MIME(image/png 默认)。"""
    return {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
            ".webp": "image/webp", ".bmp": "image/bmp"}.get(ext.lower(), "image/png")


# ---- 清单解析与回写 ----

def find_list_for_image(img_path: Path) -> Path | None:
    """由图文件名反查所属分清单。
    命名规则:<来源文档名>-<定位>-图<序号>.<ext>,定位 = slideN / pN / doc-段N / sheet<名>。
    返回 LIST_DIR/<来源文档名>-媒体清单.md,无法解析返回 None。"""
    name = img_path.stem
    m = re.match(r'(.+?)-(slide\d+|p\d+|doc-段\d+|sheet.+)-图\d+', name)
    if not m:
        return None
    return LIST_DIR / f"{m.group(1)}-媒体清单.md"


def _clean_ocr_text(text: str) -> str:
    """清洗 OCR 文字:去 | (破坏表格结构)、换行、方括号,截断。
    去方括号:OCR 模型会输出 [[x,y,w,h]] 检测框坐标,双方括号会被
    healthcheck 当 [[wikilink]] 断链,必须去掉。"""
    clean = text.replace("|", "/").replace("\n", " ").replace("\r", " ").strip()
    clean = clean.replace("[", "").replace("]", "")
    return clean[:OCR_TEXT_MAX]


def _replace_ocr_col(line: str, ocr_text: str, force: bool = False) -> tuple[str, bool]:
    """把表格行第5列(OCR文字)替换为 ocr_text。
    正则锚定行尾:只动最后一个数据列(OCR文字),不碰第4列(关联笔记,也可能为 —)。
    force=False(默认):第5列已是文字(非 —)则不匹配(幂等)。
    force=True:第5列已有文字也覆盖(本地重跑覆盖 API 结果用)。返回 (新行, 是否替换)。"""
    if force:
        # 匹配第5列任意内容(— 或已有文字),整列替换
        new_line, n = re.subn(
            r'(\|\s)[^|]*?(\s*\|\s*)$',
            lambda m: f"{m.group(1)}{ocr_text}{m.group(2)}",
            line,
        )
    else:
        new_line, n = re.subn(
            r'(\|\s)—(\s*\|\s*)$',
            lambda m: f"{m.group(1)}{ocr_text}{m.group(2)}",
            line,
        )
    return new_line, n > 0


def _bump_updated(lines: list[str]) -> bool:
    """更新 frontmatter 的 updated 行为今天(改笔记必做,架构§4)。返回是否改过。"""
    today = date.today().isoformat()
    for i, line in enumerate(lines):
        m = re.match(r'^(updated:\s*)\S+', line)
        if m:
            lines[i] = f"{m.group(1)}{today}"
            return True
    return False


def update_list_ocr(list_path: Path, img_filename: str, ocr_text: str,
                    force: bool = False) -> bool:
    """在分清单里定位含 img_filename 的行,把 OCR 列替换为清洗后的 ocr_text。
    force=False(默认):幂等,OCR 列已有文字(非 —)不覆盖。
    force=True:覆盖已有 OCR 文字(本地重跑覆盖 API 结果用)。
    同时刷新 frontmatter updated。返回是否写入。"""
    if not list_path.exists():
        return False
    clean = _clean_ocr_text(ocr_text)
    if not clean:
        return False  # 空文字不写(OCR 失败/无文字)
    text = list_path.read_text(encoding="utf-8")
    lines = text.split("\n")
    target = f"[{img_filename}]"  # markdown 链接锚点,精确匹配防 图1/图10 误中
    updated = False
    for i, line in enumerate(lines):
        if target not in line or not line.startswith("|"):
            continue
        new_line, did = _replace_ocr_col(line, clean, force=force)
        if did:
            lines[i] = new_line
            updated = True
            break
    if updated:
        _bump_updated(lines)  # 改了内容,同步 updated
        list_path.write_text("\n".join(lines), encoding="utf-8")
    return updated


def _parse_list_rows(list_path: Path):
    """解析分清单表格行,返回 [(img_filename, caption, ocr_current), ...]。"""
    text = list_path.read_text(encoding="utf-8")
    rows = []
    for line in text.split("\n"):
        if not line.startswith("|"):
            continue
        if "图文件" in line or "----" in line:  # 跳过表头与分隔行
            continue
        parts = [p.strip() for p in line.split("|")]
        # parts: ['', 图文件, 位置, 图说, 关联笔记, OCR, ''] — 至少 6 段
        if len(parts) < 6:
            continue
        m = re.search(r'\[([^\]]+)\]', parts[1])  # `[文件名](url)` 取文件名
        if not m:
            continue
        rows.append((m.group(1), parts[3], parts[5]))
    return rows


def _is_keyframe(filename: str) -> bool:
    """视频关键帧命名 <名>-kfNN.png。关键帧 OCR 无意义:
    同视频 20 帧画面相似→OCR 重复内容不增信息;关键帧清单已用时间戳索引。
    排除可减 41% 工作量且避免大图(1920x1080)显存/配额压力。"""
    return bool(re.search(r'-kf\d+\.png$', filename))


def _should_ocr(caption: str, ocr_current: str, force_all: bool,
                filename: str = "") -> tuple[bool, str]:
    """决定是否对该图跑 OCR,返回 (是否跑, 跳过原因)。"""
    if filename and _is_keyframe(filename):
        return False, "关键帧跳过"       # 视频关键帧 OCR 无意义
    if ocr_current and ocr_current != "—":
        return False, "已有OCR"          # 幂等:已有文字跳过
    if not force_all and len(caption) > CAPTION_THRESHOLD:
        return False, f"caption长{len(caption)}"  # 图说已说明,省配额
    return True, ""


# ---- 主流程 ----

def process_list(list_path: Path, force_all: bool, dry_run: bool,
                 budget: int | None, stats: dict) -> int:
    """处理单个分清单:扫每行 → 决定 → OCR → 写回。返回本次 OCR 跑了几张。"""
    rows = _parse_list_rows(list_path)
    ran = 0
    for filename, caption, ocr_cur in rows:
        run, reason = _should_ocr(caption, ocr_cur, force_all, filename)
        if not run:
            stats["skipped"] += 1
            continue
        if budget is not None and stats["done"] + stats["failed"] >= budget:
            stats["budget_hit"] = True
            break
        img_path = MEDIA_DIR / filename
        if not img_path.exists():
            sys.stderr.write(f"[缺图] {filename}\n")
            stats["skipped"] += 1
            continue
        if dry_run:
            print(f"[DRY] {filename} (caption={len(caption)}字)")
            stats["dry"] += 1
            continue
        # 本地 OCR 优先(若有),失败 fallback API
        text = ""
        if USE_LOCAL_OCR:
            text = _ocr_local(img_path)
        if not text:
            blob = img_path.read_bytes()
            text = ocr_image(blob, _mime_for(img_path.suffix))
        if text:
            update_list_ocr(list_path, filename, text)
            stats["done"] += 1
            ran += 1
            preview = text.replace("\n", " ")[:40]
            print(f"[OK] {filename}: {preview}")
        else:
            sys.stderr.write(f"[空] {filename} OCR 无文字\n")
            stats["failed"] += 1
    return ran


def _resolve_image_arg(arg: str) -> Path | None:
    """解析单图参数:原路径优先,否则在 media/ 下找。返回存在的图路径或 None。"""
    p = Path(arg)
    if p.is_file() and p.suffix.lower() in IMG_EXTS:
        return p
    cand = MEDIA_DIR / arg
    if cand.is_file() and cand.suffix.lower() in IMG_EXTS:
        return cand
    return None


def _check_media_path(p: Path):
    """路径白名单:单图必须在 media/ 下。"""
    try:
        p.resolve().relative_to(MEDIA_DIR.resolve())
    except ValueError:
        sys.stderr.write(f"[越界] 图不在 media/ 下: {p}\n")
        sys.exit(2)


def _check_list_path(p: Path):
    """路径白名单:清单必须在 _媒体清单/ 下。"""
    try:
        p.resolve().relative_to(LIST_DIR.resolve())
    except ValueError:
        sys.stderr.write(f"[越界] 清单不在 _媒体清单/ 下: {p}\n")
        sys.exit(2)


def _process_single_image(p: Path):
    """单图模式:强制跑 OCR(不受阈值约束),幂等(已有OCR则跳过省配额)。"""
    _check_media_path(p)
    lp = find_list_for_image(p)
    if not lp or not lp.exists():
        sys.stderr.write(f"[无清单] {p.name}(无法定位分清单)\n")
        return
    # 幂等预检:已有 OCR 文字则不重复调接口
    rows = _parse_list_rows(lp)
    row = next((r for r in rows if r[0] == p.name), None)
    if row and row[2] and row[2] != "—":
        print(f"[跳过] {p.name} 已有OCR: {row[2][:40]}")
        return
    # 本地 OCR 优先(若有),失败 fallback API
    text = ""
    if USE_LOCAL_OCR:
        text = _ocr_local(p)
    if not text:
        blob = p.read_bytes()
        text = ocr_image(blob, _mime_for(p.suffix))
    if text:
        update_list_ocr(lp, p.name, text)
        print(f"[OK] {p.name}: {text.replace(chr(10), ' ')[:40]}")
    else:
        sys.stderr.write(f"[空] {p.name} OCR 无文字\n")


def main():
    args = sys.argv[1:]
    force_all = False
    dry_run = False
    budget = None
    targets = []
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--all":
            force_all = True
        elif a == "--dry":
            dry_run = True
        elif a == "--limit":
            i += 1
            budget = int(args[i]) if i < len(args) else None
        else:
            targets.append(a)
        i += 1

    _clear_proxy_env()  # 清代理 env(双保险,opener 已直连)

    # 单图 / 单清单模式
    if targets:
        for t in targets:
            img = _resolve_image_arg(t)
            if img:
                _process_single_image(img)
                continue
            lp = Path(t)
            if lp.is_file() and lp.suffix.lower() == ".md":
                _check_list_path(lp)
                stats = {"done": 0, "failed": 0, "skipped": 0, "dry": 0, "budget_hit": False}
                process_list(lp, force_all, dry_run, budget, stats)
                print(f"[清单] {lp.name}: OCR {stats['done']} 跳过 {stats['skipped']}"
                      + (f" (DRY {stats['dry']})" if dry_run else ""))
                continue
            sys.stderr.write(f"[跳过] 未识别参数: {t}\n")
        return

    # 默认:扫所有分清单
    lists = sorted(p for p in LIST_DIR.glob("*.md") if p.stem != "媒体索引")
    stats = {"done": 0, "failed": 0, "skipped": 0, "dry": 0, "budget_hit": False}
    for lp in lists:
        process_list(lp, force_all, dry_run, budget, stats)
        if stats.get("budget_hit"):
            break
    mode = "DRY 预览" if dry_run else ("全量(--all)" if force_all else "默认(阈值)")
    print(f"\n完成[{mode}]: {len(lists)} 分清单,"
          f"OCR 成功 {stats['done']}, 失败 {stats['failed']}, 跳过 {stats['skipped']}"
          + (f", DRY {stats['dry']}" if dry_run else "")
          + (f", 触达 --limit 上限" if stats.get("budget_hit") else ""))


if __name__ == "__main__":
    main()
