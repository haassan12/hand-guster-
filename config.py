"""
Configuration constants for the Iron Man Gesture Control System.
All tunable parameters are centralized here.
"""

import os

# ─────────────────────────────────────────────
# Paths
# ─────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
SOUNDS_DIR = os.path.join(ASSETS_DIR, "sounds")
HAND_LANDMARKER_MODEL = os.path.join(ASSETS_DIR, "hand_landmarker.task")

# ─────────────────────────────────────────────
# Camera Settings
# ─────────────────────────────────────────────
CAMERA_INDEX = 0
CAMERA_WIDTH = 1280
CAMERA_HEIGHT = 720
CAMERA_FPS = 30
FRAME_QUEUE_SIZE = 2  # Small queue to minimize latency

# ─────────────────────────────────────────────
# MediaPipe Hand Tracking
# ─────────────────────────────────────────────
MAX_NUM_HANDS = 2
MIN_DETECTION_CONFIDENCE = 0.7
MIN_TRACKING_CONFIDENCE = 0.6
MODEL_COMPLEXITY = 1  # 0 = lite, 1 = full

# ─────────────────────────────────────────────
# Gesture Recognition Thresholds
# ─────────────────────────────────────────────
PINCH_THRESHOLD = 0.05          # Normalized distance for pinch detection
SWIPE_THRESHOLD = 0.15          # Normalized x displacement for swipe
SWIPE_FRAMES = 8                # Number of frames to track for swipe
FINGER_CURL_MARGIN = 0.02       # Margin for finger extension detection
THUMBS_UP_ANGLE_THRESH = 30     # Degrees from vertical for thumbs up
OPEN_PALM_HOLD_TIME = 0.8       # Seconds to hold open palm before triggering
GESTURE_SMOOTHING_FRAMES = 3    # Frames a gesture must be stable before accepted

# ─────────────────────────────────────────────
# Action Cooldowns (seconds)
# ─────────────────────────────────────────────
COOLDOWN_SHOW_DESKTOP = 3.0
COOLDOWN_OPEN_CHROME = 5.0
COOLDOWN_SWITCH_TAB = 0.8
COOLDOWN_SCROLL = 0.05
COOLDOWN_CLICK = 0.5
COOLDOWN_VOLUME = 0.3
COOLDOWN_DEFAULT = 1.0

# ─────────────────────────────────────────────
# Mouse Control
# ─────────────────────────────────────────────
MOUSE_SMOOTHING_FACTOR = 0.35   # Lower = smoother but laggier
MOUSE_SPEED_MULTIPLIER = 1.5    # Screen mapping sensitivity
MOUSE_DEAD_ZONE = 5             # Pixels — ignore tiny movements

# ─────────────────────────────────────────────
# HUD Rendering — Color Palette (BGR format)
# ─────────────────────────────────────────────
COLOR_CYAN = (255, 255, 0)        # Primary accent — cyan
COLOR_CYAN_DARK = (180, 180, 0)   # Dimmer cyan
COLOR_CYAN_GLOW = (255, 255, 100) # Bright glow
COLOR_BLUE = (255, 150, 0)        # Secondary — blue
COLOR_ORANGE = (0, 140, 255)      # Warning/active — orange
COLOR_RED = (0, 0, 255)           # Alert — red
COLOR_GREEN = (0, 255, 100)       # Success — green
COLOR_WHITE = (255, 255, 255)
COLOR_DARK_BG = (15, 15, 15)      # Near-black background
COLOR_PANEL_BG = (30, 30, 30)     # Panel background
COLOR_TEXT = (230, 230, 230)       # Primary text
COLOR_TEXT_DIM = (130, 130, 130)   # Secondary text

# HUD element settings
HUD_OVERLAY_ALPHA = 0.3           # Transparency for overlays
HUD_SKELETON_THICKNESS = 2
HUD_LANDMARK_RADIUS = 4
HUD_GLOW_RADIUS = 12
HUD_FONT_SCALE_TITLE = 1.2
HUD_FONT_SCALE_GESTURE = 0.9
HUD_FONT_SCALE_GUIDE = 0.55
HUD_FONT_SCALE_FPS = 0.5
HUD_SCANLINE_ALPHA = 0.05
HUD_ARC_SPEED = 3                 # Degrees per frame

# ─────────────────────────────────────────────
# Sound Settings
# ─────────────────────────────────────────────
SOUND_ENABLED = True
SOUND_VOLUME = 0.5                # 0.0 to 1.0

# ─────────────────────────────────────────────
# Window Settings
# ─────────────────────────────────────────────
WINDOW_NAME = "JARVIS • Gesture Control"
FULLSCREEN_DEFAULT = False

# ─────────────────────────────────────────────
# Gesture → Action Mapping
# ─────────────────────────────────────────────
GESTURE_ACTIONS = {
    "open_palm":      "show_desktop",
    "fist":           "minimize",
    "swipe_right":    "next_tab",
    "swipe_left":     "prev_tab",
    "two_fingers_up": "scroll",
    "okay":           "maximize",
    "pinch":          "click",
    "thumbs_up":      "open_chrome",
    "point":          "mouse_move",
}

# Gesture guide display (emoji, name, action description)
GESTURE_GUIDE = [
    ("Palm",    "Open Palm",   "Desktop",    COLOR_CYAN),
    ("Fist",    "Fist",        "Minimize",      COLOR_RED),
    ("Swipe",   "Swipe",       "Switch Tab", COLOR_BLUE),
    ("Peace",   "Two Fingers", "Scroll",     COLOR_GREEN),
    ("Okay",    "Okay Hand",   "Maximize",   COLOR_CYAN_GLOW),
    ("Pinch",   "Pinch",       "Click",      COLOR_ORANGE),
    ("Thumb",   "Thumbs Up",   "Chrome",     COLOR_CYAN_DARK),
    ("Point",   "Point",       "Mouse",      COLOR_WHITE),
]
