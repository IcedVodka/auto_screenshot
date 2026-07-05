"""System tray integration."""

import threading

try:
    from PIL import Image, ImageDraw
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

try:
    import pystray
    TRAY_AVAILABLE = True
except ImportError:
    TRAY_AVAILABLE = False

from .constants import APP_NAME


class TrayManager:
    """Manages the system tray icon and menu."""

    def __init__(self, root, handlers):
        """
        Args:
            root: tkinter root window.
            handlers: dict with keys show, capture_now, start, stop, exit.
        """
        self.root = root
        self.handlers = handlers
        self.tray_icon = None

    @staticmethod
    def is_available():
        return TRAY_AVAILABLE and PIL_AVAILABLE

    def _create_image(self):
        img = Image.new("RGB", (64, 64), (30, 30, 30))
        draw = ImageDraw.Draw(img)
        draw.rectangle((10, 18, 54, 46), outline=(220, 220, 220), width=2)
        draw.rectangle((18, 26, 46, 38), outline=(160, 160, 160), width=2)
        draw.ellipse((28, 28, 36, 36), fill=(220, 220, 220))
        return img

    def _tray_action(self, func):
        return lambda icon, item: self.root.after(0, func)

    def ensure_icon(self):
        """Create the tray icon if it does not already exist."""
        if self.tray_icon or not self.is_available():
            return

        menu = pystray.Menu(
            pystray.MenuItem("Show", self._tray_action(self.handlers["show"])),
            pystray.MenuItem("Capture Now", self._tray_action(self.handlers["capture_now"])),
            pystray.MenuItem("Start", self._tray_action(self.handlers["start"])),
            pystray.MenuItem("Stop", self._tray_action(self.handlers["stop"])),
            pystray.MenuItem("Exit", self._tray_action(self.handlers["exit"])),
        )
        self.tray_icon = pystray.Icon(
            APP_NAME, self._create_image(), APP_NAME, menu
        )
        if hasattr(self.tray_icon, "run_detached"):
            self.tray_icon.run_detached()
        else:
            threading.Thread(target=self.tray_icon.run, daemon=True).start()

    def hide_window(self):
        """Hide the main window and show the tray icon."""
        self.ensure_icon()
        self.root.withdraw()

    def show_window(self):
        """Restore the main window."""
        self.root.deiconify()
        self.root.after(0, self.root.lift)

    def stop(self):
        """Destroy the tray icon."""
        if self.tray_icon:
            self.tray_icon.stop()
            self.tray_icon = None
