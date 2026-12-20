#!/usr/bin/env python3
"""Quick proof of concept: play Balatro sound effects on every keystroke."""

import random
import threading
from pathlib import Path

import pygame
from pynput import keyboard

SOUNDS_DIR = Path.home() / "Desktop" / "Balatro_Extracted" / "good_sounds"

SOUND_GROUPS = {
    "typing": ["chips1.ogg", "chips2.ogg"],
    "numbers": [
        "voice1.ogg", "voice2.ogg", "voice3.ogg", "voice4.ogg", "voice5.ogg",
        "voice6.ogg", "voice7.ogg", "voice8.ogg", "voice9.ogg", "voice10.ogg",
        "voice11.ogg",
    ],
    "space": ["coin1.ogg", "coin2.ogg", "coin3.ogg"],
    "enter": ["tarot1.ogg"],
    "backspace": ["glass6.ogg"],
    "modifier": ["foil2.ogg", "polychrome1.ogg"],
    "special": ["multhit1.ogg", "multhit2.ogg", "glass6.ogg"],
    "combo": ["explosion_release1.ogg"],
}

NUMBER_CHARS = set("0123456789")

MODIFIER_KEYS = {
    keyboard.Key.shift, keyboard.Key.shift_r,
    keyboard.Key.ctrl, keyboard.Key.ctrl_l, keyboard.Key.ctrl_r,
    keyboard.Key.alt, keyboard.Key.alt_l, keyboard.Key.alt_r,
    keyboard.Key.cmd, keyboard.Key.cmd_r,
}

pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
pygame.mixer.set_num_channels(32)

sound_cache: dict[str, pygame.mixer.Sound] = {}


def load_sound(filename: str) -> pygame.mixer.Sound:
    if filename not in sound_cache:
        sound_cache[filename] = pygame.mixer.Sound(str(SOUNDS_DIR / filename))
    return sound_cache[filename]


def play_sound(group: str, volume: float = 0.5) -> None:
    files = SOUND_GROUPS.get(group, SOUND_GROUPS["typing"])
    sound = load_sound(random.choice(files))
    sound.set_volume(volume)
    channel = pygame.mixer.find_channel()
    if channel:
        channel.play(sound)


def pick_group(key) -> str:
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


held_keys: set = set()


def on_press(key):
    if key in held_keys:
        return
    held_keys.add(key)

    group = pick_group(key)
    volume = random.uniform(0.3, 0.6)
    threading.Thread(target=play_sound, args=(group, volume), daemon=True).start()


def on_release(key):
    held_keys.discard(key)
    if key == keyboard.Key.esc:
        print("\n[balatro-keysfx] ESC pressed — exiting.")
        return False


def main():
    print("=" * 50)
    print("  BALATRO KEY SFX — Proof of Concept")
    print("=" * 50)
    print(f"  Sound dir : {SOUNDS_DIR}")
    print(f"  Sounds    : {sum(len(v) for v in SOUND_GROUPS.values())} mapped across {len(SOUND_GROUPS)} groups")
    print()
    print("  Mapping:")
    print("    Letters         → chips sounds")
    print("    Numbers         → voice sounds")
    print("    Space           → coin sounds")
    print("    Enter           → tarot sound")
    print("    Backspace       → crumple sound")
    print("    Modifiers       → foil & polychrome")
    print("    Other keys      → multhit & glass")
    print()
    print("  Press ESC to quit.")
    print("=" * 50)

    # Pre-load all sounds
    for group_files in SOUND_GROUPS.values():
        for f in group_files:
            load_sound(f)
    print("  All sounds loaded. Start typing!\n")

    with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
        listener.join()

    pygame.mixer.quit()
    print("Done.")


if __name__ == "__main__":
    main()
