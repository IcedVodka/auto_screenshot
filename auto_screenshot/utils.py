"""Utility helpers: path formatting, idle detection, DPI, startup registry."""

import ctypes
import os
import sys

try:
    from PIL import Image, ImageChops, ImageOps, ImageStat
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

from .constants import APP_NAME


def default_output_dir():
    """Return the default directory for saved screenshots."""
    base = os.path.join(os.path.expanduser("~"), "Pictures")
    return os.path.join(base, "AutoScreenshots")


def sanitize_component(name):
    """Remove characters that are illegal in file/path names."""
    invalid = '<>:"/\\|?*'
    cleaned = "".join(ch for ch in name if ch not in invalid and ord(ch) >= 32)
    cleaned = cleaned.strip().rstrip(".")
    return cleaned or "untitled"


def format_name(fmt, now):
    """Replace %Y, %M, %D, %H, %N, %S tokens with datetime components."""
    token_map = {
        "%Y": now.strftime("%Y"),
        "%y": now.strftime("%y"),
        "%M": now.strftime("%m"),
        "%D": now.strftime("%d"),
        "%H": now.strftime("%H"),
        "%N": now.strftime("%M"),
        "%S": now.strftime("%S"),
    }
    result = fmt.replace("%%", "__PERCENT__")
    for key, value in token_map.items():
        result = result.replace(key, value)
    return result.replace("__PERCENT__", "%")


def build_output_path(output_dir, name_format, ext):
    """Build a sanitized output path from the user format string."""
    from datetime import datetime

    raw = format_name(name_format, datetime.now())
    raw = raw.replace("/", os.sep).replace("\\", os.sep)
    parts = [sanitize_component(p) for p in raw.split(os.sep) if p]
    if not parts:
        parts = ["screenshot"]
    rel = os.path.join(*parts)
    if not rel.lower().endswith(ext.lower()):
        rel = rel + ext
    return os.path.join(output_dir, rel)


def get_idle_seconds():
    """Return seconds since last keyboard/mouse input (Windows only)."""
    class LASTINPUTINFO(ctypes.Structure):
        _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]

    lii = LASTINPUTINFO()
    lii.cbSize = ctypes.sizeof(lii)
    if ctypes.windll.user32.GetLastInputInfo(ctypes.byref(lii)) == 0:
        return 0
    millis = ctypes.windll.kernel32.GetTickCount() - lii.dwTime
    return millis / 1000.0


def enable_dpi_awareness():
    """Enable per-monitor DPI awareness on Windows."""
    if sys.platform != "win32":
        return
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def set_tk_scaling(root):
    """Adjust tkinter scaling based on display DPI."""
    if sys.platform != "win32":
        return
    try:
        dpi = root.winfo_fpixels("1i")
        root.tk.call("tk", "scaling", dpi / 72.0)
    except Exception:
        pass


def compare_similarity(img_a, img_b):
    """Return a 0-100 similarity score between two equal-sized RGB images."""
    if not PIL_AVAILABLE:
        raise RuntimeError("Pillow is required for image comparison")
    diff = ImageChops.difference(img_a, img_b)
    stat = ImageStat.Stat(diff)
    mean_diff = sum(stat.mean) / len(stat.mean)
    similarity = 100 - (mean_diff / 255.0 * 100)
    return max(0.0, min(100.0, similarity))


def prepare_compare_image(img):
    """Normalize an image for similarity comparison."""
    if not PIL_AVAILABLE:
        raise RuntimeError("Pillow is required for image comparison")
    img = img.convert("RGB")
    return ImageOps.fit(img, (320, 180))


def startup_registry_path():
    return r"Software\Microsoft\Windows\CurrentVersion\Run"


def get_startup_command():
    """Build the command to register for Windows startup."""
    exe = sys.executable
    script = os.path.abspath(sys.argv[0])
    if exe.lower().endswith("python.exe"):
        pythonw = os.path.join(os.path.dirname(exe), "pythonw.exe")
        if os.path.exists(pythonw):
            exe = pythonw
        return f'"{exe}" "{script}"'
    if exe.lower().endswith("pythonw.exe"):
        return f'"{exe}" "{script}"'
    return f'"{exe}"'


def read_startup_enabled():
    """Read whether the app is registered to start on boot."""
    try:
        import winreg

        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, startup_registry_path()) as key:
            value, _ = winreg.QueryValueEx(key, APP_NAME)
            return bool(value)
    except OSError:
        return False


def write_startup_enabled(enabled):
    """Register or unregister the app from Windows startup."""
    import winreg

    with winreg.OpenKey(
        winreg.HKEY_CURRENT_USER,
        startup_registry_path(),
        0,
        winreg.KEY_SET_VALUE,
    ) as key:
        if enabled:
            winreg.SetValueEx(
                key, APP_NAME, 0, winreg.REG_SZ, get_startup_command()
            )
        else:
            try:
                winreg.DeleteValue(key, APP_NAME)
            except FileNotFoundError:
                pass
