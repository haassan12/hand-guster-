"""
Mouse cursor control — maps hand position to screen coordinates.
"""

import pyautogui
import time

pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0


class MouseController:
    """
    Controls mouse cursor position based on index fingertip tracking.
    Uses exponential smoothing for fluid movement.
    """

    def __init__(self, smoothing_factor=0.35, speed_multiplier=1.5,
                 dead_zone=5):
        self.smoothing_factor = smoothing_factor
        self.speed_multiplier = speed_multiplier
        self.dead_zone = dead_zone
        self.screen_w, self.screen_h = pyautogui.size()
        self._smooth_x = self.screen_w / 2
        self._smooth_y = self.screen_h / 2
        self._initialized = False

    def move_to(self, index_tip_px, frame_shape):
        """
        Move cursor based on index finger position.
        
        Args:
            index_tip_px: (x, y) pixel position in camera frame
            frame_shape: (height, width) of camera frame
        """
        fx, fy = index_tip_px
        fh, fw = frame_shape[:2]

        # Map camera coordinates to screen coordinates
        # Add padding to avoid edge jitter
        pad_x = fw * 0.1
        pad_y = fh * 0.1

        # Clamp and normalize to [0, 1] with padding
        norm_x = (fx - pad_x) / (fw - 2 * pad_x)
        norm_y = (fy - pad_y) / (fh - 2 * pad_y)
        norm_x = max(0.0, min(1.0, norm_x))
        norm_y = max(0.0, min(1.0, norm_y))

        # Map to screen coordinates
        target_x = norm_x * self.screen_w * self.speed_multiplier
        target_y = norm_y * self.screen_h * self.speed_multiplier

        # Clamp to screen bounds
        target_x = max(0, min(self.screen_w - 1, target_x))
        target_y = max(0, min(self.screen_h - 1, target_y))

        # Initialize smooth position on first call
        if not self._initialized:
            self._smooth_x = target_x
            self._smooth_y = target_y
            self._initialized = True

        # Exponential smoothing
        alpha = self.smoothing_factor
        self._smooth_x += alpha * (target_x - self._smooth_x)
        self._smooth_y += alpha * (target_y - self._smooth_y)

        # Dead zone — ignore tiny movements
        current_x, current_y = pyautogui.position()
        dx = abs(self._smooth_x - current_x)
        dy = abs(self._smooth_y - current_y)

        if dx > self.dead_zone or dy > self.dead_zone:
            pyautogui.moveTo(
                int(self._smooth_x),
                int(self._smooth_y),
                _pause=False,
            )

    def click(self):
        """Perform a left mouse click at current position."""
        pyautogui.click(_pause=False)

    def right_click(self):
        """Perform a right mouse click."""
        pyautogui.rightClick(_pause=False)

    def double_click(self):
        """Perform a double click."""
        pyautogui.doubleClick(_pause=False)

    def reset(self):
        """Reset smoothing state."""
        self._initialized = False
        self._smooth_x = self.screen_w / 2
        self._smooth_y = self.screen_h / 2
