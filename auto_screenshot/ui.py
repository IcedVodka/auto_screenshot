"""Tkinter user interface builder."""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from .constants import (
    L_AUTO_CAPTURE,
    L_AUTO_START,
    L_CAPTURE_NOW,
    L_CAPTURE_SCOPE,
    L_SCOPE_PRIMARY,
    L_SCOPE_ALL,
    L_FORMAT,
    L_GRAY,
    L_HELP_TEXT,
    L_HELP_TITLE,
    L_IDLE_THRESHOLD,
    L_INTERVAL,
    L_MATCH,
    L_MINIMIZE_TRAY,
    L_MINUTES,
    L_NAME_FORMAT,
    L_OPEN_FOLDER,
    L_OUTPUT_PATH,
    L_SKIP_SIMILAR,
    L_START,
    L_START_MIN,
    L_STARTUP,
    L_STATUS_READY,
    L_STOP,
    L_STOP_IDLE,
    L_QUALITY,
    APP_NAME,
)
from .tray import TrayManager


class UIBuilder:
    """Builds and wires the main application widgets."""

    def __init__(self, app):
        self.app = app
        self.root = app.root
        self.vars = app.vars

    def build(self):
        self.root.title(APP_NAME)
        self.root.resizable(True, True)
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        main = ttk.Frame(self.root, padding=10)
        main.grid(row=0, column=0, sticky="nsew")
        main.columnconfigure(1, weight=1)

        row = 0
        ttk.Label(main, text=L_OUTPUT_PATH).grid(row=row, column=0, sticky="w")
        ttk.Entry(main, textvariable=self.vars["output_dir"], width=45).grid(
            row=row, column=1, sticky="ew", padx=(6, 6)
        )
        ttk.Button(main, text="...", command=self.app.browse_output_dir).grid(
            row=row, column=2, sticky="w"
        )
        ttk.Button(main, text=L_OPEN_FOLDER, command=self.app.open_output_dir).grid(
            row=row, column=3, sticky="w", padx=(6, 0)
        )

        row += 1
        ttk.Label(main, text=L_NAME_FORMAT).grid(row=row, column=0, sticky="w", pady=(8, 0))
        self.format_combo = ttk.Combobox(
            main,
            textvariable=self.vars["name_format"],
            values=[
                "%Y\\%Y%M\\%Y-%M-%D\\%Y-%M-%D %H-%N-%S-xxx",
                "%Y-%M-%D\\%Y-%M-%D %H-%N-%S",
                "%Y-%M-%D %H-%N-%S",
                "%Y-%M-%D\\%H-%N-%S",
            ],
            state="normal",
            width=42,
        )
        self.format_combo.grid(row=row, column=1, sticky="ew", padx=(6, 6), pady=(8, 0))
        ttk.Button(main, text="?", width=3, command=self.show_format_help).grid(
            row=row, column=2, sticky="w", pady=(8, 0)
        )

        row += 1
        ttk.Label(main, text=L_INTERVAL).grid(row=row, column=0, sticky="w", pady=(8, 0))
        interval_frame = ttk.Frame(main)
        interval_frame.grid(row=row, column=1, sticky="w", padx=(6, 0), pady=(8, 0))
        self.spin_h = ttk.Spinbox(
            interval_frame, from_=0, to=99, width=3, textvariable=self.vars["interval_h"]
        )
        self.spin_m = ttk.Spinbox(
            interval_frame, from_=0, to=59, width=3, textvariable=self.vars["interval_m"]
        )
        self.spin_s = ttk.Spinbox(
            interval_frame, from_=0, to=59, width=3, textvariable=self.vars["interval_s"]
        )
        self.spin_h.grid(row=0, column=0)
        ttk.Label(interval_frame, text=":").grid(row=0, column=1)
        self.spin_m.grid(row=0, column=2)
        ttk.Label(interval_frame, text=":").grid(row=0, column=3)
        self.spin_s.grid(row=0, column=4)

        row += 1
        ttk.Label(main, text=L_CAPTURE_SCOPE).grid(row=row, column=0, sticky="w", pady=(8, 0))
        self.scope_select = ttk.Combobox(
            main,
            textvariable=self.vars["capture_scope"],
            values=["primary", "all"],
            state="readonly",
            width=12,
        )
        self.scope_select.grid(row=row, column=1, sticky="w", padx=(6, 0), pady=(8, 0))

        row += 1
        ttk.Label(main, text=L_FORMAT).grid(row=row, column=0, sticky="w", pady=(8, 0))
        fmt_frame = ttk.Frame(main)
        fmt_frame.grid(row=row, column=1, sticky="w", padx=(6, 0), pady=(8, 0))
        self.format_select = ttk.Combobox(
            fmt_frame,
            textvariable=self.vars["image_format"],
            values=["JPG", "PNG", "BMP"],
            state="readonly",
            width=6,
        )
        self.format_select.grid(row=0, column=0)
        ttk.Label(fmt_frame, text=L_QUALITY).grid(row=0, column=1, padx=(12, 4))
        self.quality_spin = ttk.Spinbox(
            fmt_frame, from_=1, to=100, width=4, textvariable=self.vars["quality"]
        )
        self.quality_spin.grid(row=0, column=2)
        ttk.Label(fmt_frame, text="%").grid(row=0, column=3, padx=(2, 10))
        ttk.Checkbutton(fmt_frame, text=L_GRAY, variable=self.vars["grayscale"]).grid(
            row=0, column=4, padx=(10, 0)
        )

        row += 1
        options = ttk.Frame(main)
        options.grid(row=row, column=0, columnspan=4, sticky="w", pady=(8, 0))
        idle_frame = ttk.Frame(options)
        idle_frame.grid(row=0, column=0, sticky="w")
        self.idle_cb = ttk.Checkbutton(
            idle_frame,
            text=L_STOP_IDLE,
            variable=self.vars["stop_when_idle"],
            command=self.update_idle_controls,
        )
        self.idle_cb.grid(row=0, column=0, sticky="w")
        ttk.Label(idle_frame, text=L_IDLE_THRESHOLD).grid(row=0, column=1, padx=(12, 4))
        self.idle_spin = ttk.Spinbox(
            idle_frame, from_=1, to=240, width=4, textvariable=self.vars["idle_threshold_min"]
        )
        self.idle_spin.grid(row=0, column=2)
        ttk.Label(idle_frame, text=L_MINUTES).grid(row=0, column=3, padx=(4, 0))
        ttk.Checkbutton(options, text=L_AUTO_START, variable=self.vars["auto_start"]).grid(
            row=1, column=0, sticky="w"
        )
        ttk.Checkbutton(options, text=L_START_MIN, variable=self.vars["start_minimized"]).grid(
            row=2, column=0, sticky="w"
        )
        ttk.Checkbutton(
            options,
            text=L_STARTUP,
            variable=self.vars["start_on_boot"],
            command=self.app.on_startup_toggle,
        ).grid(row=3, column=0, sticky="w")
        tray_cb = ttk.Checkbutton(
            options,
            text=L_MINIMIZE_TRAY,
            variable=self.vars["minimize_to_tray_on_close"],
        )
        tray_cb.grid(row=4, column=0, sticky="w")
        if not TrayManager.is_available():
            tray_cb.state(["disabled"])
            self.vars["minimize_to_tray_on_close"].set(False)

        row += 1
        similar_frame = ttk.Frame(main)
        similar_frame.grid(row=row, column=0, columnspan=4, sticky="w", pady=(8, 0))
        self.skip_cb = ttk.Checkbutton(
            similar_frame,
            text=L_SKIP_SIMILAR,
            variable=self.vars["skip_similar"],
            command=self.update_skip_controls,
        )
        self.skip_cb.grid(row=0, column=0, sticky="w")
        ttk.Label(similar_frame, text=L_MATCH).grid(row=0, column=1, padx=(12, 4))
        self.match_spin = ttk.Spinbox(
            similar_frame, from_=0, to=100, width=4, textvariable=self.vars["match_percent"]
        )
        self.match_spin.grid(row=0, column=2)
        ttk.Label(similar_frame, text="%").grid(row=0, column=3, padx=(2, 0))
        self.update_skip_controls()
        self.update_idle_controls()

        row += 1
        action_frame = ttk.Frame(main)
        action_frame.grid(row=row, column=0, columnspan=4, sticky="ew", pady=(10, 0))
        ttk.Button(action_frame, text=L_CAPTURE_NOW, command=self.app.capture_now).grid(
            row=0, column=0, sticky="w"
        )
        auto_frame = ttk.LabelFrame(action_frame, text=L_AUTO_CAPTURE)
        auto_frame.grid(row=0, column=1, sticky="e", padx=(20, 0))
        self.start_btn = ttk.Button(auto_frame, text=L_START, command=self.app.start_capture)
        self.stop_btn = ttk.Button(auto_frame, text=L_STOP, command=self.app.stop_capture)
        self.start_btn.grid(row=0, column=0, padx=(6, 6), pady=4)
        self.stop_btn.grid(row=0, column=1, padx=(6, 6), pady=4)

        row += 1
        self.status_var = tk.StringVar(value=L_STATUS_READY)
        ttk.Label(main, textvariable=self.status_var).grid(
            row=row, column=0, columnspan=4, sticky="w", pady=(8, 0)
        )

        self.update_capture_buttons()

    def update_skip_controls(self):
        state = "normal" if self.vars["skip_similar"].get() else "disabled"
        self.match_spin.configure(state=state)

    def update_idle_controls(self):
        state = "normal" if self.vars["stop_when_idle"].get() else "disabled"
        self.idle_spin.configure(state=state)

    def update_capture_buttons(self, running=False):
        self.start_btn.state(["disabled"] if running else ["!disabled"])
        self.stop_btn.state(["!disabled"] if running else ["disabled"])

    def show_format_help(self):
        messagebox.showinfo(L_HELP_TITLE, L_HELP_TEXT)
