# -*- coding: utf-8 -*-
"""视频关键帧提取:用 ffmpeg 抽 I 帧,存 50-附件/media/,进关键帧清单。
用法:
  py kb_extract_keyframes.py <视频文件>
  py kb_extract_keyframes.py <目录>
  py kb_extract_keyframes.py --all        扫 50-附件/ 下所有 mp4/avi/mov/mkv/wmv/flv
  py kb_extract_keyframes.py --vault /path   指定 vault 根目录
依赖:imageio-ffmpeg(自带 ffmpeg 二进制,零系统依赖)。
路径白名单:输入须在 <vault-root>/50-附件/ 下,越界 exit 2。
命名:<视频stem>-kf<序号>.png,序号从 01 起;MAX_FRAMES=20 限制 + sha256 去重。
时间戳:用 ffmpeg showinfo 滤镜从 stderr 解析每帧 pts_time(无需 ffprobe)。"""
import os, sys, re, subprocess, hashlib, argparse
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

_ap = argparse.ArgumentParser(description="视频关键帧提取")
_ap.add_argument("--vault", default=os.environ.get("VAULT_ROOT", "."),
                 help="vault 根目录(默认读 VAULT_ROOT 环境变量)")
_ap.add_argument("target", nargs="?", default=None,
                 help="视频文件 / 目录 / --all")
_args = _ap.parse_args()

VAULT = Path(_args.vault).resolve()
MEDIA_DIR = VAULT / "50-附件" / "media"
LIST_DIR = MEDIA_DIR / "_媒体清单"
ALLOWED_ROOT = VAULT / "50-附件"
VIDEO_EXTS = (".mp4", ".avi", ".mov", ".mkv", ".wmv", ".flv")
MAX_FRAMES = 20  # 单视频最多抽这么多关键帧(长视频均匀采样,非截断前 N)

# showinfo 输出行形如:
# [Parsed_showinfo_0 @ 0x...] n:   0 pts:       0 pts_time:0
# [Parsed_showinfo_0 @ 0x...] n:   1 pts:  512000 pts_time:5.33333
# 只取被 select 选中的 I 帧(showinfo 串在 select 之后,故一一对应输出 png)
SHOWINFO_RE = re.compile(r'pts_time:(\d+(?:\.\d+)?)')


def get_ffmpeg():
    """返回 imageio-ffmpeg 自带的 ffmpeg 二进制路径。"""
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def _check_path(p: Path):
    """防御性设计:输入路径须在 50-附件/ 下。"""
    p = p.resolve()
    if not (p == ALLOWED_ROOT or ALLOWED_ROOT in p.parents):
        sys.stderr.write(f"[越界] 路径不在 50-附件/ 下: {p}\n")
        sys.exit(2)


def _probe_duration(ff: str, video: Path) -> float:
    """用 ffmpeg -i 探测视频时长(秒);失败返回 0。仅用于报告,不参与抽帧。"""
    r = subprocess.run([ff, "-i", str(video)], capture_output=True, timeout=60)
    # ffmpeg 在 stderr 打印 "Duration: 00:00:12.34, ..."
    stderr_text = r.stderr.decode("utf-8", errors="replace")
    m = re.search(r'Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)', stderr_text)
    if not m:
        return 0.0
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))


def _sample_indices(n: int, cap: int) -> list[int]:
    """从 n 个关键帧中均匀取 <=cap 个的索引(含首末);n<=cap 时全取。"""
    if n <= cap:
        return list(range(n))
    # 含首末的均匀采样:在 [0, n-1] 上取 cap 个点
    return sorted(set(round(i * (n - 1) / (cap - 1)) for i in range(cap)))


def extract_keyframes(video: Path) -> tuple[list[Path], list[float]]:
    """抽关键帧(I 帧),返回(生成的 png 路径列表, 对应时间戳秒列表)。
    流程:① 删旧的 {stem}-kf*.png(幂等) ② ffmpeg select+showinfo 抽 I 帧
    ③ 解析 showinfo stderr 取 pts_time ④ sha256 去重 ⑤ MAX_FRAMES 均匀采样。"""
    ff = get_ffmpeg()
    stem = video.stem.replace(" ", "")
    out_pattern = str(MEDIA_DIR / f"{stem}-kf%02d.png")

    # ① 幂等:先删旧关键帧(关键帧集合可能随策略变,不保留陈旧)
    for old in MEDIA_DIR.glob(f"{stem}-kf*.png"):
        old.unlink()

    # ② 抽 I 帧:select 选中 I 帧,showinfo 把每帧 pts_time 打到 stderr,
    #    -vsync vfr 让每个 select 选中的帧各输出一张 png(不丢帧不复制帧)。
    #    select 表达式在 subprocess 列表参数里无需 shell 转义,直接写 eq(pict_type,I)。
    cmd = [
        ff, "-i", str(video),
        "-vf", "select=eq(pict_type\\,I),showinfo",
        "-vsync", "vfr",
        "-fps_mode", "vfr",
        out_pattern, "-y",
    ]
    try:
        # 不用 text=True:Windows 上 subprocess 默认用 GBK 解码,ffmpeg stderr 含
        # 非 ASCII 字节会 UnicodeDecodeError 导致 stderr 为 None。手动按 utf-8 解码,
        # errors='replace' 容错(showinfo 的 pts_time 是 ASCII 数字,不受影响)。
        r = subprocess.run(cmd, capture_output=True, timeout=300)
    except subprocess.TimeoutExpired:
        sys.stderr.write(f"[超时] {video.name} 抽帧超过 300s,跳过\n")
        return [], []
    stderr_text = r.stderr.decode("utf-8", errors="replace")

    # ③ 解析 showinfo:每行 pts_time 对应一张输出的 png(顺序一致)
    timestamps_all = [float(m.group(1)) for m in SHOWINFO_RE.finditer(stderr_text)]

    # 收集生成的文件(按 %02d 序号自然排序:kf01,kf02,...)
    frames_all = sorted(MEDIA_DIR.glob(f"{stem}-kf*.png"),
                        key=lambda p: int(re.search(r'-kf(\d+)', p.name).group(1)))

    # 容错:showinfo 行数与 png 数应一致;不一致时按 png 数为准,缺时间戳补 0
    if len(timestamps_all) != len(frames_all):
        sys.stderr.write(
            f"[告警] {video.name}: showinfo 行数({len(timestamps_all)}) "
            f"!= png 数({len(frames_all)}),时间戳以 png 为准对齐\n")
        if len(timestamps_all) < len(frames_all):
            timestamps_all += [0.0] * (len(frames_all) - len(timestamps_all))
        else:
            timestamps_all = timestamps_all[:len(frames_all)]

    # ④ sha256 去重:完全相同的帧删除(视频开头/结尾可能有重复 I 帧)
    seen = set()
    pairs = []  # (path, ts)
    for f, ts in zip(frames_all, timestamps_all):
        h = hashlib.sha256(f.read_bytes()).hexdigest()
        if h in seen:
            f.unlink()
            continue
        seen.add(h)
        pairs.append((f, ts))

    # ⑤ MAX_FRAMES 限制:超量时均匀采样(含首末),删除未选中的
    if len(pairs) > MAX_FRAMES:
        keep = set(_sample_indices(len(pairs), MAX_FRAMES))
        kept = []
        for i, (f, ts) in enumerate(pairs):
            if i in keep:
                kept.append((f, ts))
            else:
                f.unlink()
        pairs = kept

    # 采样后序号可能不连续(如 kf01,kf03,kf07...),重新编号为连续 kf01..kfNN
    # 这样清单引用与文件名对齐,也避免 healthcheck 看到跳号
    renamed = []
    for i, (f, ts) in enumerate(pairs, 1):
        new_name = MEDIA_DIR / f"{stem}-kf{i:02d}.png"
        if f != new_name:
            f.rename(new_name)
        renamed.append((new_name, ts))

    return [p for p, _ in renamed], [t for _, t in renamed]


def write_keyframe_list(video: Path, frames: list[Path], timestamps: list[float], duration: float):
    """写关键帧清单到 _媒体清单/<视频stem>-关键帧清单.md。
    仿分媒体清单 frontmatter + 表格(关键帧|时间点|关联笔记) + 关联段(出链 [[媒体索引]])。"""
    LIST_DIR.mkdir(parents=True, exist_ok=True)
    stem = video.stem.replace(" ", "")
    list_path = LIST_DIR / f"{stem}-关键帧清单.md"
    rel_media = "50-附件/media"

    src_rel = video.relative_to(VAULT).as_posix() if video.is_relative_to(VAULT) else str(video)
    dur_str = f"{duration:.1f}s" if duration > 0 else "未知"
    n = len(frames)

    fm = (
        "---\n"
        "created: 2026-06-28\nupdated: 2026-06-28\n"
        "tags: [媒体清单, 关键帧, 媒体索引]\ntype: reference\nstatus: reference\n"
        f"source: {src_rel}\n"
        "---\n\n"
    )
    body = f"# {stem} — 关键帧清单\n\n"
    body += (
        f"> 来源视频:`{video.name}`(时长 {dur_str})。"
        f"抽取 I 帧 {n} 张(去重 + 上限 {MAX_FRAMES}),存 `50-附件/media/`,"
        f"嵌入用 `![[{stem}-kfNN.png]]`。\n\n"
    )
    body += "| 关键帧 | 时间点 | 关联笔记 | OCR文字(可选) |\n"
    body += "|--------|--------|----------|----------------|\n"
    rows = []
    for f, ts in zip(frames, timestamps):
        # 时间点格式:秒数 + mm:ss 双形式,便于定位
        mm = int(ts) // 60
        ss = ts - mm * 60
        tp = f"{ts:.2f}s ({mm:02d}:{ss:05.2f})"
        rows.append(f"| `[{f.name}]({rel_media}/{f.name})` | {tp} | — | — |")
    body += "\n".join(rows) if rows else "| — | — | (无关键帧提取) | — | — |"
    body += "\n\n## 关联\n\n- [[媒体索引]] — 全局媒体索引\n"
    list_path.write_text(fm + body, encoding="utf-8")
    return list_path


def process_one(video: Path) -> tuple[int, Path | None, str]:
    """处理单个视频:抽帧 + 写清单。返回(帧数, 清单路径, 状态描述)。"""
    try:
        frames, timestamps = extract_keyframes(video)
    except Exception as e:
        return 0, None, f"失败: {e}"
    if not frames:
        # 仍写一份空清单(记录该视频已处理但无 I 帧,如纯音频伪装/损坏)
        lp = write_keyframe_list(video, [], [], 0.0)
        return 0, lp, "无关键帧"
    duration = _probe_duration(get_ffmpeg(), video)
    lp = write_keyframe_list(video, frames, timestamps, duration)
    return len(frames), lp, "OK"


def main():
    if _args.target is None:
        sys.stderr.write("用法: kb_extract_keyframes.py <视频|目录|--all>\n")
        sys.exit(2)
    arg = _args.target

    targets: list[Path] = []
    if arg == "--all":
        for p in ALLOWED_ROOT.rglob("*"):
            if p.is_file() and p.suffix.lower() in VIDEO_EXTS:
                # 跳过已生成的关键帧 png(不是视频,但防御性排除 media/ 下的非视频)
                targets.append(p)
    else:
        p = Path(arg)
        _check_path(p)
        if p.is_dir():
            for q in p.rglob("*"):
                if q.is_file() and q.suffix.lower() in VIDEO_EXTS:
                    targets.append(q)
        else:
            if p.suffix.lower() not in VIDEO_EXTS:
                sys.stderr.write(f"[跳过] 非视频文件: {p.name} (支持 {VIDEO_EXTS})\n")
                sys.exit(2)
            targets.append(p)

    targets.sort(key=lambda x: x.stat().st_size)  # 小的先跑,便于早发现问题
    total = 0
    for t in targets:
        n, lp, status = process_one(t)
        total += n
        lp_name = lp.name if lp else "—"
        print(f"[{status}] {t.name} -> {n} 关键帧  清单={lp_name}")
    # 刷新全局媒体索引:让媒体索引.md 的「分媒体清单」段 glob 出新关键帧清单,
    # 给它们提供入链(否则 healthcheck 报「无入链」孤岛)。复用 kb_extract_media 的刷新逻辑。
    try:
        sys.path.insert(0, str(Path(__file__).parent))
        from kb_extract_media import _refresh_global_index
        _refresh_global_index()
    except Exception as e:
        sys.stderr.write(f"[告警] 媒体索引刷新失败(不影响关键帧产物): {e}\n")
    print(f"\n完成: {len(targets)} 个视频, {total} 关键帧。")


if __name__ == "__main__":
    main()
