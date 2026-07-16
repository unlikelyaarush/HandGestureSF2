"""pynput keypress sender with per-action cooldown tracking."""

import time

from pynput.keyboard import Controller

from config import COOLDOWNS, KEY_HOLD_SECONDS, KEY_MAP


class GestureController:
    """Translates confirmed gesture actions into throttled OS-level keypresses."""

    def __init__(self):
        self._keyboard = Controller()
        # action -> monotonic timestamp (seconds) of the last keypress sent.
        self._last_fired = {action: 0.0 for action in COOLDOWNS}

    def send_key(self, key):
        """Press and release a key with a short hold to mimic a real keystroke."""
        self._keyboard.press(key)
        time.sleep(KEY_HOLD_SECONDS)
        self._keyboard.release(key)

    def is_ready(self, action):
        """True if ``action`` is off cooldown right now."""
        cooldown_ms = COOLDOWNS.get(action)
        if cooldown_ms is None:
            return False
        elapsed_ms = (time.time() - self._last_fired[action]) * 1000.0
        return elapsed_ms >= cooldown_ms

    def try_fire(self, action):
        """Fire the key for ``action`` if it is mapped and off cooldown.

        Returns True if a keypress was sent, False otherwise.
        """
        if action not in KEY_MAP or not self.is_ready(action):
            return False
        self.send_key(KEY_MAP[action])
        self._last_fired[action] = time.time()
        return True
