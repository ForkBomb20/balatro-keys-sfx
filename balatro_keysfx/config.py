"""Config — now profile-based. This module bridges the old Config interface
with the new profile system so the sound engine and key listener don't change."""

import platform
from pathlib import Path

from .finder import get_sounds_dir
from .profiles import Profile, load_active_profile


def parse_hotkey(raw: str) -> set[str]:
    parts = {p.strip().lower() for p in raw.split("+")}
    is_mac = platform.system() == "Darwin"
    normalized = set()
    for p in parts:
        if p == "cmd" and not is_mac:
            normalized.add("ctrl")
        elif p == "ctrl" and is_mac:
            normalized.add("ctrl")
        else:
            normalized.add(p)
    return normalized


class Config:
    def __init__(self, profile: Profile | None = None):
        if profile is None:
            profile = load_active_profile()
        self.sounds_dir = get_sounds_dir()
        self.volume_min = profile.volume_min
        self.volume_max = profile.volume_max
        self.mute_hotkey = parse_hotkey(profile.mute_hotkey)
        self.mappings = profile.mappings

    @classmethod
    def from_profile(cls, profile: Profile) -> "Config":
        return cls(profile=profile)
