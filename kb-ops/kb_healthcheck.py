# -*- coding: utf-8 -*-
# 知识库健康检查:断链 / frontmatter / Dataview 路径 / svn:// 文件存在性 / 孤岛(无入链·无出链)
# 通用化版本:路径走环境变量,豁免目录可外部配置。
# 用法:
#   py kb_healthcheck.py                          使用 VAULT_ROOT / CODE_ROOT 环境变量
#   py kb_healthcheck.py --vault /path/to/vault   命令行覆盖
#   py kb_healthcheck.py --code-root /path/to/code
#   py kb_healthcheck.py --exempt-config exempt_dirs.json   额外豁免目录(相对 vault,JSON 数组)
import os, re, sys, json, argparse
from pathlib import Path
from collections import defaultdict

sys.stdout.reconfigure(encoding='utf-8')

# ---- 路径解析(环境变量 / 命令行参数)----

_ap = argparse.ArgumentParser(description="知识库健康检查")
_ap.add_argument("--vault", default=os.environ.get("VAULT_ROOT", "."),
                 help="vault 根目录(默认读 VAULT_ROOT 环境变量,未设则当前目录)")
_ap.add_argument("--code-root", default=os.environ.get("CODE_ROOT", ""),
                 help="代码根目录(默认读 CODE_ROOT 环境变量;空则跳过 svn:// 文件存在性检查)")
_ap.add_argument("--exempt-config", default=None,
                 help="可选 JSON 文件,内容为额外豁免目录数组(相对 vault 路径,如 [\"50-附件/原始记录归档\"])")
_args = _ap.parse_args()

VAULT = Path(_args.vault).resolve()
SVN_ROOT = Path(_args.code_root).resolve() if _args.code_root else None

# 额外豁免目录(来自 --exempt-config,公司特定 HR / 团队管理归档等)
extra_exempt: list[str] = []
if _args.exempt_config:
    cfg = Path(_args.exempt_config)
    if cfg.exists():
        try:
            extra_exempt = json.loads(cfg.read_text(encoding="utf-8"))
        except Exception as e:
            sys.stderr.write(f"[告警] exempt-config 解析失败,忽略: {e}\n")

md_files = []
name_only = []   # 仅作 wikilink 合法目标存在性,不受 frontmatter/孤岛/出链 检查(原始归档类)
for f in VAULT.rglob("*.md"):
    rel = f.relative_to(VAULT)
    parts = rel.parts
    if parts and parts[0].startswith('.'):
        continue
    if parts and parts[0] == "60-模板":
        continue
    if parts and parts[0] == "00-收件箱":
        continue   # 收件箱是原始资料暂存区(含 _已消化/),豁免 frontmatter/孤岛/链接检查;资料编译为笔记移入 10-笔记/ 后才受检
    if parts and parts[0] == "workspace":
        continue   # 工作区:流水线临时产物(Issue 清单等),非知识层,豁免 frontmatter/孤岛/链接检查
    if parts and parts[0] == "docs":
        continue   # 工作产物区(plans/specs 草稿),非 vault 知识层,豁免 frontmatter/孤岛/链接检查
    # 通用豁免目录:来自 --exempt-config 的相对路径(如 "50-附件/原始记录归档")
    # 命中则加入 name_only(作合法 wikilink 目标,但跳过结构检查)
    rel_posix = rel.as_posix()
    matched_exempt = False
    for ex in extra_exempt:
        if rel_posix == ex or rel_posix.startswith(ex.rstrip("/") + "/"):
            name_only.append(f)
            matched_exempt = True
            break
    if matched_exempt:
        continue
    if f.name == "README.md":
        continue
    if f.name == "CLAUDE.md":
        continue
    if f.name == "index.md":
        continue   # 发布站点首页(Quartz 门户),含 folder/tag listing 等 Quartz 专用链接,本地不解析,豁免
    md_files.append(f)

all_names = defaultdict(list)
for f in md_files + name_only:
    all_names[f.stem].append(f)

problems = []
WIKI = re.compile(r'\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]')


def read(p):
    try:
        return p.read_text(encoding='utf-8'), None
    except Exception as e:
        return None, str(e)


def resolve_md(target):
    target = target.strip()
    if re.search(r'\.[a-zA-Z0-9]{1,5}$', target):
        return True
    if (VAULT / (target + ".md")).exists():
        return True
    stem = target.split('/')[-1]
    return stem in all_names


def scan_lines(text, pattern):
    """扫描匹配,跳过代码围栏(```/````)和 ` 行内代码 内的教学示例(Obsidian 不解析)"""
    out = []
    fence_re = re.compile(r'^\s*(`{3,})')
    in_fence = 0
    for i, line in enumerate(text.splitlines(), 1):
        m = fence_re.match(line)
        if m:
            n = len(m.group(1))
            if in_fence == 0:
                in_fence = n
            elif in_fence == n:
                in_fence = 0
            continue
        if in_fence:
            continue
        cleaned = re.sub(r'`[^`]*`', '', line)
        for mm in pattern.finditer(cleaned):
            out.append((i, mm))
    return out


# 1. wikilink 断链
for f in md_files:
    rel = f.relative_to(VAULT).as_posix()
    text, err = read(f)
    if err:
        problems.append(("读取失败", rel, err)); continue
    for i, m in scan_lines(text, WIKI):
        t = m.group(1).strip()
        if not t:
            continue
        if not resolve_md(t):
            problems.append(("断链", f"{rel}:{i}", f"[[{t}]]"))

# 2. frontmatter 必填字段
REQ = ["type", "status", "created", "updated"]
for f in md_files:
    rel = f.relative_to(VAULT).as_posix()
    text, _ = read(f)
    if text is None:
        continue
    if not text.startswith("---"):
        problems.append(("无frontmatter", rel, "开头非 ---")); continue
    end = text.find("\n---", 3)
    if end < 0:
        continue
    fm = text[3:end]
    for k in REQ:
        if not re.search(rf'^{k}\s*:', fm, re.M):
            problems.append(("frontmatter缺字段", rel, k))

# 3. Dataview FROM 路径
DV = re.compile(r'```dataview\s*\n(.*?)```', re.S)
for f in md_files:
    rel = f.relative_to(VAULT).as_posix()
    text, _ = read(f)
    if text is None:
        continue
    for m in DV.finditer(text):
        q = m.group(1)
        for fm2 in re.finditer(r'FROM\s+"([^"]+)"', q):
            p = fm2.group(1)
            if not (VAULT / p).exists():
                problems.append(("Dataview路径不存在", rel, f'FROM "{p}"'))

# 4. svn:// 指向文件存在性(需要 --code-root,空则跳过)
SVNP = re.compile(r'svn://([^\s)"\]]+)')
if SVN_ROOT is not None:
    for f in md_files:
        rel = f.relative_to(VAULT).as_posix()
        text, _ = read(f)
        if text is None:
            continue
        for i, m in scan_lines(text, SVNP):
            rp = m.group(1)
            if not (SVN_ROOT / rp).exists():
                problems.append(("svn链接文件不存在", rel, f'svn://{rp}'))

# 5. 孤岛 / 无入链 / 无出链(架构 §8 出链≥1+可达入链;§9 要么有入链要么 archive)
outlinks = {}     # rel -> set(出链目标 stem)
statuses = {}     # rel -> frontmatter status
inlinked = set()  # 被任何出链指向过的 stem 全集(据此判定可达入链)


def _stem_of(target):
    """wikilink target -> 目标文件 stem(取最后一段,兼容 / 与 \\ 分隔)"""
    return target.strip().split('/')[-1].split('\\')[-1]


for f in md_files:
    rel = f.relative_to(VAULT).as_posix()
    text, _ = read(f)
    if text is None:
        continue
    stems = set()
    for _i, m in scan_lines(text, WIKI):
        t = m.group(1).strip()
        if t:
            s = _stem_of(t)
            stems.add(s)
            inlinked.add(s)
    outlinks[rel] = stems
    st = ""
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end > 0:
            mm = re.search(r'^status\s*:\s*(\S+)', text[3:end], re.M)
            if mm:
                st = mm.group(1).strip()
    statuses[rel] = st

for f in md_files:
    rel = f.relative_to(VAULT).as_posix()
    parts = f.relative_to(VAULT).parts
    is_hub = bool(parts) and parts[0] == "_枢纽"   # 导航中枢,豁免入链/出链要求
    is_archive = statuses.get(rel) == "archive"     # §9 允许 archive 无入链
    has_out = len(outlinks.get(rel, ())) > 0
    has_in = f.stem in inlinked
    if not has_out and not has_in:
        problems.append(("孤岛(无任何链接)", rel, "架构§9:review 补链接 or 归档"))
    elif not has_in and not is_hub and not is_archive:
        problems.append(("无入链", rel, "架构§9:要么有入链,要么 status:archive"))
    elif not has_out and not is_hub:
        problems.append(("无出链", rel, "架构§8:新笔记须 ≥1 出链"))

# 6. 媒体双源对账(图文件 ↔ 笔记嵌入 ↔ 媒体清单)
MEDIA_DIR = VAULT / "50-附件" / "media"
LIST_DIR = MEDIA_DIR / "_媒体清单"
EMBED = re.compile(r'!\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]')
IMG_EXTS_CHK = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".svg")

# 6a. 全量图文件(media/ 下,排除 _媒体清单 子目录)
media_files = {}  # stem -> path
if MEDIA_DIR.exists():
    for p in MEDIA_DIR.rglob("*"):
        if p.is_file() and "_媒体清单" in p.parts:
            continue
        if p.suffix.lower() in IMG_EXTS_CHK:
            media_files[p.stem] = p

# 6b. 笔记中的图片嵌入 ![[图]]
embedded_stems = set()
for f in md_files:
    rel = f.relative_to(VAULT).as_posix()
    text, _ = read(f)
    if text is None:
        continue
    for _i, m in scan_lines(text, EMBED):
        t = m.group(1).strip()
        if not t:
            continue
        stem = t.split('/')[-1].split('\\')[-1]
        # 只纳入图片嵌入:带图片扩展名,或 stem 在 media_files(省略扩展名的图引用)
        # 排除 docx/pdf 等非图片 transclusion
        # 注意 IMG_EXTS_CHK 元素带前导点(".png"),用 endswith 比对扩展名
        has_img_ext = stem.lower().endswith(IMG_EXTS_CHK)
        bare_stem = stem.rsplit('.', 1)[0] if '.' in stem else stem
        if has_img_ext or bare_stem in media_files:
            embedded_stems.add(bare_stem)

# 6c. 媒体清单条目(扫 _媒体清单/*.md 里的 `图文件` 列引用)
list_entries = set()  # stem
if LIST_DIR.exists():
    for lf in LIST_DIR.glob("*.md"):
        if lf.name == "媒体索引.md":
            continue
        lt, _ = read(lf)
        if lt is None:
            continue
        # 清单「图文件」列格式固定为 `[文件名.ext](路径)`(markdown 链接裹反引号)。
        # 字符类 [^\[\]] 允许文件名含空格/中文/&/、/（）等任意字符,只排除方括号;
        # 锚 `\]\(` 确保捕获到 `.扩展名` 后紧跟 `](` 的完整文件名(旧版 `[\w.\-]+`
        # 太窄,在 &///、 等字符处截断 stem,导致「未索引图」+「清单幽灵」双误报)。
        for mm in re.finditer(r'\[([^\[\]]+?\.(?:png|jpg|jpeg|gif|webp|bmp|svg))\]\(', lt, re.UNICODE):
            name = mm.group(1).split('/')[-1]
            list_entries.add(name.rsplit('.', 1)[0])

# 6d. 对账
for stem, p in media_files.items():
    if stem not in embedded_stems:
        problems.append(("媒体-未解读图", str(p.relative_to(VAULT)), "无笔记嵌入,建议补解读或在相关笔记 ![[嵌入]]"))
    if stem not in list_entries:
        problems.append(("媒体-未索引图", str(p.relative_to(VAULT)), "不在任何媒体清单,建议重跑 kb_extract_media"))

for stem in embedded_stems:
    if stem not in media_files:
        problems.append(("媒体-断链嵌入", f"嵌入引用 {stem}", "media/ 下无此图,图丢失/被移走/改名"))

for stem in list_entries:
    if stem not in media_files:
        problems.append(("媒体-清单幽灵", f"清单条目 {stem}", "media/ 下无此图,清单需清理"))

print(f"扫描 {len(md_files)} 个 .md(vault={VAULT}"
      + (f", code_root={SVN_ROOT}" if SVN_ROOT else ", svn:// 检查跳过(未设 CODE_ROOT)")
      + ")\n")
if not problems:
    print("ALL_OK 全部通过,无结构性问题。")
else:
    by = defaultdict(list)
    for c, l, d in problems:
        by[c].append((l, d))
    for c, items in by.items():
        print(f"\n[{c}] x{len(items)}")
        for l, d in items:
            print(f"  {l}  ->  {d}")
