"""Entry point — first-run wizard, then tray app with settings UI."""

import sys
import threading

from .config import Config
from .finder import is_setup_done, get_sounds_dir
from .profiles import Profile, load_active_profile, save_profile, get_default_profile
from .sound_engine import SoundEngine
from .key_listener import KeyListener
from .tray import TrayApp
from .gui.settings_window import SettingsWindow


def _run_app():
    profile = load_active_profile()
    config = Config.from_profile(profile)

    print(f"[balatro-keysfx] Sound dir: {config.sounds_dir}")
    print(f"[balatro-keysfx] Profile: {profile.name}")

    engine = SoundEngine(
        sounds_dir=config.sounds_dir,
        mappings=config.mappings,
        volume_min=config.volume_min,
        volume_max=config.volume_max,
    )
    engine.load_all()
    print(f"[balatro-keysfx] {len(engine._cache)} sounds loaded.")

    settings_window = SettingsWindow(
        on_profile_changed=lambda p: _apply_profile(engine, listener, p),
        is_muted=lambda: engine.muted,
        on_toggle_mute=lambda: _do_mute_toggle(engine, tray_holder),
    )

    tray_holder = [None]

    def on_mute_toggle():
        _do_mute_toggle(engine, tray_holder)

    def on_quit():
        listener.stop()
        engine.shutdown()
        print("[balatro-keysfx] Quit.")

    def on_settings():
        settings_window.show()

    listener = KeyListener(
        on_sound=engine.play,
        on_mute_toggle=on_mute_toggle,
        mute_hotkey=config.mute_hotkey,
    )
    listener.start()
    print("[balatro-keysfx] Listening for keystrokes...")

    tray = TrayApp(
        on_toggle_mute=on_mute_toggle,
        on_quit=on_quit,
        on_settings=on_settings,
        is_muted=lambda: engine.muted,
    )
    tray_holder[0] = tray

    tray.run()


def _do_mute_toggle(engine, tray_holder):
    muted = engine.toggle_mute()
    state = "MUTED" if muted else "ACTIVE"
    print(f"[balatro-keysfx] {state}")
    if tray_holder[0]:
        tray_holder[0].update_icon()


def _apply_profile(engine: SoundEngine, listener: KeyListener, profile: Profile):
    from .config import parse_hotkey
    config = Config.from_profile(profile)
    engine._mappings = config.mappings
    engine._volume_min = config.volume_min
    engine._volume_max = config.volume_max
    engine._cache.clear()
    engine.load_all()
    listener._mute_hotkey = parse_hotkey(profile.mute_hotkey)
    print(f"[balatro-keysfx] Switched to profile: {profile.name}")


def main():
    background = "--background" in sys.argv

    if not is_setup_done():
        if background:
            print("[balatro-keysfx] Sound files not set up. Run without --background first.")
            sys.exit(1)

        from .gui.wizard import SetupWizard

        def on_wizard_complete():
            if not load_active_profile():
                save_profile(get_default_profile())
            _run_app()

        wizard = SetupWizard(on_complete=on_wizard_complete)
        wizard.run()
    else:
        _run_app()


if __name__ == "__main__":
    main()
