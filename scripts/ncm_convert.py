#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""批量把网易云 .ncm 解密转换成标准 mp3。

用法：
  python ncm_convert.py <源文件或目录> [-o 输出目录] [-r] [--remove]
  python ncm_convert.py F:/Music/CloudMusic -o F:/Music/CloudMusic_MP3 -r

说明：
  - 依赖同 skill 的 bin/ncmdump.exe（taurusxin/ncmdump，Windows amd64）。
  - 默认输出到源目录的平行目录（源目录名 + _MP3），不污染原目录。
  - 默认保留原 .ncm；--remove 才删除（慎用）。
  - 解密结果若非 mp3（如 flac），自动用 ffmpeg 转码为 320k mp3。
  - 逐条校验输出可解码，最后打印成功/失败统计。
"""
import argparse
import os
import re
import subprocess
import sys

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NCMDUMP = os.path.join(SKILL_DIR, "bin", "ncmdump.exe")


def to_win(p):
    """Git Bash 的 /f/ 路径转成 Windows 的 F:/ 路径（ncmdump 只认后者）。"""
    m = re.match(r"^/([a-zA-Z])/(.*)$", p)
    if m:
        return m.group(1).upper() + ":/" + m.group(2)
    return p


def find_ncm(src, recursive):
    out = []
    if os.path.isfile(src):
        if src.lower().endswith(".ncm"):
            out.append(src)
        return out
    if recursive:
        for dp, _, fns in os.walk(src):
            for fn in fns:
                if fn.lower().endswith(".ncm"):
                    out.append(os.path.join(dp, fn))
    else:
        for fn in os.listdir(src):
            if fn.lower().endswith(".ncm"):
                out.append(os.path.join(src, fn))
    return sorted(out)


def probe(path):
    """返回 (codec, duration) 或 None。"""
    try:
        r = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries",
             "format=duration:stream=codec_name",
             "-of", "default=noprint_wrappers=1", path],
            capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode != 0:
            return None
        codec, dur = None, None
        for line in r.stdout.splitlines():
            if line.startswith("codec_name="):
                codec = codec or line.split("=", 1)[1]
            elif line.startswith("duration="):
                dur = float(line.split("=", 1)[1])
        return (codec, dur)
    except Exception:
        return None


def to_mp3(src, dst):
    """把非 mp3 文件用 ffmpeg 转成 320k mp3；返回最终路径。"""
    if src.lower().endswith(".mp3"):
        return src
    mp3 = os.path.splitext(src)[0] + ".mp3"
    r = subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", src, "-c:a", "libmp3lame",
         "-b:a", "320k", "-map_metadata", "0", "-id3v2_version", "3", mp3],
        capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode == 0 and os.path.exists(mp3):
        if os.path.abspath(src) != os.path.abspath(mp3):
            os.remove(src)
        return mp3
    return src  # 转码失败就保留原格式


def main():
    ap = argparse.ArgumentParser(description="网易云 .ncm 批量转 mp3")
    ap.add_argument("source", help=".ncm 文件或目录")
    ap.add_argument("-o", "--output", help="输出目录（默认源目录的平行 _MP3 目录）")
    ap.add_argument("-r", "--recursive", action="store_true", help="递归子目录")
    ap.add_argument("--remove", action="store_true", help="转换成功后删除原 .ncm（默认保留）")
    ap.add_argument("--no-flac-convert", action="store_true",
                    help="不把非 mp3（flac 等）转码为 mp3")
    args = ap.parse_args()

    if not os.path.exists(NCMDUMP):
        sys.exit("未找到 ncmdump.exe: " + NCMDUMP)

    src = os.path.abspath(args.source)
    if os.path.isfile(src):
        outdir = args.output or os.path.dirname(src)
    else:
        outdir = args.output or src.rstrip("/\\") + "_MP3"
    outdir = os.path.abspath(outdir)
    os.makedirs(outdir, exist_ok=True)

    files = find_ncm(src, args.recursive)
    print("源文件: %d 个" % len(files))
    print("输出目录: %s" % outdir)
    if not files:
        return

    ok, fail = 0, 0
    skipped = []
    # 分批调用（Windows 命令行长度限制）
    BATCH = 40
    for i in range(0, len(files), BATCH):
        batch = files[i:i + BATCH]
        win_args = [to_win(p) for p in batch]
        cmd = [NCMDUMP] + win_args + ["-o", to_win(outdir)]
        try:
            subprocess.run(cmd, capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        except Exception as e:
            print("批次调用失败: %s" % e)
        # 逐个校验对应的输出文件
        for f in batch:
            stem = os.path.splitext(os.path.basename(f))[0]
            produced = os.path.join(outdir, stem + ".mp3")
            if not os.path.exists(produced):
                # ncmdump 可能产出 flac/m4a
                for ext in (".flac", ".m4a", ".wav"):
                    p = os.path.join(outdir, stem + ext)
                    if os.path.exists(p):
                        produced = p
                        break
            info = probe(produced) if os.path.exists(produced) else None
            if not info:
                fail += 1
                print("  [失败] %s" % os.path.basename(f))
                continue
            if not args.no_flac_convert and not produced.lower().endswith(".mp3"):
                produced = to_mp3(produced)
            ok += 1
            if args.remove:
                try:
                    os.remove(f)
                except Exception:
                    pass

    print("\n完成: 成功 %d, 失败 %d" % (ok, fail))


if __name__ == "__main__":
    main()
