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

## Requirements

- Python 3.10+
- A copy of [Balatro](https://www.playbalatro.com/) (sound files are not included — they are copyrighted)

## Installation

```bash
git clone https://github.com/ForkBomb20/balatro-keys-sfx.git
cd balatro-keys-sfx
pip install -r requirements.txt
```

## Usage

```bash
python -m balatro_keysfx
```

On first run, the setup wizard will help you locate your Balatro installation and set up the sound files.

After setup, the app runs as a system tray icon:
- **Green circle** = active
- **Red circle** = muted
- Right-click for menu: Settings, Mute/Unmute, Quit

### macOS Note

macOS requires **Input Monitoring** permission for the terminal or app running this script. Go to **System Settings > Privacy & Security > Input Monitoring** and add your terminal app.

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

## Legal

This project does **not** include any Balatro game assets. Sound files are copyrighted by [LocalThunk](https://www.playbalatro.com/). You must own a copy of Balatro and extract the sound files yourself. The setup wizard automates this from your local installation.
