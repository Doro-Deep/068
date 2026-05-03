import pygame
import os
import sys


def get_system_fonts():
    if sys.platform == "win32":
        windir = os.environ.get("WINDIR", "C:\\Windows")
        font_dirs = [
            os.path.join(windir, "Fonts"),
            os.path.join(os.environ.get("SystemRoot", "C:\\Windows"), "Fonts"),
        ]
        font_names = [
            ("msyh.ttc", "微软雅黑"),
            ("msyhbd.ttc", "微软雅黑粗体"),
            ("simhei.ttf", "黑体"),
            ("simsun.ttc", "宋体"),
            ("simkai.ttf", "楷体"),
            ("simfang.ttf", "仿宋"),
        ]
        for font_dir in font_dirs:
            for font_file, font_name in font_names:
                font_path = os.path.join(font_dir, font_file)
                if os.path.exists(font_path):
                    return font_path, font_name
    elif sys.platform == "darwin":
        font_dirs = [
            "/Library/Fonts",
            "/System/Library/Fonts",
            os.path.expanduser("~/Library/Fonts"),
        ]
        font_names = [
            "PingFang.ttc",
            "STHeiti Light.ttc",
            "STHeiti Medium.ttc",
            "Songti.ttc",
            "Kaiti.ttc",
        ]
        for font_dir in font_dirs:
            for font_name in font_names:
                font_path = os.path.join(font_dir, font_name)
                if os.path.exists(font_path):
                    return font_path, font_name
    else:
        font_dirs = [
            "/usr/share/fonts",
            "/usr/local/share/fonts",
            os.path.expanduser("~/.fonts"),
        ]
        for font_dir in font_dirs:
            if os.path.exists(font_dir):
                for root, dirs, files in os.walk(font_dir):
                    for f in files:
                        if f.lower().endswith((".ttf", ".ttc", ".otf")):
                            if any(cjk in f.lower() for cjk in ["cjk", "chinese", "japanese", "korean", "noto", "wenquanyi"]):
                                font_path = os.path.join(root, f)
                                return font_path, f
    return None, None


_default_font_path = None
_default_font_name = None


def init_font():
    global _default_font_path, _default_font_name
    if _default_font_path is None:
        _default_font_path, _default_font_name = get_system_fonts()
    return _default_font_path, _default_font_name


def get_font(size, bold=False):
    font_path, font_name = init_font()
    if font_path:
        try:
            return pygame.font.Font(font_path, size)
        except Exception:
            pass
    return pygame.font.Font(None, size)


def get_font_name():
    return _default_font_name or "默认字体"
