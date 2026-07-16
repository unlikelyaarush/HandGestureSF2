"""Key mappings, cooldowns, and tuning constants for the SF2 gesture controller."""

from pynput.keyboard import Key

# Gesture action -> key sent to SNES9x.
# Character keys are plain strings; special keys use pynput Key objects.
KEY_MAP = {
    "punch": "d",            # 1 finger up     -> Y button (light punch)
    "heavy_punch": "s",      # Open palm        -> B button (heavy punch)
    "kick": "a",             # 2 fingers up     -> A button (kick)
    "jump": "w",             # 3 fingers up     -> Up
    "crouch": Key.down,      # 4 fingers up     -> Down (crouch / block)
    "walk_left": Key.left,   # 1 finger left    -> Left
    "walk_right": Key.right, # 1 finger right   -> Right
}

# Per-action cooldown in milliseconds.
COOLDOWNS = {
    "punch": 200,
    "heavy_punch": 250,
    "kick": 450,
    "jump": 600,
    "crouch": 100,
    "walk_left": 100,
    "walk_right": 100,
}

# MediaPipe Hands configuration.
MAX_NUM_HANDS = 1
MIN_DETECTION_CONFIDENCE = 0.7
MIN_TRACKING_CONFIDENCE = 0.5

# Buffer / timing.
GESTURE_BUFFER_LEN = 2      # consecutive matching frames required to confirm a gesture
KEY_HOLD_SECONDS = 0.05     # delay between press and release to mimic a real keypress
