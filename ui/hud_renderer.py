"""
Futuristic HUD Renderer — Iron Man style overlay.
Draws all visual elements on top of the camera feed using OpenCV.
"""

import cv2
import numpy as np
import math
import time


class HUDRenderer:
    """
    Renders a futuristic heads-up display overlay with:
    - Translucent panels and scan-line effects
    - Neon-glow hand skeleton rendering
    - Animated arcs around detected hands
    - Gesture name display with glow effects
    - Bottom gesture guide bar
    - FPS and status indicators
    """

    # Color palette (BGR)
    CYAN = (255, 255, 0)
    CYAN_DARK = (180, 180, 0)
    CYAN_GLOW = (255, 255, 100)
    BLUE = (255, 150, 0)
    ORANGE = (0, 140, 255)
    RED = (0, 0, 255)
    GREEN = (0, 255, 100)
    WHITE = (255, 255, 255)
    DARK_BG = (15, 15, 15)
    PANEL_BG = (30, 30, 30)
    TEXT_COLOR = (230, 230, 230)
    TEXT_DIM = (130, 130, 130)

    # Gesture icons (text-based since we can't use emoji in OpenCV)
    GESTURE_ICONS = {
        "open_palm": "PALM",
        "fist": "FIST",
        "swipe_left": "SWIPE L",
        "swipe_right": "SWIPE R",
        "two_fingers_up": "SCROLL U",
        "three_fingers_up": "SCROLL D",
        "pinch": "PINCH",
        "thumbs_up": "THUMB",
        "point": "POINT",
        "okay": "OKAY",
        "none": "SCAN",
    }

    def __init__(self):
        self._frame_count = 0
        self._arc_angle = 0
        self._pulse_phase = 0
        self._scan_offset = 0
        self._gesture_fade = 0.0
        self._last_gesture = "none"
        self._start_time = time.time()

        import os
        self.icons = {}
        assets_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "icons")
        for key in ["open_palm", "fist", "swipe_right", "swipe_left", "two_fingers_up", "three_fingers_up", "pinch", "thumbs_up", "point", "wave", "okay"]:
            path = os.path.join(assets_dir, f"{key}.png")
            if os.path.exists(path):
                img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
                if img is not None:
                    img = cv2.resize(img, (40, 40), interpolation=cv2.INTER_AREA)
                    self.icons[key] = img

    def render(self, frame, hands_data, gesture_result, action_name,
               fps, is_paused=False):
        """
        Render the full HUD overlay on a frame.
        
        Args:
            frame: BGR image from camera
            hands_data: list of hand data dicts from HandTracker
            gesture_result: dict from GestureRecognizer
            action_name: string of the last executed action
            fps: current FPS value
            is_paused: whether the system is paused
            
        Returns:
            frame with HUD overlay rendered
        """
        h, w = frame.shape[:2]
        self._frame_count += 1
        self._arc_angle = (self._arc_angle + 3) % 360
        self._pulse_phase = (self._pulse_phase + 0.08) % (2 * math.pi)
        self._scan_offset = (self._scan_offset + 2) % h

        # Create overlay layer for alpha blending
        overlay = frame.copy()

        # ── 1. Dark Vignette Border ──
        self._draw_vignette(overlay, w, h)

        # ── 2. Scan Lines Effect ──
        self._draw_scanlines(overlay, w, h)

        # ── 3. Corner Brackets (HUD frame) ──
        self._draw_corner_brackets(overlay, w, h)

        # ── 4. Top Status Bar ──
        self._draw_top_bar(overlay, w, h, fps, is_paused)

        # ── 5. Hand Skeleton & Landmarks ──
        for hand in hands_data:
            self._draw_hand_skeleton(overlay, hand, w, h)
            self._draw_hand_arcs(overlay, hand, w, h)
            self._draw_hand_info(overlay, hand, w, h)

        # ── 6. Gesture Display ──
        gesture_name = gesture_result.get("gesture", "none") if gesture_result else "none"
        confidence = gesture_result.get("confidence", 0) if gesture_result else 0
        self._draw_gesture_display(overlay, gesture_name, confidence, w, h)

        # ── 7. Action Display ──
        if action_name:
            self._draw_action_display(overlay, action_name, w, h)

        # ── 8. Bottom Gesture Guide ──
        self._draw_gesture_guide(overlay, w, h, gesture_name)

        # ── 9. Scanning Line ──
        self._draw_scanning_line(overlay, w, h)

        # Blend overlay with original frame
        alpha = 0.85
        result = cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0)

        return result

    def _draw_vignette(self, frame, w, h):
        """Draw a dark vignette around the edges."""
        # Create gradient mask
        border = 60
        # Top
        cv2.rectangle(frame, (0, 0), (w, border),
                       self.DARK_BG, -1)
        # Bottom
        cv2.rectangle(frame, (0, h - 80), (w, h),
                       self.DARK_BG, -1)
        # Left
        for i in range(border):
            alpha = i / border
            col = int(15 * (1 - alpha))
            cv2.line(frame, (i, border), (i, h - 80),
                     (col, col, col), 1)
        # Right
        for i in range(border):
            alpha = i / border
            col = int(15 * (1 - alpha))
            cv2.line(frame, (w - 1 - i, border), (w - 1 - i, h - 80),
                     (col, col, col), 1)

    def _draw_scanlines(self, frame, w, h):
        """Draw subtle horizontal scan lines."""
        scanline_overlay = frame.copy()
        for y in range(0, h, 3):
            cv2.line(scanline_overlay, (0, y), (w, y), (0, 0, 0), 1)
        cv2.addWeighted(scanline_overlay, 0.05, frame, 0.95, 0, frame)

    def _draw_corner_brackets(self, frame, w, h):
        """Draw futuristic corner bracket decorations."""
        bracket_len = 40
        thickness = 2
        color = self.CYAN_DARK
        margin = 20

        # Top-left
        cv2.line(frame, (margin, margin),
                 (margin + bracket_len, margin), color, thickness)
        cv2.line(frame, (margin, margin),
                 (margin, margin + bracket_len), color, thickness)

        # Top-right
        cv2.line(frame, (w - margin, margin),
                 (w - margin - bracket_len, margin), color, thickness)
        cv2.line(frame, (w - margin, margin),
                 (w - margin, margin + bracket_len), color, thickness)

        # Bottom-left
        cv2.line(frame, (margin, h - 85),
                 (margin + bracket_len, h - 85), color, thickness)
        cv2.line(frame, (margin, h - 85),
                 (margin, h - 85 - bracket_len), color, thickness)

        # Bottom-right
        cv2.line(frame, (w - margin, h - 85),
                 (w - margin - bracket_len, h - 85), color, thickness)
        cv2.line(frame, (w - margin, h - 85),
                 (w - margin, h - 85 - bracket_len), color, thickness)

    def _draw_top_bar(self, frame, w, h, fps, is_paused):
        """Draw the top status bar with system info."""
        bar_h = 55
        # Semi-transparent bar background
        bar_overlay = frame.copy()
        cv2.rectangle(bar_overlay, (0, 0), (w, bar_h), self.DARK_BG, -1)
        cv2.addWeighted(bar_overlay, 0.7, frame, 0.3, 0, frame)

        # Bottom line
        cv2.line(frame, (0, bar_h), (w, bar_h), self.CYAN_DARK, 1)

        # Title
        cv2.putText(frame, "J.A.R.V.I.S  //  GESTURE INTERFACE",
                     (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                     self.CYAN, 1, cv2.LINE_AA)

        # FPS
        fps_color = self.GREEN if fps >= 20 else self.ORANGE if fps >= 10 else self.RED
        cv2.putText(frame, f"FPS: {fps:.0f}",
                     (w - 120, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                     fps_color, 1, cv2.LINE_AA)

        # Status
        uptime = time.time() - self._start_time
        mins = int(uptime // 60)
        secs = int(uptime % 60)
        cv2.putText(frame, f"UPTIME: {mins:02d}:{secs:02d}",
                     (w - 200, 48), cv2.FONT_HERSHEY_SIMPLEX, 0.4,
                     self.TEXT_DIM, 1, cv2.LINE_AA)

        # Pause indicator
        if is_paused:
            pulse = abs(math.sin(self._pulse_phase * 2))
            color = (0, 0, int(180 + 75 * pulse))
            cv2.putText(frame, "[ PAUSED ]",
                         (w // 2 - 60, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                         color, 2, cv2.LINE_AA)
        else:
            # Active indicator with pulse
            pulse = abs(math.sin(self._pulse_phase))
            radius = int(5 + 2 * pulse)
            cv2.circle(frame, (w - 30, 40), radius, self.GREEN, -1)

    def _draw_hand_skeleton(self, frame, hand_data, w, h):
        """Draw neon-glow hand skeleton with landmark nodes."""
        landmarks_px = hand_data["landmarks_px"]
        mp_lms = hand_data["mp_landmarks"]

        # Define connections
        connections = [
            (0, 1), (1, 2), (2, 3), (3, 4),      # Thumb
            (0, 5), (5, 6), (6, 7), (7, 8),       # Index
            (0, 9), (9, 10), (10, 11), (11, 12),   # Middle
            (0, 13), (13, 14), (14, 15), (15, 16), # Ring
            (0, 17), (17, 18), (18, 19), (19, 20), # Pinky
            (5, 9), (9, 13), (13, 17),              # Palm
        ]

        # Draw glow layer (thick, semi-transparent lines)
        glow_overlay = frame.copy()
        for conn in connections:
            pt1 = landmarks_px[conn[0]]
            pt2 = landmarks_px[conn[1]]
            cv2.line(glow_overlay, pt1, pt2, self.CYAN_DARK, 8)
        cv2.addWeighted(glow_overlay, 0.3, frame, 0.7, 0, frame)

        # Draw main skeleton lines
        for conn in connections:
            pt1 = landmarks_px[conn[0]]
            pt2 = landmarks_px[conn[1]]
            cv2.line(frame, pt1, pt2, self.CYAN, 2, cv2.LINE_AA)

        # Draw landmark nodes
        pulse = abs(math.sin(self._pulse_phase))

        # Fingertips get larger, glowing nodes
        fingertips = {4, 8, 12, 16, 20}
        for i, pt in enumerate(landmarks_px):
            if i in fingertips:
                # Glow
                glow_r = int(12 + 4 * pulse)
                cv2.circle(frame, pt, glow_r, self.CYAN_DARK, 1, cv2.LINE_AA)
                # Core
                cv2.circle(frame, pt, 5, self.CYAN_GLOW, -1, cv2.LINE_AA)
                cv2.circle(frame, pt, 5, self.CYAN, 1, cv2.LINE_AA)
            elif i == 0:
                # Wrist — special marker
                cv2.circle(frame, pt, 6, self.BLUE, -1, cv2.LINE_AA)
                cv2.circle(frame, pt, 8, self.BLUE, 1, cv2.LINE_AA)
            else:
                # Joint nodes
                cv2.circle(frame, pt, 3, self.CYAN, -1, cv2.LINE_AA)

    def _draw_hand_arcs(self, frame, hand_data, w, h):
        """Draw animated circular arcs around the hand."""
        landmarks_px = hand_data["landmarks_px"]

        # Calculate hand center
        xs = [p[0] for p in landmarks_px]
        ys = [p[1] for p in landmarks_px]
        cx = int(np.mean(xs))
        cy = int(np.mean(ys))

        # Calculate hand size for arc radius
        hand_size = max(max(xs) - min(xs), max(ys) - min(ys))
        radius = int(hand_size * 0.7)

        # Draw rotating arc segments
        for i in range(3):
            start = (self._arc_angle + i * 120) % 360
            end = start + 60
            cv2.ellipse(frame, (cx, cy), (radius, radius),
                        0, start, end, self.CYAN_DARK, 1, cv2.LINE_AA)

        # Inner arc (counter-rotating)
        inner_r = int(radius * 0.6)
        for i in range(2):
            start = (360 - self._arc_angle * 2 + i * 180) % 360
            end = start + 40
            cv2.ellipse(frame, (cx, cy), (inner_r, inner_r),
                        0, start, end, self.BLUE, 1, cv2.LINE_AA)

        # Center crosshair
        cross_size = 8
        cv2.line(frame, (cx - cross_size, cy), (cx + cross_size, cy),
                 self.CYAN_DARK, 1, cv2.LINE_AA)
        cv2.line(frame, (cx, cy - cross_size), (cx, cy + cross_size),
                 self.CYAN_DARK, 1, cv2.LINE_AA)

    def _draw_hand_info(self, frame, hand_data, w, h):
        """Draw hand label near the wrist."""
        wrist = hand_data["landmarks_px"][0]
        handedness = hand_data.get("handedness", "?")
        score = hand_data.get("score", 0)

        label = f"{handedness} [{score:.0%}]"
        pos = (wrist[0] - 30, wrist[1] + 30)
        cv2.putText(frame, label, pos, cv2.FONT_HERSHEY_SIMPLEX,
                     0.4, self.TEXT_DIM, 1, cv2.LINE_AA)

    def _draw_gesture_display(self, frame, gesture, confidence, w, h):
        """Draw the detected gesture name with glow effect."""
        display_name = self.GESTURE_ICONS.get(gesture, gesture.upper())

        # Update fade animation
        if gesture != self._last_gesture:
            self._gesture_fade = 1.0
            self._last_gesture = gesture

        self._gesture_fade = max(0.6, self._gesture_fade - 0.005)

        # Determine color based on gesture
        color_map = {
            "open_palm": self.CYAN,
            "fist": self.RED,
            "swipe_left": self.BLUE,
            "swipe_right": self.BLUE,
            "wave": self.ORANGE,
            "two_fingers_up": self.GREEN,
            "three_fingers_up": self.GREEN,
            "pinch": self.ORANGE,
            "thumbs_up": self.CYAN_GLOW,
            "point": self.WHITE,
            "none": self.TEXT_DIM,
        }
        color = color_map.get(gesture, self.TEXT_DIM)

        # Position: upper-right area
        x = w - 280
        y = 100

        # Background panel
        panel_overlay = frame.copy()
        cv2.rectangle(panel_overlay, (x - 10, y - 35), (x + 250, y + 25),
                       self.DARK_BG, -1)
        cv2.addWeighted(panel_overlay, 0.6, frame, 0.4, 0, frame)
        cv2.rectangle(frame, (x - 10, y - 35), (x + 250, y + 25),
                       color, 1, cv2.LINE_AA)

        # Label
        cv2.putText(frame, "GESTURE DETECTED", (x, y - 15),
                     cv2.FONT_HERSHEY_SIMPLEX, 0.35, self.TEXT_DIM,
                     1, cv2.LINE_AA)

        # Gesture name
        cv2.putText(frame, display_name, (x, y + 15),
                     cv2.FONT_HERSHEY_SIMPLEX, 0.8, color,
                     2, cv2.LINE_AA)

        # Confidence bar
        bar_w = 240
        bar_h = 4
        bar_y = y + 22
        cv2.rectangle(frame, (x, bar_y), (x + bar_w, bar_y + bar_h),
                       self.TEXT_DIM, 1)
        filled = int(bar_w * confidence)
        if filled > 0:
            cv2.rectangle(frame, (x, bar_y), (x + filled, bar_y + bar_h),
                           color, -1)

    def _draw_action_display(self, frame, action_name, w, h):
        """Draw the action feedback display."""
        y = 170
        x = w - 280

        # Background
        panel_overlay = frame.copy()
        cv2.rectangle(panel_overlay, (x - 10, y - 10), (x + 250, y + 25),
                       self.DARK_BG, -1)
        cv2.addWeighted(panel_overlay, 0.5, frame, 0.5, 0, frame)

        # Action text
        cv2.putText(frame, action_name, (x, y + 12),
                     cv2.FONT_HERSHEY_SIMPLEX, 0.55, self.GREEN,
                     1, cv2.LINE_AA)

    def _draw_gesture_guide(self, frame, w, h, active_gesture):
        """Draw the bottom gesture guide bar."""
        guide_h = 75
        guide_y = h - guide_h

        # Background panel
        panel_overlay = frame.copy()
        cv2.rectangle(panel_overlay, (0, guide_y), (w, h),
                       self.DARK_BG, -1)
        cv2.addWeighted(panel_overlay, 0.85, frame, 0.15, 0, frame)

        # Top line
        cv2.line(frame, (0, guide_y), (w, guide_y), self.CYAN_DARK, 1)

        # Guide items
        guides = [
            ("PALM", "Desktop", self.CYAN, "open_palm"),
            ("FIST", "Minimize", self.RED, "fist"),
            ("OKAY", "Maximize", self.CYAN_GLOW, "okay"),
            ("RIGHT", "Next Tab", self.BLUE, "swipe_right"),
            ("LEFT", "Prev Tab", self.BLUE, "swipe_left"),
            ("TWO", "Scroll U", self.GREEN, "two_fingers_up"),
            ("THREE", "Scroll D", self.GREEN, "three_fingers_up"),
            ("PINCH", "Click", self.ORANGE, "pinch"),
            ("THUMB", "Chrome", self.CYAN_DARK, "thumbs_up"),
            ("POINT", "Mouse", self.WHITE, "point"),
        ]

        item_width = w // len(guides)
        for i, (icon, desc, color, gesture_key) in enumerate(guides):
            x = i * item_width + item_width // 2

            # Highlight active gesture
            is_active = (active_gesture == gesture_key)

            if is_active:
                # Draw highlight background
                hl_overlay = frame.copy()
                cv2.rectangle(hl_overlay,
                              (i * item_width, guide_y + 1),
                              ((i + 1) * item_width, h),
                              color, -1)
                cv2.addWeighted(hl_overlay, 0.15, frame, 0.85, 0, frame)

                # Active indicator dot
                cv2.circle(frame, (x, guide_y + 8), 3, color, -1)

            # Icon image or text
            text_color = color if is_active else self.TEXT_DIM
            thickness = 2 if is_active else 1

            if gesture_key in getattr(self, "icons", {}) and self.icons[gesture_key] is not None:
                icon_img = self.icons[gesture_key]
                ih, iw = icon_img.shape
                top = guide_y + 12
                left = x - iw // 2
                
                # Ensure we are inside frame bounds
                if top >= 0 and left >= 0 and top+ih < frame.shape[0] and left+iw < frame.shape[1]:
                    roi = frame[top:top+ih, left:left+iw]
                    mask = icon_img > 10
                    color_arr = np.zeros_like(roi)
                    color_arr[:] = text_color
                    # For active gesture, make the icon solid color. For inactive, blend it slightly.
                    if is_active:
                        roi[mask] = color_arr[mask]
                    else:
                        roi[mask] = cv2.addWeighted(roi[mask], 0.4, color_arr[mask], 0.6, 0)
            else:
                # Center the text fallback
                (tw, _), _ = cv2.getTextSize(
                    icon, cv2.FONT_HERSHEY_SIMPLEX, 0.5, thickness
                )
                cv2.putText(frame, icon, (x - tw // 2, guide_y + 35),
                             cv2.FONT_HERSHEY_SIMPLEX, 0.5, text_color,
                             thickness, cv2.LINE_AA)

            # Description
            (dw, _), _ = cv2.getTextSize(
                desc, cv2.FONT_HERSHEY_SIMPLEX, 0.35, 1
            )
            desc_color = color if is_active else self.TEXT_DIM
            cv2.putText(frame, desc, (x - dw // 2, guide_y + 55),
                         cv2.FONT_HERSHEY_SIMPLEX, 0.35, desc_color,
                         1, cv2.LINE_AA)

            # Separator
            if i < len(guides) - 1:
                sep_x = (i + 1) * item_width
                cv2.line(frame, (sep_x, guide_y + 10), (sep_x, h - 10),
                         (50, 50, 50), 1)

    def _draw_scanning_line(self, frame, w, h):
        """Draw a horizontal scanning line effect."""
        y = self._scan_offset
        if y < h - 80:
            # Gradual fade
            for dy in range(-2, 3):
                line_y = y + dy
                if 55 < line_y < h - 80:
                    alpha = max(0, 1.0 - abs(dy) / 3.0)
                    color = tuple(int(c * alpha * 0.15) for c in self.CYAN)
                    cv2.line(frame, (60, line_y), (w - 60, line_y),
                             color, 1)
