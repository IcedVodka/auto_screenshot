"""Tests for screen capture scope selection."""

import unittest
from types import SimpleNamespace
from unittest.mock import patch

from auto_screenshot.capture import CaptureEngine


class FakeVar:
    def __init__(self, value):
        self.value = value

    def get(self):
        return self.value


class CaptureScopeTests(unittest.TestCase):
    def _grabbed_monitor(self, scope):
        all_screens = {"name": "all"}
        primary_screen = {"name": "primary"}
        grabbed = []

        class FakeMSS:
            monitors = [all_screens, primary_screen]

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc_value, traceback):
                return False

            def grab(self, monitor):
                grabbed.append(monitor)
                return SimpleNamespace(size=(1, 1), rgb=b"\x00\x00\x00")

        engine = CaptureEngine({"capture_scope": FakeVar(scope)})
        fake_mss_module = SimpleNamespace(mss=FakeMSS)
        fake_image = SimpleNamespace(frombytes=lambda *args: object())

        with (
            patch("auto_screenshot.capture.MSS_AVAILABLE", True),
            patch("auto_screenshot.capture.mss", fake_mss_module, create=True),
            patch("auto_screenshot.capture.Image", fake_image, create=True),
        ):
            engine.grab_screen()

        return grabbed[0]

    def test_primary_scope_grabs_primary_screen(self):
        self.assertEqual(self._grabbed_monitor("primary"), {"name": "primary"})

    def test_all_scope_grabs_virtual_desktop(self):
        self.assertEqual(self._grabbed_monitor("all"), {"name": "all"})


if __name__ == "__main__":
    unittest.main()
