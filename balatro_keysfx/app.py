from .config import Config
from .sound_engine import SoundEngine
from .key_listener import KeyListener
from .tray import TrayApp


def main():
    config = Config()

    print(f"[balatro-keysfx] Sound dir: {config.sounds_dir}")
    print(f"[balatro-keysfx] Mute hotkey: {'+'.join(sorted(config.mute_hotkey))}")

    engine = SoundEngine(
        sounds_dir=config.sounds_dir,
        mappings=config.mappings,
        volume_min=config.volume_min,
        volume_max=config.volume_max,
    )
    engine.load_all()
    print("[balatro-keysfx] All sounds loaded.")

    tray: TrayApp | None = None

    def on_mute_toggle():
        muted = engine.toggle_mute()
        state = "MUTED" if muted else "ACTIVE"
        print(f"[balatro-keysfx] {state}")
        if tray:
            tray.update_icon()

    def on_quit():
        listener.stop()
        engine.shutdown()
        print("[balatro-keysfx] Quit.")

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
        is_muted=lambda: engine.muted,
    )

    # pystray.run() blocks on the main thread (required on macOS)
    tray.run()


if __name__ == "__main__":
    main()
