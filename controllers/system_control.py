"""
System-level controls — desktop, file explorer, volume, app launching.
"""

import subprocess
import pyautogui

# Disable PyAutoGUI fail-safe (we handle our own safety)
pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0.02


class SystemController:
    """Controls OS-level actions via keyboard shortcuts and subprocess."""

    def show_desktop(self):
        """Minimize all windows and show desktop (Win+D)."""
        pyautogui.hotkey("win", "d")

    def minimize_window(self):
        """Minimize the active window (Win+Down)."""
        pyautogui.hotkey("win", "down")

    def maximize_window(self):
        """Maximize the active window (Win+Up)."""
        pyautogui.hotkey("win", "up")

    def open_file_explorer(self):
        """Open Windows File Explorer (Win+E)."""
        pyautogui.hotkey("win", "e")

    def open_chrome(self):
        """Launch Google Chrome."""
        try:
            subprocess.Popen(
                ["start", "chrome"],
                shell=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except FileNotFoundError:
            # Try direct path as fallback
            try:
                chrome_path = (
                    r"C:\Program Files\Google\Chrome\Application\chrome.exe"
                )
                subprocess.Popen(
                    [chrome_path],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            except FileNotFoundError:
                pass

    def volume_up(self):
        """Increase system volume."""
        pyautogui.press("volumeup")

    def volume_down(self):
        """Decrease system volume."""
        pyautogui.press("volumedown")

    def volume_mute(self):
        """Toggle system mute."""
        pyautogui.press("volumemute")

    def lock_screen(self):
        """Lock the workstation (Win+L)."""
        pyautogui.hotkey("win", "l")

    def task_view(self):
        """Open Task View (Win+Tab)."""
        pyautogui.hotkey("win", "tab")
