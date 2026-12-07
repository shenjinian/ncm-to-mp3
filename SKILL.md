---
name: ncm-to-mp3
description: 把网易云音乐下载的加密 .ncm 文件批量解密转换成标准 mp3（保留 320kbps 音质与专辑封面），供剪辑软件、播放器或其他工具直接使用。当用户提到「ncm 转 mp3」「网易云音乐格式转换」「网易云下载的歌曲怎么解密/用不了」「批量转换 .ncm」「音乐加密格式打不开」等需求时使用。自带 Windows 版 ncmdump.exe 工具，无需联网或安装 Python 加密库。
---

# 网易云 NCM 转 MP3

## 概述

网易云音乐 VIP/下载的歌曲是 `.ncm` 加密格式（文件头 `CTENFDAM`），剪辑软件、Audition、普通播放器都无法直接读取。本 skill 用官方编译的 `ncmdump` 工具把它无损解密成标准 mp3（加密算法本身不改音频数据，仅还原封装），转换后可正常解码、保留原 320kbps 码率与内嵌封面。

## 快速使用

调用自带脚本，指定单个文件或目录：

```bash
# 单个文件
python "C:/Users/shen/.workbuddy/skills/ncm-to-mp3/scripts/ncm_convert.py" "F:/Music/CloudMusic/Coldplay - Yellow.ncm"

# 整个目录批量递归转换（输出到平行目录 F:/Music/CloudMusic_MP3，不污染原目录）
python "C:/Users/shen/.workbuddy/skills/ncm-to-mp3/scripts/ncm_convert.py" "F:/Music/CloudMusic" -r

# 指定输出目录
python ".../ncm_convert.py" "F:/Music/CloudMusic" -r -o "F:/我的MP3"
```

参数：
- `-o/--output`：输出目录。默认单文件输出到同目录、目录输出到「源目录_MP3」平行目录。
- `-r/--recursive`：递归子目录。
- `--remove`：转换成功后删除原 `.ncm`（**默认保留，删除前务必与用户确认**）。
- `--no-flac-convert`：默认会把解密出的非 mp3（flac/m4a）用 ffmpeg 转成 320k mp3；加此参数则保留原格式。

脚本会自动逐条用 ffprobe 校验输出可解码，末尾打印「成功/失败」统计。

## 直接调用工具（高级）

`bin/ncmdump.exe`（taurusxin/ncmdump v1.5.1, Windows amd64）用法：

```
ncmdump <文件...> [-o 输出目录]
ncmdump -d <目录> [-r] [-o 输出目录] [-m]
```

- `-d` 处理整个目录，`-r` 递归，`-o` 输出目录（默认是原文件所在目录），`-m` 转后删除原文件（慎用）。
- Git Bash 里路径要用 Windows 风格 `F:/...`，不要用 `/f/...`（exe 不认）。脚本已用 `to_win()` 自动转换。

## 关键经验 / 避坑

1. **不要自己用 openssl / Python 实现 AES 解密**。NCM 用 AES-128-ECB + 自定义 key box + RC4-like 异或表。本机 pip 装不上 pycryptodome/cryptography（源里没有），openssl 3.5.7 解 meta 正常但解 keydata 得到乱码（tiny-AES 与 openssl 实现细节不一致）。反复调试浪费大量时间。**唯一可靠方案：直接用官方编译版 ncmdump.exe**（已打包在本 skill 的 `bin/`）。
2. 老版核心 key `e82ckenh8dichen8` 已失效；新版是 `hzHRAmsm5kInbaxW`（keydata XOR 0x64 后 AES-ECB 解密）。meta 用 `#14ljk_!\]&0U<'(`，XOR 0x63。
3. ncmdump 输出若带内嵌封面，`ffprobe` 会显示两个 stream（mp3 + mjpeg），这是正常的，时长以 format 的 duration 为准。
4. 解密本身不损失音质；只有 flac→mp3 转码那一步有损（已用 320k 尽量降低损失）。
5. 若工具丢失，可从 GitHub release 重新下载：`https://ghproxy.net/https://github.com/taurusxin/ncmdump/releases/download/1.5.1/ncmdump-1.5.1-windows-amd64.zip`（ghproxy.net 代理可用）。

## 文件结构

- `scripts/ncm_convert.py`：批量转换主脚本（分批调用、逐条校验、可选转码/删除原文件）。
- `bin/ncmdump.exe`：官方解密工具（自包含，无需联网）。
