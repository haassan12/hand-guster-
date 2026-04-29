"""
Gesture recognition engine.
Classifies hand landmarks into discrete gestures using geometric analysis.
"""

import time
import numpy as np
from collections import deque


class GestureRecognizer:
    """
    Recognizes gestures from hand landmark data using finger states,
    distances, and movement history.
    """

    # Gesture names
    NONE = "none"
    OPEN_PALM = "open_palm"
    FIST = "fist"
    TWO_FINGERS_UP = "two_fingers_up"
    THREE_FINGERS_UP = "three_fingers_up"
    PINCH = "pinch"
    THUMBS_UP = "thumbs_up"
    SWIPE_LEFT = "swipe_left"
    SWIPE_RIGHT = "swipe_right"
    WAVE = "wave"
    POINT = "point"
    OKAY = "okay"

    def __init__(self, pinch_threshold=0.05, swipe_threshold=0.15,
                 swipe_frames=8, smoothing_frames=3,
                 palm_hold_time=0.8):
        self.pinch_threshold = pinch_threshold
        self.swipe_threshold = swipe_threshold
        self.swipe_frames = swipe_frames
        self.smoothing_frames = smoothing_frames
        self.palm_hold_time = palm_hold_time

        # State tracking
        self.current_gesture = self.NONE
        self.gesture_confidence = 0.0
        self._gesture_history = deque(maxlen=smoothing_frames)
        self._wrist_history = deque(maxlen=30)  # Extended for wave detection
        self._palm_start_time = None
        self._palm_triggered = False
        self._last_gesture_time = time.time()

        # Scroll tracking
        self.scroll_direction = 0  # -1 = down, 1 = up
        self._prev_hand_y = None

    def recognize(self, landmarks_norm, finger_states, handedness="Right"):
        """
        Classify the current hand pose into a gesture.
        
        Args:
            landmarks_norm: list of (x, y, z) normalized landmarks
            finger_states: list of 5 booleans [thumb, index, middle, ring, pinky]
            handedness: 'Left' or 'Right'
            
        Returns:
            dict with:
                - 'gesture': gesture name string
                - 'confidence': 0.0-1.0
                - 'scroll_direction': -1, 0, or 1 (for scroll gesture)
                - 'pinch_distance': float (for pinch gesture)
                - 'index_tip': (x, y) normalized (for mouse control)
        """
        thumb, index, middle, ring, pinky = finger_states
        wrist = landmarks_norm[0]
        index_tip = landmarks_norm[8]
        thumb_tip = landmarks_norm[4]

        # Track wrist position for swipe detection
        self._wrist_history.append(wrist)

        # Calculate key measurements
        pinch_dist = self._distance(thumb_tip, index_tip)

        # ── Gesture Classification (priority order) ──

        raw_gesture = self.NONE
        confidence = 0.0

        # 1. PINCH / OKAY — thumb and index very close
        if pinch_dist < self.pinch_threshold:
            if middle and ring and pinky:
                raw_gesture = self.OKAY
                confidence = max(0.0, 1.0 - (pinch_dist / self.pinch_threshold))
            else:
                raw_gesture = self.PINCH
                confidence = max(0.0, 1.0 - (pinch_dist / self.pinch_threshold))

        # 2. FIST — all fingers curled
        elif not any(finger_states):
            raw_gesture = self.FIST
            confidence = 0.95

        # 3. THUMBS UP — only thumb extended, hand relatively upright
        elif thumb and not index and not middle and not ring and not pinky:
            # Check thumb is pointing upward
            thumb_angle = self._thumb_vertical_angle(landmarks_norm)
            if thumb_angle < 45:
                raw_gesture = self.THUMBS_UP
                confidence = max(0.0, 1.0 - (thumb_angle / 45.0))

        # 4. POINT — only index finger extended
        elif not thumb and index and not middle and not ring and not pinky:
            raw_gesture = self.POINT
            confidence = 0.9

        # 5. THREE FINGERS UP — index, middle, ring extended, others curled
        elif not thumb and index and middle and ring and not pinky:
            raw_gesture = self.THREE_FINGERS_UP
            confidence = 0.9
            self.scroll_direction = -1  # Down

        # 6. TWO FINGERS UP — index and middle extended, others curled
        elif not thumb and index and middle and not ring and not pinky:
            raw_gesture = self.TWO_FINGERS_UP
            confidence = 0.9
            self.scroll_direction = 1   # Up

        # 7. OPEN PALM — all fingers extended
        elif all(finger_states):
            raw_gesture = self.OPEN_PALM
            confidence = 0.95

        # 8. WAVE detection
        wave_gest = self._detect_wave()
        if wave_gest is not None and raw_gesture in (self.NONE, self.OPEN_PALM):
            raw_gesture = wave_gest
            confidence = 0.85

        # 9. SWIPE detection
        swipe = self._detect_swipe()
        if swipe is not None and raw_gesture in (self.NONE, self.OPEN_PALM):
            raw_gesture = swipe
            confidence = 0.85

        # Reset scroll tracking if not scrolling
        if raw_gesture not in (self.TWO_FINGERS_UP, self.THREE_FINGERS_UP):
            self.scroll_direction = 0

        # ── Gesture Smoothing ──
        self._gesture_history.append(raw_gesture)
        smoothed_gesture = self._smooth_gesture()

        # ── Open Palm Hold Logic ──
        if smoothed_gesture == self.OPEN_PALM:
            if self._palm_start_time is None:
                self._palm_start_time = time.time()
                self._palm_triggered = False
            elif (time.time() - self._palm_start_time >= self.palm_hold_time
                  and not self._palm_triggered):
                self._palm_triggered = True
            if not self._palm_triggered:
                # Still holding — show as detected but don't trigger action
                pass
        else:
            self._palm_start_time = None
            self._palm_triggered = False

        self.current_gesture = smoothed_gesture
        self.gesture_confidence = confidence

        return {
            "gesture": smoothed_gesture,
            "confidence": confidence,
            "scroll_direction": self.scroll_direction,
            "pinch_distance": pinch_dist,
            "index_tip": (index_tip[0], index_tip[1]),
            "palm_ready": self._palm_triggered,
        }

    def _detect_wave(self):
        """Detect a waving hand (rapid side-to-side motion)."""
        if len(self._wrist_history) < 20:
            return None
        
        xs = [pos[0] for pos in self._wrist_history]
        dirs = []
        for i in range(1, len(xs)):
            dx = xs[i] - xs[i-1]
            if abs(dx) > 0.015:
                dirs.append(1 if dx > 0 else -1)
                
        reversals = sum(1 for i in range(1, len(dirs)) if dirs[i] != dirs[i-1])
        x_span = max(xs) - min(xs)
        
        if reversals >= 2 and x_span > 0.1:
            self._wrist_history.clear()
            return self.WAVE
        return None

    def _detect_swipe(self):
        """Detect horizontal swipe from wrist history."""
        if len(self._wrist_history) < self.swipe_frames:
            return None

        positions = list(self._wrist_history)
        start_x = positions[0][0]
        end_x = positions[-1][0]
        dx = end_x - start_x

        if abs(dx) > self.swipe_threshold:
            # Clear history after detection to prevent repeated triggers
            self._wrist_history.clear()
            if dx > 0:
                return self.SWIPE_RIGHT
            else:
                return self.SWIPE_LEFT

        return None

    def _smooth_gesture(self):
        """Return the most common gesture in the history buffer."""
        if not self._gesture_history:
            return self.NONE

        # Count occurrences
        counts = {}
        for g in self._gesture_history:
            counts[g] = counts.get(g, 0) + 1

        # Return most frequent
        return max(counts, key=counts.get)

    def _distance(self, p1, p2):
        """Euclidean distance between two normalized points."""
        return np.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)

    def _thumb_vertical_angle(self, landmarks_norm):
        """Angle of thumb relative to vertical (0° = straight up)."""
        thumb_tip = np.array(landmarks_norm[4][:2])
        thumb_mcp = np.array(landmarks_norm[2][:2])

        direction = thumb_tip - thumb_mcp
        # Vertical is (0, -1) in image coords
        vertical = np.array([0, -1])

        cos_angle = np.dot(direction, vertical) / (
            np.linalg.norm(direction) * np.linalg.norm(vertical) + 1e-6
        )
        angle = np.degrees(np.arccos(np.clip(cos_angle, -1, 1)))
        return angle

    def reset(self):
        """Reset all gesture state."""
        self.current_gesture = self.NONE
        self.gesture_confidence = 0.0
        self._gesture_history.clear()
        self._wrist_history.clear()
        self._palm_start_time = None
        self._palm_triggered = False
        self._prev_hand_y = None
        self.scroll_direction = 0
