# Balatro KeySFX

Play Balatro sound effects on every keystroke. A cross-platform (macOS & Windows) system tray app with customizable sound mappings, profiles, and a setup wizard.

## Features

- **Keystroke sound effects** — different Balatro sounds for different key types (letters, numbers, space, enter, backspace, modifiers)
- **System tray app** — runs quietly in your menu bar / system tray
- **Global mute hotkey** — Cmd+Shift+M (macOS) / Ctrl+Shift+M (Windows)
- **Settings UI** — customize sound mappings, volume, and hotkeys without editing files
- **Profiles** — save and switch between different sound configurations
- **Setup wizard** — auto-detects your Balatro installation and sets up sound files
- **Startup option** — optionally launch at login

## Download

Grab the latest release for your platform — no Python installation needed:

- **macOS**: [BalatroKeySFX-macOS.dmg](https://github.com/ForkBomb20/balatro-keys-sfx/releases/latest)
- **Windows**: [BalatroKeySFX-Windows.zip](https://github.com/ForkBomb20/balatro-keys-sfx/releases/latest)

### Quick Start

1. Download and open the app for your platform
2. The setup wizard will find your Balatro installation and set up the sound files
3. The app appears as a colored circle in your menu bar (macOS) or system tray (Windows)
4. Start typing — every keystroke plays a Balatro sound effect
5. Right-click the tray icon for Settings, Mute, or Quit

### macOS Note

On first launch, macOS will ask you to grant **Input Monitoring** permission. Go to **System Settings > Privacy & Security > Input Monitoring** and enable it for Balatro KeySFX. You may need to restart the app after granting permission.

## Requirements

- A copy of [Balatro](https://www.playbalatro.com/) installed via Steam (sound files are copyrighted and not included)

## Development

If you want to run from source instead of using the pre-built app:

```bash
git clone https://github.com/ForkBomb20/balatro-keys-sfx.git
cd balatro-keys-sfx
pip install -r requirements.txt
python -m balatro_keysfx
```

Requires Python 3.10+ with tkinter.

### Building Locally

```bash
pip install pyinstaller
pyinstaller balatro_keysfx.spec
```

The built app will be in `dist/`.

## Sound Mappings (Default)

| Key Type | Sounds |
|----------|--------|
| Letters | chips |
| Numbers | voice |
| Space | coin |
| Enter | tarot |
| Backspace | glass |
| Modifiers (shift/cmd/ctrl) | foil & polychrome |
| Other keys | multhit & glass |

All mappings are customizable through the Settings UI.

## Legal

This project does **not** include any Balatro game assets. Sound files are copyrighted by [LocalThunk](https://www.playbalatro.com/). You must own a copy of Balatro and the setup wizard copies sound files from your local installation.
