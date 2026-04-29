"""
Browser (Chrome) controls — tab switching, scrolling, navigation.
"""

import pyautogui

pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0.02


class BrowserController:
    """Controls browser actions via keyboard/mouse simulation."""

    def next_tab(self):
        """Switch to next tab (Ctrl+Tab)."""
        pyautogui.hotkey("ctrl", "tab")

    def prev_tab(self):
        """Switch to previous tab (Ctrl+Shift+Tab)."""
        pyautogui.hotkey("ctrl", "shift", "tab")

    def scroll(self, direction, amount=100):
        """
        Scroll the active window.
        
        Args:
            direction: 1 for up, -1 for down
            amount: number of scroll clicks
        """
        pyautogui.scroll(direction * amount)

    def new_tab(self):
        """Open a new tab (Ctrl+T)."""
        pyautogui.hotkey("ctrl", "t")

    def close_tab(self):
        """Close current tab (Ctrl+W)."""
        pyautogui.hotkey("ctrl", "w")

    def refresh(self):
        """Refresh page (F5)."""
        pyautogui.press("f5")

    def go_back(self):
        """Navigate back (Alt+Left)."""
        pyautogui.hotkey("alt", "left")

    def go_forward(self):
        """Navigate forward (Alt+Right)."""
        pyautogui.hotkey("alt", "right")
