# Hand Gesture Controller for Street Fighter II

Play **Street Fighter II Turbo** on SNES9x using only your webcam and hand gestures. MediaPipe detects your hand landmarks in real time, a geometry classifier translates them into gestures, and pynput sends the matching keystrokes to the emulator as if you pressed real keys.

```
Webcam → OpenCV → MediaPipe → Gesture Classifier → Buffer/Cooldown → pynput → SNES9x
```

---

## What You Need

- **Python 3.10 or 3.11** — MediaPipe does not support Python 3.12+
- **SNES9x emulator** — free at [snes9x.com](https://www.snes9x.com/)
- **Street Fighter II Turbo** SNES ROM (`.sfc` or `.smc` file)
- A **webcam**

---

## Installation

### 1. Clone the repo

```bash
git clone https://github.com/unlikelyaarush/HandGestureSF2.git
cd HandGestureSF2
```

### 2. Create a Python 3.11 virtual environment

```bash
py -3.11 -m venv venv
```

### 3. Install dependencies

```bash
venv\Scripts\pip install -r requirements.txt
```

> On macOS/Linux replace `venv\Scripts\pip` with `venv/bin/pip`

---

## Setting Up SNES9x

### 1. Download and extract SNES9x

Download the latest Windows 64-bit release from [github.com/snes9xgit/snes9x/releases](https://github.com/snes9xgit/snes9x/releases) and extract the zip anywhere (e.g. your Desktop). No installer needed — just run `snes9x-x64.exe`.

### 2. Load your ROM

In SNES9x: **File → Load Game** → select your Street Fighter II Turbo `.sfc` file.

### 3. Remap the controls

Go to **Input → Input Configuration** and set Player 1's buttons to match what this program sends:

| SF2 Button | Set to key |
|---|---|
| Y (light punch) | D |
| B (heavy punch) | S |
| A (kick) | A |
| Up | W |
| Down | Down arrow |
| Left | Left arrow |
| Right | Right arrow |
| Start | Enter |

### 4. Enable Background Input

In SNES9x: **Input → Enable Background Input**

This lets the game receive keypresses even when the gesture preview window is focused on top.

---

## Running the Gesture Controller

Make sure SNES9x is open with your ROM loaded, then in a terminal run:

```bash
venv\Scripts\python.exe main.py
```

> On macOS/Linux: `venv/bin/python main.py`

A small always-on-top preview window opens showing:
- Your live webcam feed with the hand skeleton drawn over it
- The currently detected gesture label
- A **green** (ready) / **red** (cooldown) status bar

**Click the SNES9x window** to give it focus, then make gestures in front of your webcam.

Press **`q`** in the preview window to quit.

---

## Gesture Reference

| Gesture | In-game Action |
|---|---|
| Raised fist (BLM fist) | Idle — nothing fires |
| 1 finger pointing up | Punch (light) |
| 1 finger pointing left | Walk left |
| 1 finger pointing right | Walk right |
| 2 fingers up (peace sign) | Kick |
| 3 fingers up | Jump |
| 4 fingers up (thumb tucked in) | Crouch / Block |
| Open palm (thumb out) | Heavy punch |

---

## Tuning

All sensitivity settings are in [`config.py`](config.py):

| Setting | Default | Description |
|---|---|---|
| `GESTURE_BUFFER_LEN` | `2` | Frames the same gesture must hold before firing. Raise to reduce false triggers. |
| `COOLDOWNS` | varies | Milliseconds between repeated keypresses per action. Raise to reduce spam. |
| `MIN_DETECTION_CONFIDENCE` | `0.7` | How confident MediaPipe must be to detect a hand. Raise if too many false detections. |

---

## Known Limitations

- ~100–200 ms gesture lag means SF2 combos are not possible — basic moves only
- Poor or uneven lighting significantly degrades MediaPipe accuracy
- Fast hand movements can blur and cause missed detections
- If your hand drifts to the edge of the frame, tracking may drop momentarily

---

## Project Structure

```
HandGestureSF2/
├── main.py          # Main loop — OpenCV capture, MediaPipe, preview window
├── gesture.py       # Geometry-based gesture classifier
├── controller.py    # pynput keypress sender + per-action cooldown
├── config.py        # Key mappings, cooldowns, tuning constants
└── requirements.txt
```
