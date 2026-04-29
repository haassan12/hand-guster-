"""
MediaPipe hand tracking wrapper — compatible with MediaPipe 0.10+ Task API.
Detects hands and extracts 21 landmarks per hand using HandLandmarker.
"""

import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision
import cv2
import numpy as np
import time


class HandTracker:
    """
    Wraps MediaPipe HandLandmarker (Tasks API, 0.10+) for real-time
    hand landmark detection. Returns normalized and pixel coordinates.
    """

    # Hand landmark indices
    WRIST = 0
    THUMB_CMC = 1
    THUMB_MCP = 2
    THUMB_IP = 3
    THUMB_TIP = 4
    INDEX_MCP = 5
    INDEX_PIP = 6
    INDEX_DIP = 7
    INDEX_TIP = 8
    MIDDLE_MCP = 9
    MIDDLE_PIP = 10
    MIDDLE_DIP = 11
    MIDDLE_TIP = 12
    RING_MCP = 13
    RING_PIP = 14
    RING_DIP = 15
    RING_TIP = 16
    PINKY_MCP = 17
    PINKY_PIP = 18
    PINKY_DIP = 19
    PINKY_TIP = 20

    # Skeleton connections for drawing
    HAND_CONNECTIONS = [
        (0, 1), (1, 2), (2, 3), (3, 4),       # Thumb
        (0, 5), (5, 6), (6, 7), (7, 8),        # Index
        (0, 9), (9, 10), (10, 11), (11, 12),   # Middle
        (0, 13), (13, 14), (14, 15), (15, 16), # Ring
        (0, 17), (17, 18), (18, 19), (19, 20), # Pinky
        (5, 9), (9, 13), (13, 17),             # Palm
    ]

    # Finger tips and PIP joints
    FINGER_TIPS = [THUMB_TIP, INDEX_TIP, MIDDLE_TIP, RING_TIP, PINKY_TIP]
    FINGER_PIPS = [THUMB_IP,  INDEX_PIP, MIDDLE_PIP, RING_PIP, PINKY_PIP]
    FINGER_MCPS = [THUMB_MCP, INDEX_MCP, MIDDLE_MCP, RING_MCP, PINKY_MCP]

    def __init__(self, model_path, max_hands=2,
                 detection_confidence=0.7, tracking_confidence=0.6,
                 model_complexity=1):
        """
        Args:
            model_path: absolute path to hand_landmarker.task file
            max_hands: maximum number of hands to detect
            detection_confidence: minimum detection confidence
            tracking_confidence: minimum tracking confidence (unused in Task API but kept for compat)
            model_complexity: unused in Task API (kept for API compatibility)
        """
        base_options = mp_python.BaseOptions(model_asset_path=model_path)
        options = mp_vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=mp_vision.RunningMode.VIDEO,
            num_hands=max_hands,
            min_hand_detection_confidence=detection_confidence,
            min_hand_presence_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence,
        )
        self._landmarker = mp_vision.HandLandmarker.create_from_options(options)
        self._start_time_ms = int(time.time() * 1000)

    def process(self, frame):
        """
        Process a BGR frame and detect hands.

        Args:
            frame: BGR image from OpenCV (already flipped for mirror view)

        Returns:
            list of hand data dicts, each containing:
                'landmarks_norm' : list of (x, y, z) normalized [0..1] coords
                'landmarks_px'   : list of (x, y) pixel coords
                'handedness'     : 'Left' or 'Right'
                'score'          : detection confidence float
                'mp_landmarks'   : raw landmark list (for compatibility)
        """
        h, w = frame.shape[:2]

        # Convert BGR → RGB, wrap in MediaPipe Image
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

        # Timestamp in ms (must be monotonically increasing)
        timestamp_ms = int(time.time() * 1000) - self._start_time_ms

        result = self._landmarker.detect_for_video(mp_image, timestamp_ms)

        hands_data = []
        if not result.hand_landmarks:
            return hands_data

        for idx, hand_lms in enumerate(result.hand_landmarks):
            landmarks_norm = [(lm.x, lm.y, lm.z) for lm in hand_lms]
            landmarks_px   = [(int(lm.x * w), int(lm.y * h)) for lm in hand_lms]

            # Handedness
            handedness = "Right"
            score = 0.0
            if result.handedness and idx < len(result.handedness):
                cat = result.handedness[idx][0]
                # Task API reports the real hand (not mirrored label)
                # Since we flipped the frame, swap Left↔Right to match display
                raw_label = cat.display_name  # "Left" or "Right"
                handedness = "Left" if raw_label == "Right" else "Right"
                score = cat.score

            hands_data.append({
                "landmarks_norm": landmarks_norm,
                "landmarks_px":   landmarks_px,
                "handedness":     handedness,
                "score":          score,
                "mp_landmarks":   hand_lms,  # raw list of NormalizedLandmark
            })

        return hands_data

    def get_finger_states(self, landmarks_norm, handedness="Right"):
        """
        Determine which fingers are extended.

        Returns:
            list of 5 booleans: [thumb, index, middle, ring, pinky]
        """
        states = []

        thumb_tip = landmarks_norm[self.THUMB_TIP]
        thumb_ip  = landmarks_norm[self.THUMB_IP]

        # Thumb: compare x in the mirrored/flipped frame
        if handedness == "Right":
            states.append(thumb_tip[0] < thumb_ip[0])
        else:
            states.append(thumb_tip[0] > thumb_ip[0])

        # Other fingers: tip y < PIP y means extended (y grows downward)
        for tip_idx, pip_idx in zip(self.FINGER_TIPS[1:], self.FINGER_PIPS[1:]):
            states.append(landmarks_norm[tip_idx][1] < landmarks_norm[pip_idx][1])

        return states

    def get_finger_curl(self, landmarks_norm):
        """
        Curl amount per finger (0 = extended, 1 = fully curled).

        Returns:
            list of 5 floats
        """
        curls = []
        for i in range(5):
            tip = np.array(landmarks_norm[self.FINGER_TIPS[i]][:2])
            pip = np.array(landmarks_norm[self.FINGER_PIPS[i]][:2])
            mcp = np.array(landmarks_norm[self.FINGER_MCPS[i]][:2])

            tip_mcp = np.linalg.norm(tip - mcp)
            pip_mcp = np.linalg.norm(pip - mcp)

            if pip_mcp > 0.001:
                ratio = tip_mcp / (pip_mcp * 2.5)
                curl = max(0.0, min(1.0, 1.0 - ratio))
            else:
                curl = 0.0
            curls.append(curl)
        return curls

    def close(self):
        """Release MediaPipe resources."""
        self._landmarker.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

