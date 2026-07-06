"""Screen capture and image persistence logic."""

import pathlib
import threading

import tkinter as tk

try:
    from PIL import Image, ImageGrab, ImageOps
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

try:
    import mss
    MSS_AVAILABLE = True
except ImportError:
    MSS_AVAILABLE = False

from .utils import build_output_path, compare_similarity, prepare_compare_image


class CaptureEngine:
    """Encapsulates screenshot acquisition, comparison, and saving."""

    def __init__(self, vars_ref, status_callback=None):
        """
        Args:
            vars_ref: dict of tkinter variable objects used by the UI.
            status_callback: callable(text) used to report status messages.
        """
        self.vars = vars_ref
        self.status_callback = status_callback
        self.last_compare = None
        self.capture_lock = threading.Lock()

    def _status(self, text):
        if self.status_callback:
            self.status_callback(text)

    def grab_screen(self):
        """Capture the screen based on the selected scope, preferring mss over Pillow."""
        scope = self.vars.get("capture_scope", "all")
        capture_all = scope != "primary"

        if MSS_AVAILABLE:
            with mss.mss() as sct:
                if capture_all:
                    monitor = sct.monitors[0]
                else:
                    monitor = sct.monitors[1] if len(sct.monitors) > 1 else sct.monitors[0]
                shot = sct.grab(monitor)
                return Image.frombytes("RGB", shot.size, shot.rgb)

        if not PIL_AVAILABLE:
            raise RuntimeError("Pillow not installed.")

        if capture_all:
            try:
                return ImageGrab.grab(all_screens=True)
            except TypeError:
                return ImageGrab.grab()
        return ImageGrab.grab()

    def save_image(self, img, path, fmt):
        """Save an image to disk in the requested format."""
        pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
        if fmt == "JPG":
            img = img.convert("RGB")
            quality = int(self.vars["quality"].get())
            img.save(path, format="JPEG", quality=quality, optimize=True)
        elif fmt == "PNG":
            img.save(path, format="PNG", optimize=True)
        else:
            img.save(path, format="BMP")

    def should_skip_idle(self):
        """Return True if the user has been idle long enough to skip capture."""
        from .utils import get_idle_seconds

        if not self.vars["stop_when_idle"].get():
            return False
        idle_sec = get_idle_seconds()
        idle_limit = self._idle_threshold_seconds()
        return idle_sec >= idle_limit

    def _idle_threshold_seconds(self):
        try:
            minutes = int(self.vars["idle_threshold_min"].get())
        except (TypeError, ValueError):
            minutes = 1
        return max(1, minutes) * 60

    def _interval_seconds(self):
        try:
            h = int(self.vars["interval_h"].get())
            m = int(self.vars["interval_m"].get())
            s = int(self.vars["interval_s"].get())
        except (TypeError, ValueError):
            return 1
        return max(1, h * 3600 + m * 60 + s)

    def _similarity_threshold(self):
        try:
            return float(self.vars["match_percent"].get())
        except (TypeError, ValueError):
            return 100.0

    def capture_once(self):
        """Perform one screenshot capture cycle."""
        if not PIL_AVAILABLE:
            self._status("Pillow not installed.")
            return

        output_dir = self.vars["output_dir"].get().strip()
        if not output_dir:
            self._status("Output path is empty.")
            return
        pathlib.Path(output_dir).mkdir(parents=True, exist_ok=True)

        if self.should_skip_idle():
            self._status("已跳过")
            return

        with self.capture_lock:
            try:
                img = self.grab_screen()
            except Exception as exc:
                self._status(f"Capture failed: {exc}")
                return

            if self.vars["grayscale"].get():
                img = ImageOps.grayscale(img)

            compare_img = prepare_compare_image(img)
            if self.vars["skip_similar"].get() and self.last_compare is not None:
                similarity = compare_similarity(compare_img, self.last_compare)
                if similarity >= self._similarity_threshold():
                    self._status("已跳过")
                    return

            fmt = self.vars["image_format"].get().upper()
            ext = ".jpg" if fmt == "JPG" else ".png" if fmt == "PNG" else ".bmp"
            path = build_output_path(output_dir, self.vars["name_format"].get(), ext)

            try:
                self.save_image(img, path, fmt)
                self.last_compare = compare_img
                self._status(f"已保存: {path}")
            except Exception as exc:
                self._status(f"Save failed: {exc}")
