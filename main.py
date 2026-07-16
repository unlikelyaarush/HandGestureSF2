"""SF2 Hand Gesture Controller - main loop.

Webcam -> OpenCV -> MediaPipe -> gesture classifier -> 2-frame buffer ->
cooldown -> pynput -> SNES9x. Shows an always-on-top preview window with the
hand skeleton, the current gesture label, and a cooldown status bar.

Run with:  python main.py   (press 'q' in the preview window to quit)
"""

from collections import deque

import cv2
import mediapipe as mp

from config import (
    GESTURE_BUFFER_LEN,
    MAX_NUM_HANDS,
    MIN_DETECTION_CONFIDENCE,
    MIN_TRACKING_CONFIDENCE,
)
from controller import GestureController
from gesture import classify_gesture

WINDOW_NAME = "SF2 Gesture Controller"

DISPLAY_LABELS = {
    "punch": "PUNCH (1 finger up)",
    "heavy_punch": "HEAVY PUNCH (open palm)",
    "kick": "KICK (2 fingers)",
    "jump": "JUMP (3 fingers)",
    "crouch": "CROUCH (4 fingers)",
    "walk_left": "WALK LEFT",
    "walk_right": "WALK RIGHT",
    "idle": "IDLE (fist)",
}

GREEN = (0, 255, 0)
RED = (0, 0, 255)
WHITE = (255, 255, 255)


def _draw_overlay(frame, gesture, ready):
    """Draw the gesture label and the green/red cooldown bar onto the frame."""
    label = DISPLAY_LABELS.get(gesture, gesture.upper())
    cv2.putText(
        frame, label, (12, 36),
        cv2.FONT_HERSHEY_SIMPLEX, 0.8, WHITE, 2, cv2.LINE_AA,
    )

    bar_color = GREEN if ready else RED
    status = "READY" if ready else "COOLDOWN"
    cv2.rectangle(frame, (12, 50), (212, 78), bar_color, -1)
    cv2.putText(
        frame, status, (20, 71),
        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2, cv2.LINE_AA,
    )


def main():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("[ERROR] Could not open webcam (index 0).")
        return

    mp_hands = mp.solutions.hands
    mp_draw = mp.solutions.drawing_utils
    hands = mp_hands.Hands(
        max_num_hands=MAX_NUM_HANDS,
        min_detection_confidence=MIN_DETECTION_CONFIDENCE,
        min_tracking_confidence=MIN_TRACKING_CONFIDENCE,
    )

    controller = GestureController()
    gesture_buffer = deque(maxlen=GESTURE_BUFFER_LEN)

    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_AUTOSIZE)
    try:
        cv2.setWindowProperty(WINDOW_NAME, cv2.WND_PROP_TOPMOST, 1)
    except cv2.error:
        pass

    print("[INFO] Camera and MediaPipe ready. Press 'q' to quit.")

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                print("[WARN] Dropped frame from webcam.")
                continue

            frame = cv2.flip(frame, 1)  # mirror so left/right feel natural
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb)

            gesture = "idle"
            ready = True

            if results.multi_hand_landmarks:
                hand = results.multi_hand_landmarks[0]
                landmarks = hand.landmark

                gesture = classify_gesture(landmarks)
                gesture_buffer.append(gesture)

                if (
                    gesture != "idle"
                    and gesture_buffer.count(gesture) == GESTURE_BUFFER_LEN
                ):
                    ready = controller.is_ready(gesture)
                    controller.try_fire(gesture)

                mp_draw.draw_landmarks(
                    frame, hand, mp_hands.HAND_CONNECTIONS,
                    mp_draw.DrawingSpec(color=GREEN, thickness=2, circle_radius=3),
                    mp_draw.DrawingSpec(color=WHITE, thickness=2),
                )
            else:
                gesture_buffer.clear()

            _draw_overlay(frame, gesture, ready)
            cv2.imshow(WINDOW_NAME, frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        cap.release()
        hands.close()
        cv2.destroyAllWindows()
        print("[INFO] Shut down cleanly.")


if __name__ == "__main__":
    main()
