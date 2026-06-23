# 🧹 DesktopCleaner

> Windows 桌面一键整理工具 — 按文件类型自动归类，让你的桌面焕然一新。

[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Platform](https://img.shields.io/badge/platform-Windows-lightgrey.svg)](https://www.microsoft.com/windows)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

## ✨ 特性

- **自动分类** — 根据文件后缀自动归入 📷图片、🎬视频、🎵音乐、📄文档、💻代码 等 9 个分类文件夹
- **双桌面扫描** — 同时扫描个人桌面和公共桌面（通过注册表读取），一个不落
- **安全优先** — 同名文件不覆盖，自动追加序号；系统文件自动跳过
- **预览模式** — `--dry-run` 参数先看效果，确认后再执行
- **跨盘兼容** — 自动处理跨驱动器的文件移动（降级为复制+删除）
- **零依赖** — 仅使用 Python 标准库，无需 pip install

## 📸 效果演示

```
整理前：桌面散落 50+ 个文件
  桌面/
    ├── photo.jpg
    ├── report.pdf
    ├── Chrome.lnk
    ├── song.mp3
    ├── setup.exe
    └── ...

整理后：自动归入分类文件夹
  桌面/
    ├── 📷 图片/
    ├── 📄 文档/
    ├── 🎵 音乐/
    ├── 🔗 快捷方式/
    ├── 💿 安装包/
    └── 📂 其他文件/
```

## 🚀 快速开始

### 要求

- Windows 操作系统
- Python 3.8+

### 用法

```bash
# 1. 克隆仓库
git clone https://github.com/your-username/DesktopCleaner.git
cd DesktopCleaner

# 2. 部署到桌面（只需运行一次）
python organize_desktop.py

# 3. 预览整理效果
python %USERPROFILE%\Desktop\DesktopCleaner\organize_desktop.py --dry-run

# 4. 确认无误后执行整理
python %USERPROFILE%\Desktop\DesktopCleaner\organize_desktop.py
```

## 📂 分类规则

| 文件夹 | 后缀 | 示例 |
|--------|------|------|
| 📷 图片 | `.jpg` `.png` `.gif` `.svg` `.webp` `.heic` `.ico` `.tiff` `.raw` | 照片、截图 |
| 🎬 视频 | `.mp4` `.mov` `.avi` `.mkv` `.flv` `.wmv` `.webm` | 录制、电影 |
| 🎵 音乐 | `.mp3` `.wav` `.flac` `.aac` `.ogg` `.wma` | 歌曲、录音 |
| 📄 文档 | `.pdf` `.docx` `.xlsx` `.pptx` `.txt` `.csv` `.md` | 报告、表格 |
| 💻 代码 | `.py` `.js` `.ts` `.html` `.css` `.json` `.java` `.cpp` `.rs` `.go` | 源文件 |
| 📦 压缩包 | `.zip` `.rar` `.7z` `.tar` `.gz` `.bz2` | 归档 |
| 💿 安装包 | `.exe` `.msi` `.dmg` `.pkg` `.apk` | 安装程序 |
| 🔗 快捷方式 | `.lnk` | 桌面快捷方式 |
| 📂 其他文件 | * | 未匹配的文件 |

> 想自定义分类？编辑 `organize_desktop.py` 中 `code_content` 变量里的 `categories` 字典，然后重新运行部署。

## 🏗️ 架构

```
organize_desktop.py          ← 单文件，双层结构
│
├── 外层（部署脚本）
│   ├── 在桌面创建 DesktopCleaner/ 文件夹
│   ├── 将内层脚本写入该目录
│   └── 用默认编辑器打开
│
└── 内层（整理脚本，嵌在 code_content 字符串中）
    ├── get_desktop_paths()         — 通过 winreg 读取桌面路径
    ├── organize_shortcuts_and_files() — 按后缀分类移动
    ├── _resolve_conflict()         — 同名文件追加序号
    └── _safe_move()               — 跨驱动器安全移动
```

## 🛡️ 安全机制

| 机制 | 说明 |
|------|------|
| 预览模式 | `--dry-run` 只打印不移动，先看再执行 |
| 冲突处理 | 同名文件追加 `_1` `_2` 后缀，绝不覆盖 |
| 跨盘回退 | `shutil.move` 失败时自动降级为 `copy2 + remove` |
| 系统保护 | 跳过 `desktop.ini` `thumbs.db` `.ds_store` |
| 自身防护 | 跳过脚本自身，不会把自己移走 |

## 📄 许可证

MIT © 2025

## 🙋 常见问题

**Q: 整理后桌面图标全消失了？**
A: 公共桌面上的快捷方式被归入了 `~/Desktop/🔗 快捷方式/` 文件夹。打开即可找到。

**Q: 可以还原操作吗？**
A: 文件只是被移动到分类文件夹，没有删除。手动拖回即可。建议先使用 `--dry-run` 预览。

**Q: 支持 macOS / Linux 吗？**
A: 目前仅支持 Windows（依赖 `winreg` 读取公共桌面路径）。欢迎贡献跨平台支持。
