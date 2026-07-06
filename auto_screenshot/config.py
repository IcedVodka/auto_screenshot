"""Configuration loading, saving, and defaults."""

import json
import os

from .constants import CONFIG_DIR, CONFIG_PATH
from .utils import default_output_dir, read_startup_enabled


DEFAULT_SETTINGS = {
    "output_dir": "E:/本机文件/截图",
    "name_format": "%Y\\%Y%M\\%Y-%M-%D\\%Y-%M-%D %H-%N-%S-xxx",
    "interval_sec": 180,
    "capture_scope": "primary",
    "image_format": "JPG",
    "quality": 50,
    "grayscale": False,
    "stop_when_idle": True,
    "idle_threshold_min": 5,
    "auto_start": True,
    "start_minimized": True,
    "start_on_boot": False,
    "minimize_to_tray_on_close": True,
    "skip_similar": True,
    "match_percent": 90,
}


def load_settings():
    """Load settings from disk, falling back to defaults."""
    settings = dict(DEFAULT_SETTINGS)
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            if isinstance(data, dict):
                settings.update(data)
        except (OSError, json.JSONDecodeError):
            pass
    # Always sync the boot flag with the registry ground truth.
    settings["start_on_boot"] = read_startup_enabled()
    return settings


def save_settings(settings):
    """Persist settings to disk."""
    os.makedirs(CONFIG_DIR, exist_ok=True)
    with open(CONFIG_PATH, "w", encoding="utf-8") as fh:
        json.dump(settings, fh, ensure_ascii=False, indent=2)
