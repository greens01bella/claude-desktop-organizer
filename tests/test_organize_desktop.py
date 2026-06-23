#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""organize_desktop.py 的单元测试。"""

import os
import sys
import tempfile
import unittest
from pathlib import Path

# 将项目根目录加入搜索路径
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import organize_desktop as outer

# 从模块级常量 CODE_CONTENT 中提取内层函数用于测试
_inner_globals: dict = {}
exec(outer.CODE_CONTENT, _inner_globals)

get_desktop_paths = _inner_globals["get_desktop_paths"]
_resolve_conflict = _inner_globals["_resolve_conflict"]
_safe_move = _inner_globals["_safe_move"]


class TestResolveConflict(unittest.TestCase):
    """测试 _resolve_conflict 文件名冲突处理。"""

    def setUp(self) -> None:
        self.tmpdir = tempfile.mkdtemp()

    def tearDown(self) -> None:
        for f in Path(self.tmpdir).iterdir():
            f.unlink()
        Path(self.tmpdir).rmdir()

    def _touch(self, name: str) -> str:
        path = os.path.join(self.tmpdir, name)
        Path(path).touch()
        return path

    def test_no_conflict_returns_same_path(self) -> None:
        """目标不存在时，应返回原路径。"""
        dest = os.path.join(self.tmpdir, "hello.txt")
        result = _resolve_conflict(dest)
        self.assertEqual(result, dest)

    def test_conflict_appends_suffix(self) -> None:
        """目标已存在时，应追加 _1。"""
        dest = self._touch("hello.txt")
        result = _resolve_conflict(dest)
        self.assertEqual(result, os.path.join(self.tmpdir, "hello_1.txt"))

    def test_multiple_conflicts(self) -> None:
        """多次冲突应递增序号。"""
        self._touch("hello.txt")
        self._touch("hello_1.txt")
        self._touch("hello_2.txt")
        result = _resolve_conflict(os.path.join(self.tmpdir, "hello.txt"))
        self.assertEqual(result, os.path.join(self.tmpdir, "hello_3.txt"))

    def test_no_extension_file(self) -> None:
        """无后缀文件也应正确处理。"""
        self._touch("README")
        result = _resolve_conflict(os.path.join(self.tmpdir, "README"))
        self.assertEqual(result, os.path.join(self.tmpdir, "README_1"))


class TestSafeMove(unittest.TestCase):
    """测试 _safe_move 安全移动。"""

    def setUp(self) -> None:
        self.tmpdir = tempfile.mkdtemp()
        self.src_dir = os.path.join(self.tmpdir, "src")
        self.dst_dir = os.path.join(self.tmpdir, "dst")
        os.makedirs(self.src_dir)
        os.makedirs(self.dst_dir)

    def tearDown(self) -> None:
        for d in (self.src_dir, self.dst_dir):
            for f in Path(d).iterdir():
                f.unlink()
            os.rmdir(d)
        Path(self.tmpdir).rmdir()

    def test_move_same_drive(self) -> None:
        """同驱动器移动应成功。"""
        src = os.path.join(self.src_dir, "file.txt")
        dest = os.path.join(self.dst_dir, "file.txt")
        Path(src).write_text("content", encoding="utf-8")

        _safe_move(src, dest)

        self.assertTrue(os.path.exists(dest))
        self.assertFalse(os.path.exists(src))
        self.assertEqual(Path(dest).read_text(encoding="utf-8"), "content")

    def test_move_preserves_content(self) -> None:
        """移动后内容应保持不变。"""
        src = os.path.join(self.src_dir, "data.bin")
        dest = os.path.join(self.dst_dir, "data.bin")
        Path(src).write_bytes(b"\x00\x01\x02\xff")

        _safe_move(src, dest)

        self.assertTrue(os.path.exists(dest))
        self.assertEqual(Path(dest).read_bytes(), b"\x00\x01\x02\xff")


class TestGetDesktopPaths(unittest.TestCase):
    """测试 get_desktop_paths 桌面路径获取。"""

    def test_returns_list_of_tuples(self) -> None:
        """应返回 (名称, 路径) 元组的列表。"""
        paths = get_desktop_paths()
        self.assertIsInstance(paths, list)
        self.assertGreater(len(paths), 0, "至少应返回一个桌面路径")
        for item in paths:
            self.assertIsInstance(item, tuple)
            self.assertEqual(len(item), 2)
            self.assertIsInstance(item[0], str)
            self.assertIsInstance(item[1], str)

    def test_personal_desktop_included(self) -> None:
        """个人桌面路径必须包含在内。"""
        paths = get_desktop_paths()
        names = [p[0] for p in paths]
        self.assertIn("个人桌面", names)

        user_desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        self.assertIn(
            user_desktop,
            [p[1] for p in paths if p[0] == "个人桌面"],
        )

    def test_all_paths_exist(self) -> None:
        """返回的所有路径必须实际存在。"""
        for name, path in get_desktop_paths():
            self.assertTrue(
                os.path.exists(path),
                f"{name} 路径应存在: {path}",
            )


class TestCategories(unittest.TestCase):
    """测试分类字典完整性。"""

    categories: dict[str, list[str]] = {
        "📷 图片": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg",
                    ".webp", ".heic", ".ico", ".tiff", ".tif", ".raw"],
        "🎬 视频": [".mp4", ".mov", ".avi", ".mkv", ".flv", ".wmv",
                    ".webm", ".m4v"],
        "🎵 音乐": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma", ".m4a"],
        "📄 文档": [".pdf", ".doc", ".docx", ".txt", ".ppt", ".pptx",
                    ".xls", ".xlsx", ".csv", ".md", ".rtf", ".odt"],
        "💻 代码": [".py", ".js", ".ts", ".html", ".css", ".json",
                    ".java", ".cpp", ".c", ".h", ".rs", ".go", ".yaml",
                    ".yml", ".xml", ".toml", ".ini", ".cfg"],
        "📦 压缩包": [".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"],
        "💿 安装包": [".exe", ".msi", ".dmg", ".pkg", ".apk", ".appx"],
        "🔗 快捷方式": [".lnk"],
    }

    def test_all_extensions_start_with_dot(self) -> None:
        """所有扩展名必须以 . 开头。"""
        for folder, exts in self.categories.items():
            for ext in exts:
                self.assertTrue(
                    ext.startswith("."),
                    f"{folder} 中的 {ext} 应以 '.' 开头",
                )

    def test_all_extensions_lowercase(self) -> None:
        """所有扩展名必须小写。"""
        for folder, exts in self.categories.items():
            for ext in exts:
                self.assertEqual(
                    ext, ext.lower(),
                    f"{folder} 中的 {ext} 应为小写",
                )

    def test_no_duplicate_extensions(self) -> None:
        """扩展名不应在多个分类中重复。"""
        seen: dict[str, str] = {}
        for folder, exts in self.categories.items():
            for ext in exts:
                self.assertNotIn(
                    ext, seen,
                    f"{ext} 在 {seen.get(ext)} 和 {folder} 中重复",
                )
                seen[ext] = folder


if __name__ == "__main__":
    unittest.main(verbosity=2)
