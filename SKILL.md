# Desktop Cleaner Skill

A Claude Code skill for organizing Windows desktop files by type.

## 触发场景

- 用户说"整理桌面"、"清理桌面"、"桌面太乱了"
- 用户说"把桌面文件分类"、"归类桌面"
- 用户明确提到 `DesktopCleaner` 或 `organize_desktop`

## 执行流程

### 1. 部署阶段（首次使用）

如果桌面上没有 `DesktopCleaner/organize_desktop.py`，先运行部署脚本：

```bash
python organize_desktop.py
```

这会：
- 在 `~/Desktop/DesktopCleaner/` 下创建整理脚本
- 用默认编辑器打开该文件

### 2. 预览阶段（强制执行）

**在执行任何移动操作前，必须先运行预览：**

```bash
python ~/Desktop/DesktopCleaner/organize_desktop.py --dry-run
```

向用户展示预览结果，确认后再继续。

### 3. 执行阶段

用户确认后，运行实际整理：

```bash
python ~/Desktop/DesktopCleaner/organize_desktop.py
```

## 默认分类规则

| 文件夹 | 后缀 |
|--------|------|
| 📷 图片 | .jpg .jpeg .png .gif .bmp .svg .webp .heic .ico .tiff .tif .raw |
| 🎬 视频 | .mp4 .mov .avi .mkv .flv .wmv .webm .m4v |
| 🎵 音乐 | .mp3 .wav .flac .aac .ogg .wma .m4a |
| 📄 文档 | .pdf .doc .docx .txt .ppt .pptx .xls .xlsx .csv .md .rtf .odt |
| 💻 代码 | .py .js .ts .html .css .json .java .cpp .c .h .rs .go .yaml .yml .xml .toml .ini .cfg |
| 📦 压缩包 | .zip .rar .7z .tar .gz .bz2 .xz |
| 💿 安装包 | .exe .msi .dmg .pkg .apk .appx |
| 🔗 快捷方式 | .lnk |
| 📂 其他文件 | 未匹配的文件 |

## 安全规则

- ✅ 忽略 `desktop.ini`、`thumbs.db`、`.ds_store` 等系统文件
- ✅ 忽略目录（不会递归移动）
- ✅ 忽略脚本自身
- ✅ 同名文件自动追加 `_1`、`_2` 后缀，绝不覆盖
- ✅ 跨驱动器移动自动降级为复制+删除

## 修改分类规则

编辑内层脚本中的 `categories` 字典（位于外层 `code_content` 变量中），然后重新部署。

## 注意事项

- 仅支持 Windows（依赖 `winreg` 模块读取公共桌面路径）
- 需要 Python 3.8+
- 公共桌面文件统一归档到个人桌面下的分类文件夹
