import platform
import sys
from pathlib import Path

import yaml

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
_DEFAULT_CONFIG = _PROJECT_ROOT / "config.default.yaml"
_USER_CONFIG = _PROJECT_ROOT / "config.yaml"


def _deep_merge(base: dict, override: dict) -> dict:
    merged = base.copy()
    for key, value in override.items():
        if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def _parse_hotkey(raw: str) -> set[str]:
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
    def __init__(self):
        raw = self._load()
        self.sounds_dir = Path(raw["sounds_dir"]).expanduser().resolve()
        self.volume_min = float(raw.get("volume_min", 0.3))
        self.volume_max = float(raw.get("volume_max", 0.6))
        self.mute_hotkey = _parse_hotkey(raw.get("mute_hotkey", "cmd+shift+m"))
        self.mappings: dict[str, list[str]] = raw.get("mappings", {})

    def _load(self) -> dict:
        with open(_DEFAULT_CONFIG) as f:
            base = yaml.safe_load(f)
        if _USER_CONFIG.exists():
            with open(_USER_CONFIG) as f:
                overrides = yaml.safe_load(f) or {}
            return _deep_merge(base, overrides)
        return base
