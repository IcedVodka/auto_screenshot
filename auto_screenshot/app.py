"""Main application controller."""

import os
import threading

import tkinter as tk
from tkinter import filedialog, messagebox

from .capture import CaptureEngine
from .config import load_settings, save_settings
from .constants import APP_NAME, L_STATUS_READY, L_STATUS_RUNNING, L_STATUS_STOPPED
from .tray import TrayManager
from .ui import UIBuilder
from .utils import enable_dpi_awareness, set_tk_scaling, write_startup_enabled, read_startup_enabled


class AutoScreenshotApp:
    """Coordinates the GUI, settings, capture engine, and system tray."""

    def __init__(self, root):
        self.root = root
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.stop_event = threading.Event()
        self.capture_thread = None
        self.initializing = True

        self.settings = load_settings()
        self.vars = self._create_vars()
        self.ui = UIBuilder(self)
        self.ui.build()

        self.engine = CaptureEngine(self.vars, status_callback=self.set_status)
        self.tray = TrayManager(
            self.root,
            handlers={
                "show": self.show_window,
                "capture_now": self.capture_now,
                "start": self.start_capture,
                "stop": self.stop_capture,
                "exit": self.exit_app,
            },
        )

        self.initializing = False
        self.root.after(200, self._post_startup)

    def _create_vars(self):
        interval = int(self.settings.get("interval_sec", 180))
        hours = max(0, interval // 3600)
        minutes = max(0, (interval % 3600) // 60)
        seconds = max(0, interval % 60)
        return {
            "output_dir": tk.StringVar(value=self.settings["output_dir"]),
            "name_format": tk.StringVar(value=self.settings["name_format"]),
            "capture_scope": tk.StringVar(value=self.settings.get("capture_scope", "primary")),
            "interval_h": tk.IntVar(value=hours),
            "interval_m": tk.IntVar(value=minutes),
            "interval_s": tk.IntVar(value=seconds),
            "image_format": tk.StringVar(value=self.settings["image_format"]),
            "quality": tk.IntVar(value=int(self.settings["quality"])),
            "grayscale": tk.BooleanVar(value=bool(self.settings["grayscale"])),
            "stop_when_idle": tk.BooleanVar(value=bool(self.settings["stop_when_idle"])),
            "idle_threshold_min": tk.IntVar(
                value=int(self.settings.get("idle_threshold_min", 5))
            ),
            "auto_start": tk.BooleanVar(value=bool(self.settings["auto_start"])),
            "start_minimized": tk.BooleanVar(value=bool(self.settings["start_minimized"])),
            "start_on_boot": tk.BooleanVar(value=bool(self.settings["start_on_boot"])),
            "minimize_to_tray_on_close": tk.BooleanVar(
                value=bool(self.settings.get("minimize_to_tray_on_close", True))
            ),
            "skip_similar": tk.BooleanVar(value=bool(self.settings["skip_similar"])),
            "match_percent": tk.IntVar(value=int(self.settings["match_percent"])),
        }

    def _collect_settings(self):
        return {
            "output_dir": self.vars["output_dir"].get().strip(),
            "name_format": self.vars["name_format"].get().strip(),
            "capture_scope": self.vars["capture_scope"].get(),
            "interval_sec": self._interval_seconds(),
            "image_format": self.vars["image_format"].get(),
            "quality": int(self.vars["quality"].get()),
            "grayscale": bool(self.vars["grayscale"].get()),
            "stop_when_idle": bool(self.vars["stop_when_idle"].get()),
            "idle_threshold_min": int(self.vars["idle_threshold_min"].get()),
            "auto_start": bool(self.vars["auto_start"].get()),
            "start_minimized": bool(self.vars["start_minimized"].get()),
            "start_on_boot": bool(self.vars["start_on_boot"].get()),
            "minimize_to_tray_on_close": bool(
                self.vars["minimize_to_tray_on_close"].get()
            ),
            "skip_similar": bool(self.vars["skip_similar"].get()),
            "match_percent": int(self.vars["match_percent"].get()),
        }

    def _interval_seconds(self):
        try:
            h = int(self.vars["interval_h"].get())
            m = int(self.vars["interval_m"].get())
            s = int(self.vars["interval_s"].get())
        except (TypeError, ValueError):
            return 1
        return max(1, h * 3600 + m * 60 + s)

    def _post_startup(self):
        if self.vars["auto_start"].get():
            self.start_capture()
        if self.vars["start_minimized"].get():
            self.root.iconify()

    def set_status(self, text):
        self.root.after(0, lambda: self.ui.status_var.set(text))

    def browse_output_dir(self):
        path = filedialog.askdirectory()
        if path:
            self.vars["output_dir"].set(path)

    def open_output_dir(self):
        path = self.vars["output_dir"].get().strip()
        if not path:
            messagebox.showerror(APP_NAME, "Output path is empty.")
            return
        os.makedirs(path, exist_ok=True)
        os.startfile(path)

    def on_startup_toggle(self):
        if self.initializing:
            return
        enabled = bool(self.vars["start_on_boot"].get())
        try:
            write_startup_enabled(enabled)
        except OSError as exc:
            messagebox.showerror(APP_NAME, f"Failed to update startup: {exc}")
            self.vars["start_on_boot"].set(read_startup_enabled())

    def update_capture_buttons(self):
        running = self.capture_thread is not None and self.capture_thread.is_alive()
        self.ui.update_capture_buttons(running=running)

    def capture_now(self):
        threading.Thread(target=self.engine.capture_once, daemon=True).start()

    def start_capture(self):
        if self.capture_thread and self.capture_thread.is_alive():
            return
        self.stop_event.clear()
        self.capture_thread = threading.Thread(target=self._capture_loop, daemon=True)
        self.capture_thread.start()
        self.update_capture_buttons()

    def stop_capture(self):
        self.stop_event.set()
        self.update_capture_buttons()

    def _capture_loop(self):
        self.set_status(L_STATUS_RUNNING)
        while not self.stop_event.is_set():
            self.engine.capture_once()
            interval = self._interval_seconds()
            if self.stop_event.wait(interval):
                break
        self.set_status(L_STATUS_STOPPED)
        self.root.after(0, self.update_capture_buttons)

    def on_close(self):
        if self.vars["minimize_to_tray_on_close"].get() and TrayManager.is_available():
            self.tray.hide_window()
            return
        self.exit_app()

    def show_window(self):
        self.tray.show_window()

    def exit_app(self):
        self.stop_event.set()
        self.tray.stop()
        save_settings(self._collect_settings())
        self.root.destroy()


def main():
    enable_dpi_awareness()
    root = tk.Tk()
    set_tk_scaling(root)
    AutoScreenshotApp(root)
    root.mainloop()
