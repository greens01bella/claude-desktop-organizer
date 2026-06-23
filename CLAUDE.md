# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

Windows 桌面整理工具。按文件后缀自动归类散落文件到分类文件夹（图片、视频、文档、代码等）。

## 核心目标

本项目旨在自动维护用户桌面的整洁，通过 Python 脚本实现文件的自动分类、归档和清理。

## 核心 Skills (能力定义)

1. **智能分类**：能够根据文件后缀名（如 .jpg, .docx, .exe）将文件移动到对应的分类文件夹（Images, Documents, Apps）。
2. **安全优先**：在执行任何移动或删除操作前，必须强制执行 dry-run（预演）模式，列出计划操作的清单供用户确认。
3. **系统保护**：严禁移动或修改系统文件（如 desktop.ini, Thumbs.db）以及脚本自身文件。
4. **快捷方式管理**：能够识别并单独归类 .lnk 快捷方式文件。

## 交互规范

- 当用户说“整理桌面”时，默认先运行预览模式。
- 代码修改后，需自动检查是否存在路径硬编码问题，尽量使用动态路径获取桌面位置。

## 架构

单文件 `organize_desktop.py`，采用**双层套娃结构**：

- **外层**：部署脚本。在 `~/Desktop/DesktopCleaner/` 创建文件夹，将内层脚本写入该目录并打开。
- **内层**：整理脚本（嵌在外层 `code_content` 字符串中）。扫描个人桌面 + 公共桌面（通过 `winreg` 读取注册表），按后缀分类移入 `~/Desktop` 下的分类文件夹。

修改内层脚本的方式是编辑外层 `code_content` 变量，再重新运行外层部署。

## 常用命令

```bash
# 部署/更新整理脚本到桌面
python organize_desktop.py

# 预览整理操作（不实际移动）
python organize_desktop.py --dry-run

# 执行整理
python ~/Desktop/DesktopCleaner/organize_desktop.py
```

## 注意事项

- 仅支持 Windows（依赖 `winreg` 读取公共桌面路径）
- Windows 控制台使用 GBK 编码时需 `sys.stdout.reconfigure(encoding="utf-8")` 才能输出 emoji
- `shutil.move` 跨驱动器会失败，代码用 `_safe_move()` 回退到 `copy2 + remove`
- 跳过系统文件（`desktop.ini`、`thumbs.db`、`.ds_store`）和目录

