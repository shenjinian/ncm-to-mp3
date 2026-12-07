# ncm-to-mp3

把网易云音乐下载的加密 `.ncm` 文件批量无损转换成标准 mp3 的 WorkBuddy Skill。

网易云 VIP/下载的歌曲使用 `.ncm` 加密封装（文件头 `CTENFDAM`），剪辑软件、普通播放器无法直接读取。本工具用官方编译的 `ncmdump` 还原封装，**不改变音频数据**，保留原码率（常见 320kbps）与内嵌专辑封面。

## 功能

- 单个文件或整个目录批量转换，支持递归子目录
- 自动用 ffprobe 逐条校验输出可解码，末尾汇总成功/失败
- 解密结果若非 mp3（如 flac），自动用 ffmpeg 转码为 320k mp3
- 默认保留原始 `.ncm`，可选 `--remove` 转换后删除
- 自带 Windows 版 `ncmdump.exe`，无需联网、无需安装 Python 加密库

## 用法

```bash
# 单个文件
python scripts/ncm_convert.py "F:/Music/CloudMusic/Coldplay - Yellow.ncm"

# 目录批量递归（输出到平行目录，不污染原目录）
python scripts/ncm_convert.py "F:/Music/CloudMusic" -r

# 指定输出目录
python scripts/ncm_convert.py "F:/Music/CloudMusic" -r -o "F:/我的MP3"

# 转换后删除原文件（默认保留，慎用）
python scripts/ncm_convert.py "F:/Music/CloudMusic" -r --remove
```

依赖：Python 3、`ffmpeg` / `ffprobe`（在 PATH 中）。转换工具 `bin/ncmdump.exe` 已随仓库附带，仅支持 Windows。

## 安装为 WorkBuddy Skill

把本仓库整个目录放到 `~/.workbuddy/skills/ncm-to-mp3/`，目录结构保持：

```
ncm-to-mp3/
├── SKILL.md
├── scripts/ncm_convert.py
└── bin/ncmdump.exe
```

之后直接对 WorkBuddy 说「把这些 ncm 转成 mp3」即可触发。详细说明见 [SKILL.md](SKILL.md)。

## 关于 ncmdump

`bin/ncmdump.exe` 来自开源项目 [taurusxin/ncmdump](https://github.com/taurusxin/ncmdump) v1.5.1 Windows amd64 预编译版，遵循其原仓库许可。本项目仅做封装与批量脚本，不修改该工具。

> 本工具仅用于个人将自己合法下载的音乐转换为通用格式以便播放/剪辑，请勿用于分发侵权内容。
