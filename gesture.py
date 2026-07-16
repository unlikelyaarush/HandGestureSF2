"""Pure-geometry gesture classifier for the SF2 controller.

Takes the 21 MediaPipe hand landmarks (normalized coordinates where y grows
downward) and returns an action string matching the keys in ``config.KEY_MAP``.
"""

# Landmark indices.
WRIST = 0
THUMB_TIP = 4
INDEX_TIP = 8
INDEX_BASE = 5
MIDDLE_TIP = 12
MIDDLE_BASE = 9
RING_TIP = 16
RING_BASE = 13
PINKY_TIP = 20
PINKY_BASE = 17

FINGER_TIPS = (INDEX_TIP, MIDDLE_TIP, RING_TIP, PINKY_TIP)
FINGER_KNUCKLES = (INDEX_BASE, MIDDLE_BASE, RING_BASE, PINKY_BASE)

# Min offset (normalized) for the index tip to count as pointing in a direction.
_POINT_THRESHOLD = 0.06


def _finger_extended(landmarks, tip_idx, knuckle_idx):
    """A finger is extended when its tip sits higher (smaller y) than its knuckle."""
    return landmarks[tip_idx].y < landmarks[knuckle_idx].y


def _fingers_state(landmarks):
    """Return (index, middle, ring, pinky) extended booleans."""
    return tuple(
        _finger_extended(landmarks, tip, knuckle)
        for tip, knuckle in zip(FINGER_TIPS, FINGER_KNUCKLES)
    )


def _thumb_out(landmarks):
    """True when the thumb tip is well separated from the index base (open palm)."""
    return abs(landmarks[THUMB_TIP].x - landmarks[INDEX_BASE].x) > 0.1


def classify_gesture(landmarks):
    """Map landmarks to an action string (or ``"idle"``)."""
    index, middle, ring, pinky = _fingers_state(landmarks)
    thumb = _thumb_out(landmarks)

    # Closed fist (BLM fist / raised fist) → idle.
    if not index and not middle and not ring and not pinky:
        return "idle"

    # Single index finger: direction decides the action.
    if index and not middle and not ring and not pinky:
        dx = landmarks[INDEX_TIP].x - landmarks[INDEX_BASE].x
        dy = landmarks[INDEX_TIP].y - landmarks[INDEX_BASE].y  # negative = pointing up

        if abs(dy) >= abs(dx):
            if dy < -_POINT_THRESHOLD:
                return "punch"   # finger pointing up
        else:
            if dx < -_POINT_THRESHOLD:
                return "walk_left"   # finger pointing left
            elif dx > _POINT_THRESHOLD:
                return "walk_right"  # finger pointing right
        return "idle"

    # 2 fingers up (index + middle) → kick.
    if index and middle and not ring and not pinky:
        return "kick"

    # 3 fingers up (index + middle + ring) → jump.
    if index and middle and ring and not pinky:
        return "jump"

    # 4 fingers up, thumb tucked → crouch / block.
    if index and middle and ring and pinky and not thumb:
        return "crouch"

    # Open palm (all 4 fingers + thumb spread) → heavy punch.
    if index and middle and ring and pinky and thumb:
        return "heavy_punch"

    return "idle"
