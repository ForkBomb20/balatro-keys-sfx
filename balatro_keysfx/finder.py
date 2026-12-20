"""Locate Balatro installation and extract sound files."""

import platform
import shutil
from pathlib import Path

SOUND_FILES = [
    "chips1.ogg", "chips2.ogg",
    "coin1.ogg", "coin2.ogg", "coin3.ogg", "coin6.ogg",
    "crumple1.ogg",
    "explosion_release1.ogg",
    "foil2.ogg",
    "glass6.ogg",
    "multhit1.ogg", "multhit2.ogg",
    "polychrome1.ogg",
    "tarot1.ogg",
    "voice1.ogg", "voice2.ogg", "voice3.ogg", "voice4.ogg", "voice5.ogg",
    "voice6.ogg", "voice7.ogg", "voice8.ogg", "voice9.ogg", "voice10.ogg",
    "voice11.ogg",
]


def _steam_library_folders() -> list[Path]:
    system = platform.system()
    candidates = []
    if system == "Darwin":
        candidates.append(Path.home() / "Library" / "Application Support" / "Steam")
    elif system == "Windows":
        candidates.append(Path("C:/Program Files (x86)/Steam"))
        candidates.append(Path("C:/Program Files/Steam"))
        for letter in "DEFGH":
            candidates.append(Path(f"{letter}:/SteamLibrary"))
            candidates.append(Path(f"{letter}:/Steam"))
    folders = []
    for c in candidates:
        if c.exists():
            folders.append(c)
        libraryfolders = c / "steamapps" / "libraryfolders.vdf"
        if libraryfolders.exists():
            try:
                text = libraryfolders.read_text()
                for line in text.splitlines():
                    line = line.strip()
                    if '"path"' in line:
                        parts = line.split('"')
                        if len(parts) >= 4:
                            p = Path(parts[3])
                            if p.exists() and p not in folders:
                                folders.append(p)
            except Exception:
                pass
    return folders


def find_balatro_sounds() -> Path | None:
    for lib in _steam_library_folders():
        sounds_dir = lib / "steamapps" / "common" / "Balatro" / "resources" / "sounds"
        if sounds_dir.is_dir() and _has_sounds(sounds_dir):
            return sounds_dir
        sounds_dir2 = lib / "steamapps" / "common" / "Balatro" / "sounds"
        if sounds_dir2.is_dir() and _has_sounds(sounds_dir2):
            return sounds_dir2
        balatro_dir = lib / "steamapps" / "common" / "Balatro"
        if balatro_dir.is_dir():
            for ogg in balatro_dir.rglob("chips1.ogg"):
                parent = ogg.parent
                if _has_sounds(parent):
                    return parent
    return None


def _has_sounds(directory: Path) -> bool:
    found = sum(1 for f in SOUND_FILES if (directory / f).exists())
    return found >= 10


def copy_sounds(source: Path, dest: Path) -> list[str]:
    dest.mkdir(parents=True, exist_ok=True)
    copied = []
    for name in SOUND_FILES:
        src = source / name
        if src.exists():
            shutil.copy2(src, dest / name)
            copied.append(name)
    return copied


def get_app_data_dir() -> Path:
    system = platform.system()
    if system == "Darwin":
        base = Path.home() / "Library" / "Application Support"
    elif system == "Windows":
        base = Path(Path.home(), "AppData", "Roaming")
    else:
        base = Path.home() / ".config"
    app_dir = base / "balatro-keysfx"
    app_dir.mkdir(parents=True, exist_ok=True)
    return app_dir


def get_sounds_dir() -> Path:
    return get_app_data_dir() / "sounds"


def get_profiles_dir() -> Path:
    d = get_app_data_dir() / "profiles"
    d.mkdir(parents=True, exist_ok=True)
    return d


def is_setup_done() -> bool:
    sounds = get_sounds_dir()
    return sounds.is_dir() and _has_sounds(sounds)
