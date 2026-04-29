"""
╔══════════════════════════════════════════════════════════════╗
║   J.A.R.V.I.S  —  Iron Man Gesture Control Interface       ║
║   Real-time hand gesture recognition & system control       ║
╚══════════════════════════════════════════════════════════════╝

Controls:
    Q / ESC     — Quit
    F11         — Toggle fullscreen
    P           — Toggle pause
    S           — Toggle sound
    R           — Reset gesture state
"""

import cv2
import time
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import (
    CAMERA_INDEX, CAMERA_WIDTH, CAMERA_HEIGHT, CAMERA_FPS,
    FRAME_QUEUE_SIZE, MAX_NUM_HANDS, MIN_DETECTION_CONFIDENCE,
    MIN_TRACKING_CONFIDENCE, MODEL_COMPLEXITY,
    PINCH_THRESHOLD, SWIPE_THRESHOLD, SWIPE_FRAMES,
    GESTURE_SMOOTHING_FRAMES, OPEN_PALM_HOLD_TIME,
    MOUSE_SMOOTHING_FACTOR, MOUSE_SPEED_MULTIPLIER, MOUSE_DEAD_ZONE,
    COOLDOWN_SHOW_DESKTOP, COOLDOWN_OPEN_CHROME, COOLDOWN_SWITCH_TAB,
    COOLDOWN_SCROLL, COOLDOWN_CLICK,
    SOUNDS_DIR, SOUND_ENABLED, SOUND_VOLUME,
    WINDOW_NAME, FULLSCREEN_DEFAULT,
    HAND_LANDMARKER_MODEL,
)

from core.camera import Camera
from core.hand_tracker import HandTracker
from core.gesture_recognizer import GestureRecognizer
from core.action_dispatcher import ActionDispatcher
from controllers.system_control import SystemController
from controllers.browser_control import BrowserController
from controllers.mouse_control import MouseController
from ui.hud_renderer import HUDRenderer
from utils.sound import SoundManager
from utils.smoothing import LandmarkSmoother


def print_banner():
    """Print the startup banner."""
    banner = """
    ╔══════════════════════════════════════════════════════════╗
    ║                                                          ║
    ║     ██╗ █████╗ ██████╗ ██╗   ██╗██╗███████╗              ║
    ║     ██║██╔══██╗██╔══██╗██║   ██║██║██╔════╝              ║
    ║     ██║███████║██████╔╝██║   ██║██║███████╗              ║
    ║██   ██║██╔══██║██╔══██╗╚██╗ ██╔╝██║╚════██║              ║
    ║╚█████╔╝██║  ██║██║  ██║ ╚████╔╝ ██║███████║              ║
    ║ ╚════╝ ╚═╝  ╚═╝╚═╝  ╚═╝  ╚═══╝  ╚═╝╚══════╝              ║
    ║                                                          ║
    ║        GESTURE CONTROL INTERFACE  v1.0                   ║
    ║        Iron Man-Style Hand Tracking System               ║
    ║                                                          ║
    ╠══════════════════════════════════════════════════════════╣
    ║  Controls:                                               ║
    ║    Q / ESC  — Quit             F11 — Toggle Fullscreen   ║
    ║    P        — Toggle Pause     S   — Toggle Sound        ║
    ║    R        — Reset Tracking                             ║
    ╚══════════════════════════════════════════════════════════╝
    """
    print(banner)


def main():
    print_banner()
    print("[JARVIS] Initializing systems...")

    # ── Initialize Components ──
    # Camera
    print("[JARVIS] Starting camera capture...")
    camera = Camera(
        camera_index=CAMERA_INDEX,
        width=CAMERA_WIDTH,
        height=CAMERA_HEIGHT,
        fps=CAMERA_FPS,
        queue_size=FRAME_QUEUE_SIZE,
    )

    try:
        camera.start()
    except RuntimeError as e:
        print(f"[ERROR] {e}")
        print("[JARVIS] Please check your webcam and try again.")
        return

    print(f"[JARVIS] Camera: {camera.width}x{camera.height}")

    # Hand tracker
    print("[JARVIS] Loading hand tracking model...")
    tracker = HandTracker(
        model_path=HAND_LANDMARKER_MODEL,
        max_hands=MAX_NUM_HANDS,
        detection_confidence=MIN_DETECTION_CONFIDENCE,
        tracking_confidence=MIN_TRACKING_CONFIDENCE,
        model_complexity=MODEL_COMPLEXITY,
    )

    # Gesture recognizer
    recognizer = GestureRecognizer(
        pinch_threshold=PINCH_THRESHOLD,
        swipe_threshold=SWIPE_THRESHOLD,
        swipe_frames=SWIPE_FRAMES,
        smoothing_frames=GESTURE_SMOOTHING_FRAMES,
        palm_hold_time=OPEN_PALM_HOLD_TIME,
    )

    # Controllers
    system_ctrl = SystemController()
    browser_ctrl = BrowserController()
    mouse_ctrl = MouseController(
        smoothing_factor=MOUSE_SMOOTHING_FACTOR,
        speed_multiplier=MOUSE_SPEED_MULTIPLIER,
        dead_zone=MOUSE_DEAD_ZONE,
    )

    controllers = {
        "system": system_ctrl,
        "browser": browser_ctrl,
        "mouse": mouse_ctrl,
    }

    # Action dispatcher with cooldowns
    cooldowns = {
        "show_desktop": COOLDOWN_SHOW_DESKTOP,
        "open_chrome": COOLDOWN_OPEN_CHROME,
        "switch_tab": COOLDOWN_SWITCH_TAB,
        "scroll": COOLDOWN_SCROLL,
        "click": COOLDOWN_CLICK,
    }
    dispatcher = ActionDispatcher(controllers, cooldowns)

    # Sound manager
    print("[JARVIS] Initializing audio system...")
    sound = SoundManager(SOUNDS_DIR, SOUND_ENABLED, SOUND_VOLUME)

    # HUD renderer
    hud = HUDRenderer()

    # Landmark smoother
    smoother = LandmarkSmoother(num_landmarks=21, alpha=0.5)

    # ── Window Setup ──
    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)
    if FULLSCREEN_DEFAULT:
        cv2.setWindowProperty(
            WINDOW_NAME, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN
        )

    is_fullscreen = FULLSCREEN_DEFAULT
    sound_enabled = SOUND_ENABLED

    print("[JARVIS] All systems online. Ready for gesture input.")
    print("[JARVIS] Show your hand to the camera to begin.\n")

    # ── Main Loop ──
    fps = 0.0
    fps_counter = 0
    fps_timer = time.time()
    prev_gesture = "none"

    try:
        while True:
            # Read frame
            ret, frame = camera.read()
            if not ret:
                time.sleep(0.001)
                continue

            # Track FPS
            fps_counter += 1
            elapsed = time.time() - fps_timer
            if elapsed >= 0.5:
                fps = fps_counter / elapsed
                fps_counter = 0
                fps_timer = time.time()

            # ── Process Hands ──
            hands_data = tracker.process(frame)

            gesture_result = None
            action_name = ""

            if hands_data:
                # Use the first detected hand for gesture control
                hand = hands_data[0]
                lm_norm = hand["landmarks_norm"]
                lm_px = hand["landmarks_px"]
                handedness = hand["handedness"]

                # Smooth landmarks
                smoothed_norm = smoother.update(lm_norm)

                # Detect finger states
                finger_states = tracker.get_finger_states(
                    smoothed_norm, handedness
                )

                # Recognize gesture
                gesture_result = recognizer.recognize(
                    smoothed_norm, finger_states, handedness
                )

                gesture = gesture_result["gesture"]

                # Sound feedback on gesture change
                if gesture != prev_gesture and gesture != "none":
                    if sound_enabled:
                        sound_map = {
                            "open_palm": "activate",
                            "fist": "pause",
                            "swipe_left": "switch",
                            "swipe_right": "switch",
                            "pinch": "click",
                            "thumbs_up": "activate",
                            "two_fingers_up": "activate",
                            "three_fingers_up": "activate",
                            "wave": "activate",
                            "point": None,
                        }
                        snd = sound_map.get(gesture)
                        if snd:
                            sound.play(snd)

                prev_gesture = gesture

                # Dispatch action
                action_name = dispatcher.dispatch(
                    gesture_result,
                    landmarks_px=lm_px,
                    frame_shape=frame.shape,
                )
            else:
                # No hand detected — reset state
                recognizer.reset()
                smoother.reset()
                prev_gesture = "none"
                action_name = dispatcher.dispatch(
                    {"gesture": "none", "confidence": 0},
                )

            # ── Render HUD ──
            display = hud.render(
                frame,
                hands_data,
                gesture_result,
                action_name,
                fps,
                is_paused=dispatcher.is_paused,
            )

            # Show frame
            cv2.imshow(WINDOW_NAME, display)

            # ── Handle Keyboard Input ──
            key = cv2.waitKey(1) & 0xFF

            if key == ord("q") or key == 27:  # Q or ESC
                print("\n[JARVIS] Shutting down systems...")
                break

            elif key == ord("f") or key == 0x7A:  # F or F11
                is_fullscreen = not is_fullscreen
                if is_fullscreen:
                    cv2.setWindowProperty(
                        WINDOW_NAME, cv2.WND_PROP_FULLSCREEN,
                        cv2.WINDOW_FULLSCREEN,
                    )
                else:
                    cv2.setWindowProperty(
                        WINDOW_NAME, cv2.WND_PROP_FULLSCREEN,
                        cv2.WINDOW_NORMAL,
                    )

            elif key == ord("p"):
                dispatcher._paused = not dispatcher._paused
                state = "PAUSED" if dispatcher._paused else "RESUMED"
                print(f"[JARVIS] System {state}")

            elif key == ord("s"):
                sound_enabled = not sound_enabled
                state = "ON" if sound_enabled else "OFF"
                print(f"[JARVIS] Sound {state}")

            elif key == ord("r"):
                recognizer.reset()
                smoother.reset()
                mouse_ctrl.reset()
                print("[JARVIS] Tracking reset")

    except KeyboardInterrupt:
        print("\n[JARVIS] Interrupt received. Shutting down...")

    finally:
        # Cleanup
        camera.stop()
        tracker.close()
        cv2.destroyAllWindows()
        print("[JARVIS] All systems offline. Goodbye.")


if __name__ == "__main__":
    main()
