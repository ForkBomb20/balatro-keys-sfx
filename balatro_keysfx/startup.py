"""Add/remove app from system startup."""

import platform
import sys
from pathlib import Path

_APP_NAME = "BalatroKeySFX"


def _get_launch_command() -> str:
    return f'"{sys.executable}" -m balatro_keysfx --background'


def is_in_startup() -> bool:
    system = platform.system()
    if system == "Darwin":
        plist = Path.home() / "Library" / "LaunchAgents" / f"com.balatro-keysfx.plist"
        return plist.exists()
    elif system == "Windows":
        try:
            import winreg
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Run",
                0, winreg.KEY_READ,
            )
            try:
                winreg.QueryValueEx(key, _APP_NAME)
                return True
            except FileNotFoundError:
                return False
            finally:
                winreg.CloseKey(key)
        except Exception:
            return False
    return False


def add_to_startup():
    system = platform.system()
    if system == "Darwin":
        _add_macos()
    elif system == "Windows":
        _add_windows()


def remove_from_startup():
    system = platform.system()
    if system == "Darwin":
        _remove_macos()
    elif system == "Windows":
        _remove_windows()


def _add_macos():
    plist_path = Path.home() / "Library" / "LaunchAgents" / "com.balatro-keysfx.plist"
    plist_path.parent.mkdir(parents=True, exist_ok=True)
    python = sys.executable
    plist_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
  "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.balatro-keysfx</string>
    <key>ProgramArguments</key>
    <array>
        <string>{python}</string>
        <string>-m</string>
        <string>balatro_keysfx</string>
        <string>--background</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <false/>
</dict>
</plist>
"""
    plist_path.write_text(plist_content)


def _remove_macos():
    plist_path = Path.home() / "Library" / "LaunchAgents" / "com.balatro-keysfx.plist"
    if plist_path.exists():
        plist_path.unlink()


def _add_windows():
    try:
        import winreg
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run",
            0, winreg.KEY_SET_VALUE,
        )
        winreg.SetValueEx(key, _APP_NAME, 0, winreg.REG_SZ, _get_launch_command())
        winreg.CloseKey(key)
    except Exception:
        pass


def _remove_windows():
    try:
        import winreg
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run",
            0, winreg.KEY_SET_VALUE,
        )
        try:
            winreg.DeleteValue(key, _APP_NAME)
        except FileNotFoundError:
            pass
        winreg.CloseKey(key)
    except Exception:
        pass
