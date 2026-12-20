import threading
from collections.abc import Callable

from pynput import keyboard

NUMBER_CHARS = set("0123456789")

MODIFIER_KEYS = {
    keyboard.Key.shift, keyboard.Key.shift_r,
    keyboard.Key.ctrl, keyboard.Key.ctrl_l, keyboard.Key.ctrl_r,
    keyboard.Key.alt, keyboard.Key.alt_l, keyboard.Key.alt_r,
    keyboard.Key.cmd, keyboard.Key.cmd_r,
}

_PYNPUT_TO_NAME = {
    keyboard.Key.shift: "shift", keyboard.Key.shift_r: "shift",
    keyboard.Key.ctrl: "ctrl", keyboard.Key.ctrl_l: "ctrl", keyboard.Key.ctrl_r: "ctrl",
    keyboard.Key.alt: "alt", keyboard.Key.alt_l: "alt", keyboard.Key.alt_r: "alt",
    keyboard.Key.cmd: "cmd", keyboard.Key.cmd_r: "cmd",
}


def _pick_group(key) -> str:
    if isinstance(key, keyboard.Key):
        if key == keyboard.Key.space:
            return "space"
        if key == keyboard.Key.enter:
            return "enter"
        if key in (keyboard.Key.backspace, keyboard.Key.delete):
            return "backspace"
        if key in MODIFIER_KEYS:
            return "modifier"
        return "special"
    if hasattr(key, "char") and key.char in NUMBER_CHARS:
        return "numbers"
    return "typing"


class KeyListener:
    def __init__(self, on_sound: Callable[[str], None],
                 on_mute_toggle: Callable[[], None],
                 mute_hotkey: set[str]):
        self._on_sound = on_sound
        self._on_mute_toggle = on_mute_toggle
        self._mute_hotkey = mute_hotkey
        self._held_keys: set = set()
        self._held_modifiers: set[str] = set()
        self._listener: keyboard.Listener | None = None

    def start(self):
        self._listener = keyboard.Listener(
            on_press=self._on_press,
            on_release=self._on_release,
        )
        self._listener.daemon = True
        self._listener.start()

    def stop(self):
        if self._listener:
            self._listener.stop()

    def _on_press(self, key):
        if key in self._held_keys:
            return
        self._held_keys.add(key)

        if isinstance(key, keyboard.Key) and key in _PYNPUT_TO_NAME:
            self._held_modifiers.add(_PYNPUT_TO_NAME[key])

        if self._check_hotkey(key):
            self._on_mute_toggle()
            return

        group = _pick_group(key)
        threading.Thread(target=self._on_sound, args=(group,), daemon=True).start()

    def _on_release(self, key):
        self._held_keys.discard(key)
        if isinstance(key, keyboard.Key) and key in _PYNPUT_TO_NAME:
            self._held_modifiers.discard(_PYNPUT_TO_NAME[key])

    def _check_hotkey(self, key) -> bool:
        char = None
        if hasattr(key, "char") and key.char:
            char = key.char.lower()

        current = set(self._held_modifiers)
        if char:
            current.add(char)

        return current == self._mute_hotkey
