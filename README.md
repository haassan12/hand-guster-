# 🤖 J.A.R.V.I.S — Iron Man Gesture Control Interface

A real-time, futuristic hand gesture control system that lets you control your computer like Iron Man. Uses your webcam to detect hand gestures and maps them to system actions with a stunning sci-fi HUD overlay.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![OpenCV](https://img.shields.io/badge/OpenCV-4.8+-green.svg)
![MediaPipe](https://img.shields.io/badge/MediaPipe-0.10+-orange.svg)

---

## ✨ Features

### Gesture Recognition
| Gesture | Action | Description |
|---------|--------|-------------|
| ✋ Open Palm (hold 1s) | Show Desktop | Minimizes all windows |
| ✊ Fist | Pause/Resume | Toggles gesture control on/off |
| 👉 Swipe Right | Next Tab | Switches to next Chrome tab |
| 👈 Swipe Left | Previous Tab | Switches to previous Chrome tab |
| ✌️ Two Fingers Up | Scroll | Scroll up/down based on hand movement |
| 🤏 Pinch | Mouse Click | Left-click at current cursor position |
| 👍 Thumbs Up | Open Chrome | Launches Google Chrome |
| ☝️ Point (index only) | Mouse Control | Moves cursor with your finger |

### Visual HUD
- **Neon-glow hand skeleton** with animated landmark nodes
- **Rotating arc rings** around detected hands
- **Scan-line effect** for authentic sci-fi feel
- **Real-time gesture display** with confidence bars
- **Bottom gesture guide bar** with active gesture highlighting
- **FPS counter** and uptime display

### System Controls
- Mouse cursor movement via index finger tracking
- Chrome tab switching and scrolling
- Desktop show/hide
- Application launching
- Sound feedback on gesture recognition

---

## 🚀 Quick Start

### Prerequisites
- **Python 3.8+**
- **Webcam** (built-in or USB)
- **Windows OS** (uses Windows-specific features for sound)

### Installation

```bash
# Clone or navigate to the project
cd "hand guster"

# Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Run

```bash
python main.py
```

---

## ⌨️ Keyboard Controls

| Key | Action |
|-----|--------|
| `Q` / `ESC` | Quit the application |
| `F` | Toggle fullscreen mode |
| `P` | Toggle pause (same as fist gesture) |
| `S` | Toggle sound feedback |
| `R` | Reset gesture tracking state |

---

## 📁 Project Structure

```
hand guster/
├── main.py                  # Entry point
├── config.py                # All configuration constants
├── requirements.txt         # Python dependencies
├── README.md                # This file
│
├── core/
│   ├── camera.py            # Threaded webcam capture
│   ├── hand_tracker.py      # MediaPipe hand tracking
│   ├── gesture_recognizer.py # Gesture classification
│   └── action_dispatcher.py # Gesture → action mapping
│
├── controllers/
│   ├── system_control.py    # OS-level controls
│   ├── browser_control.py   # Chrome tab/scroll controls
│   └── mouse_control.py     # Cursor movement
│
├── ui/
│   └── hud_renderer.py      # Futuristic HUD overlay
│
├── utils/
│   ├── sound.py             # Sound feedback manager
│   └── smoothing.py         # Coordinate smoothing
│
└── assets/
    └── sounds/              # Auto-generated sound effects
```

---

## ⚙️ Configuration

All settings can be tuned in `config.py`:

- **Camera**: resolution, FPS, camera index
- **Tracking**: model complexity, confidence thresholds
- **Gestures**: pinch distance, swipe threshold, hold times
- **Cooldowns**: per-action cooldown timers
- **Mouse**: smoothing factor, speed, dead zone
- **HUD**: colors, font sizes, animation speeds
- **Sound**: enable/disable, volume

---

## 🛠️ Troubleshooting

| Issue | Solution |
|-------|----------|
| Camera not detected | Check webcam connection, try changing `CAMERA_INDEX` in config.py |
| Low FPS | Reduce `CAMERA_WIDTH`/`CAMERA_HEIGHT` or set `MODEL_COMPLEXITY = 0` |
| Gestures not recognized | Ensure good lighting, keep hand within camera frame |
| Mouse too fast/slow | Adjust `MOUSE_SPEED_MULTIPLIER` in config.py |
| False gesture triggers | Increase `GESTURE_SMOOTHING_FRAMES` or confidence thresholds |

---

## 📜 License

MIT License — feel free to modify and distribute.
