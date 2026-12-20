import random
from pathlib import Path

import pygame


class SoundEngine:
    def __init__(self, sounds_dir: Path, mappings: dict[str, list[str]],
                 volume_min: float = 0.3, volume_max: float = 0.6):
        self._sounds_dir = sounds_dir
        self._mappings = mappings
        self._volume_min = volume_min
        self._volume_max = volume_max
        self._muted = False
        self._cache: dict[str, pygame.mixer.Sound] = {}

        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
        pygame.mixer.set_num_channels(32)

    def load_all(self):
        for files in self._mappings.values():
            for filename in files:
                self._load(filename)

    def _load(self, filename: str) -> pygame.mixer.Sound:
        if filename not in self._cache:
            self._cache[filename] = pygame.mixer.Sound(
                str(self._sounds_dir / filename)
            )
        return self._cache[filename]

    def play(self, group: str):
        if self._muted:
            return
        files = self._mappings.get(group)
        if not files:
            files = self._mappings.get("typing", [])
        if not files:
            return
        sound = self._load(random.choice(files))
        sound.set_volume(random.uniform(self._volume_min, self._volume_max))
        channel = pygame.mixer.find_channel()
        if channel:
            channel.play(sound)

    @property
    def muted(self) -> bool:
        return self._muted

    def toggle_mute(self) -> bool:
        self._muted = not self._muted
        return self._muted

    def shutdown(self):
        pygame.mixer.quit()
