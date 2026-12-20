"""Profile management — save/load/delete named sound mapping configurations."""

from pathlib import Path

import yaml

from .finder import get_profiles_dir

DEFAULT_MAPPINGS = {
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
}

KEY_GROUPS = ["typing", "numbers", "space", "enter", "backspace", "modifier", "special"]


class Profile:
    def __init__(self, name: str, mappings: dict[str, list[str]],
                 volume_min: float = 0.3, volume_max: float = 0.6,
                 mute_hotkey: str = "cmd+shift+m"):
        self.name = name
        self.mappings = mappings
        self.volume_min = volume_min
        self.volume_max = volume_max
        self.mute_hotkey = mute_hotkey

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "volume_min": self.volume_min,
            "volume_max": self.volume_max,
            "mute_hotkey": self.mute_hotkey,
            "mappings": self.mappings,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Profile":
        return cls(
            name=data["name"],
            mappings=data.get("mappings", dict(DEFAULT_MAPPINGS)),
            volume_min=data.get("volume_min", 0.3),
            volume_max=data.get("volume_max", 0.6),
            mute_hotkey=data.get("mute_hotkey", "cmd+shift+m"),
        )


def save_profile(profile: Profile):
    path = get_profiles_dir() / f"{profile.name}.yaml"
    with open(path, "w") as f:
        yaml.dump(profile.to_dict(), f, default_flow_style=False)


def load_profile(name: str) -> Profile | None:
    path = get_profiles_dir() / f"{name}.yaml"
    if not path.exists():
        return None
    with open(path) as f:
        data = yaml.safe_load(f)
    return Profile.from_dict(data)


def delete_profile(name: str):
    path = get_profiles_dir() / f"{name}.yaml"
    if path.exists():
        path.unlink()


def list_profiles() -> list[str]:
    return sorted(p.stem for p in get_profiles_dir().glob("*.yaml"))


def get_default_profile() -> Profile:
    return Profile(name="Default", mappings=dict(DEFAULT_MAPPINGS))


def get_active_profile_name() -> str:
    state_file = get_profiles_dir().parent / "active_profile.txt"
    if state_file.exists():
        return state_file.read_text().strip()
    return "Default"


def set_active_profile_name(name: str):
    state_file = get_profiles_dir().parent / "active_profile.txt"
    state_file.write_text(name)


def load_active_profile() -> Profile:
    name = get_active_profile_name()
    profile = load_profile(name)
    if profile is None:
        profile = get_default_profile()
        save_profile(profile)
    return profile
