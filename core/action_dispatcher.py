"""
Action dispatcher — maps recognized gestures to system actions.
Handles cooldown timers to prevent repeated triggering.
"""

import time
import threading


class ActionDispatcher:
    """
    Dispatches system actions based on recognized gestures.
    Manages cooldown timers and a pause state (fist gesture).
    """

    def __init__(self, controllers, cooldowns=None):
        """
        Args:
            controllers: dict with keys 'system', 'browser', 'mouse'
                         pointing to controller instances
            cooldowns: dict mapping action names to cooldown seconds
        """
        self.controllers = controllers
        self.cooldowns = cooldowns or {}
        self._last_action_times = {}
        self._paused = False
        self._lock = threading.Lock()
        self.last_action_name = ""
        self.last_action_time = 0

    def dispatch(self, gesture_data, landmarks_px=None, frame_shape=None):
        """
        Execute the action corresponding to the detected gesture.
        
        Args:
            gesture_data: dict from GestureRecognizer.recognize()
            landmarks_px: pixel coordinates for mouse control
            frame_shape: (h, w) of the camera frame
        """
        gesture = gesture_data["gesture"]

        # If paused, ignore all gestures
        if self._paused:
            self.last_action_name = "⏸ PAUSED"
            return self.last_action_name

        action = None

        # ── Map gestures to actions ──

        if gesture == "fist":
            if self._check_cooldown("minimize_window", self.cooldowns.get("minimize_window", 1.5)):
                self.controllers["system"].minimize_window()
                self._record_action("minimize_window")
                action = "🔽 Minimized"

        elif gesture == "wave":
            if self._check_cooldown("maximize_window", self.cooldowns.get("maximize_window", 1.5)):
                self.controllers["system"].maximize_window()
                self._record_action("maximize_window")
                action = "🔼 Maximized"

        elif gesture == "open_palm" and gesture_data.get("palm_ready"):
            if self._check_cooldown("show_desktop", self.cooldowns.get("show_desktop", 3.0)):
                self.controllers["system"].show_desktop()
                self._record_action("show_desktop")
                action = "🖥 Show Desktop"

        elif gesture == "swipe_right":
            if self._check_cooldown("next_tab", self.cooldowns.get("switch_tab", 0.8)):
                self.controllers["browser"].next_tab()
                self._record_action("next_tab")
                action = "➡ Next Tab"

        elif gesture == "swipe_left":
            if self._check_cooldown("prev_tab", self.cooldowns.get("switch_tab", 0.8)):
                self.controllers["browser"].prev_tab()
                self._record_action("prev_tab")
                action = "⬅ Prev Tab"

        elif gesture in ("two_fingers_up", "three_fingers_up"):
            scroll_dir = gesture_data.get("scroll_direction", 0)
            if scroll_dir != 0:
                if self._check_cooldown("scroll", self.cooldowns.get("scroll", 0.05)):
                    self.controllers["browser"].scroll(scroll_dir)
                    self._record_action("scroll")
                    action = f"📜 Scroll {'Up' if scroll_dir > 0 else 'Down'}"

        elif gesture == "pinch":
            if self._check_cooldown("click", self.cooldowns.get("click", 0.5)):
                self.controllers["mouse"].click()
                self._record_action("click")
                action = "🖱 Click"

        elif gesture == "thumbs_up":
            if self._check_cooldown("open_chrome", self.cooldowns.get("open_chrome", 5.0)):
                self.controllers["system"].open_chrome()
                self._record_action("open_chrome")
                action = "🌐 Open Chrome"

        elif gesture == "point":
            # Continuous mouse movement — no cooldown needed
            if landmarks_px and frame_shape:
                index_tip_px = landmarks_px[8]
                self.controllers["mouse"].move_to(
                    index_tip_px, frame_shape
                )
                action = "🎯 Mouse Control"

        if action:
            self.last_action_name = action
            self.last_action_time = time.time()

        # Clear stale action display after 2 seconds
        if time.time() - self.last_action_time > 2.0:
            if self._paused:
                self.last_action_name = "⏸ PAUSED"
            else:
                self.last_action_name = ""

        return self.last_action_name

    def _check_cooldown(self, action_name, cooldown):
        """Check if enough time has passed since last action."""
        now = time.time()
        last = self._last_action_times.get(action_name, 0)
        return (now - last) >= cooldown

    def _record_action(self, action_name):
        """Record the time of action execution."""
        self._last_action_times[action_name] = time.time()

    @property
    def is_paused(self):
        return self._paused
