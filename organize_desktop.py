#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""桌面整理工具 — 部署脚本。

将内层整理脚本写入桌面的 DesktopCleaner 文件夹。
若脚本自身已在目标目录中，则跳过部署以免自我覆写。
"""

import os
import subprocess
import sys
import traceback

# 修复 Windows 控制台 emoji 编码问题
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# ---- 内层整理脚本（模块级常量，便于测试和部署） ----
CODE_CONTENT = r'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""桌面整理工具 — 按文件类型自动归类。

扫描个人桌面和公共桌面（Windows），将散落文件归入分类文件夹。
支持 --dry-run 参数预览操作而不实际移动文件。
"""

import os
import shutil
import sys
import traceback
import winreg
from typing import NoReturn

# 修复 Windows 控制台 emoji 编码问题
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def get_desktop_paths() -> list[tuple[str, str]]:
    """获取个人桌面和公共桌面的路径。

    Returns:
        (来源名称, 绝对路径) 的列表。
    """
    paths: list[tuple[str, str]] = []

    # 1. 当前用户的个人桌面
    user_desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    if os.path.exists(user_desktop):
        paths.append(("个人桌面", user_desktop))

    # 2. 公共桌面 (All Users Desktop)
    try:
        with winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders",
        ) as key:
            public_desktop = winreg.QueryValueEx(key, "Common Desktop")[0]
            if os.path.exists(public_desktop):
                paths.append(("公共桌面", public_desktop))
    except FileNotFoundError:
        print("[警告] 注册表项未找到，跳过公共桌面扫描")
    except OSError as exc:
        print(f"[警告] 无法获取公共桌面路径: {exc}")

    return paths


def _resolve_conflict(dest_file: str) -> str:
    """解决文件名冲突：在文件名后追加序号。

    Args:
        dest_file: 目标文件的绝对路径。

    Returns:
        不冲突的新路径。
    """
    if not os.path.exists(dest_file):
        return dest_file

    base, ext = os.path.splitext(dest_file)
    counter = 1
    while True:
        new_path = f"{base}_{counter}{ext}"
        if not os.path.exists(new_path):
            return new_path
        counter += 1


def _safe_move(src: str, dest: str) -> None:
    """安全移动文件，处理跨驱动器场景。

    先尝试 shutil.move；若因跨文件系统失败则回退到 copy2 + remove。

    Args:
        src: 源文件路径。
        dest: 目标文件路径。
    """
    try:
        shutil.move(src, dest)
    except OSError:
        # 跨驱动器移动会失败，改用复制后删除
        shutil.copy2(src, dest)
        os.remove(src)


def organize_shortcuts_and_files(dry_run: bool = False) -> None:
    """扫描所有桌面路径，将文件按后缀归类到对应文件夹。

    Args:
        dry_run: 为 True 时只打印预期操作，不实际移动文件。
    """
    categories: dict[str, list[str]] = {
        "\U0001f4f7 图片": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg",
                            ".webp", ".heic", ".ico", ".tiff", ".tif", ".raw"],
        "\U0001f3ac 视频": [".mp4", ".mov", ".avi", ".mkv", ".flv", ".wmv",
                            ".webm", ".m4v"],
        "\U0001f3b5 音乐": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma",
                            ".m4a"],
        "\U0001f4c4 文档": [".pdf", ".doc", ".docx", ".txt", ".ppt", ".pptx",
                            ".xls", ".xlsx", ".csv", ".md", ".rtf", ".odt"],
        "\U0001f4bb 代码": [".py", ".js", ".ts", ".html", ".css", ".json",
                            ".java", ".cpp", ".c", ".h", ".rs", ".go", ".yaml",
                            ".yml", ".xml", ".toml", ".ini", ".cfg"],
        "\U0001f4e6 压缩包": [".zip", ".rar", ".7z", ".tar", ".gz", ".bz2",
                             ".xz"],
        "\U0001f4bf 安装包": [".exe", ".msi", ".dmg", ".pkg", ".apk", ".appx"],
        "\U0001f517 快捷方式": [".lnk"],
    }

    user_desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    desktop_sources = get_desktop_paths()
    moved_count = 0
    skipped_count = 0

    for source_name, source_path in desktop_sources:
        print(f"\n--- 正在扫描: {source_name} ({source_path}) ---")

        try:
            entries = os.listdir(source_path)
        except OSError as exc:
            print(f"[错误] 无法读取目录 {source_path}: {exc}")
            continue

        for filename in entries:
            file_path = os.path.join(source_path, filename)

            # 跳过目录（包括分类文件夹自身）
            if os.path.isdir(file_path):
                continue

            # 跳过系统文件和隐藏文件
            if filename.lower() in ("desktop.ini", "thumbs.db", ".ds_store"):
                continue

            # 跳过本脚本自身（避免把自己移走）
            if filename == os.path.basename(__file__):
                continue

            # 提取后缀
            _, ext = os.path.splitext(filename)
            ext = ext.lower()

            # 查找分类
            target_folder_name = "\U0001f4c2 其他文件"
            for folder, extensions in categories.items():
                if ext in extensions:
                    target_folder_name = folder
                    break

            # 统一归档到个人桌面下的分类文件夹
            dest_dir = os.path.join(user_desktop, target_folder_name)
            dest_file = os.path.join(dest_dir, filename)

            if dry_run:
                print(f"[预览] {filename} -> {target_folder_name}")
                moved_count += 1
                continue

            # 创建目标目录（已存在则跳过）
            os.makedirs(dest_dir, exist_ok=True)

            # 解决同名冲突
            dest_file = _resolve_conflict(dest_file)

            try:
                _safe_move(file_path, dest_file)
                print(f"[成功] {filename} -> {target_folder_name}")
                moved_count += 1
            except OSError as exc:
                print(f"[失败] {filename}: {exc}")
                traceback.print_exc()
                skipped_count += 1

    print(f"\n总计移动: {moved_count}, 跳过: {skipped_count}")


if __name__ == "__main__":
    dry_run = "--dry-run" in sys.argv or "-n" in sys.argv

    if dry_run:
        print("=== 预览模式 (--dry-run) — 不会实际移动文件 ===\n")

    print("开始整理桌面...")
    organize_shortcuts_and_files(dry_run=dry_run)
    print("\n整理完成！")
'''


def main() -> None:
    """创建 DesktopCleaner 文件夹并写入整理脚本。"""
    desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
    folder_name = "DesktopCleaner"
    file_name = "organize_desktop.py"
    folder_path = os.path.join(desktop_path, folder_name)
    file_path = os.path.join(folder_path, file_name)

    # ---- 防止自我覆写 ----
    script_abs = os.path.abspath(__file__)
    target_abs = os.path.abspath(file_path)
    if script_abs == target_abs:
        print("ℹ️ 脚本已在 DesktopCleaner 目录中，无需部署。")
        print(f"   预览: python {file_name} --dry-run")
        print(f"   执行: python {file_name}")
        return

    # ---- 执行部署 ----
    try:
        os.makedirs(folder_path, exist_ok=True)
        print(f"✅ 文件夹已就绪: {folder_path}")
        
        print(f"✅ 文件已保存: {file_path}")

        # 用默认编辑器打开
        print("🚀 正在打开文件...")
        if os.name == "nt":
            os.startfile(file_path)
        elif os.name == "posix":
            subprocess.call(("open", file_path))

    except OSError as exc:
        print(f"❌ 发生错误: {exc}")
        traceback.print_exc()


if __name__ == "__main__":
    main()
