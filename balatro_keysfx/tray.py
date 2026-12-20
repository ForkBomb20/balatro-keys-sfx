from collections.abc import Callable

from PIL import Image, ImageDraw
import pystray

_ICON_SIZE = 64
_COLOR_ACTIVE = "#4CAF50"
_COLOR_MUTED = "#F44336"


def _make_icon(muted: bool) -> Image.Image:
    color = _COLOR_MUTED if muted else _COLOR_ACTIVE
    img = Image.new("RGBA", (_ICON_SIZE, _ICON_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    margin = 4
    draw.ellipse(
        [margin, margin, _ICON_SIZE - margin, _ICON_SIZE - margin],
        fill=color,
    )
    return img


class TrayApp:
    def __init__(self, on_toggle_mute: Callable[[], None],
                 on_quit: Callable[[], None],
                 on_settings: Callable[[], None],
                 is_muted: Callable[[], bool]):
        self._on_toggle_mute = on_toggle_mute
        self._on_quit = on_quit
        self._on_settings = on_settings
        self._is_muted = is_muted
        self._icon: pystray.Icon | None = None

    def _build_menu(self) -> pystray.Menu:
        return pystray.Menu(
            pystray.MenuItem("Balatro KeySFX", None, enabled=False),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(
                lambda _: "Unmute" if self._is_muted() else "Mute",
                self._toggle,
            ),
            pystray.MenuItem("Settings...", self._open_settings),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Quit", self._quit),
        )

    def _toggle(self, icon, item):
        self._on_toggle_mute()
        icon.icon = _make_icon(self._is_muted())

    def _open_settings(self, icon, item):
        self._on_settings()

    def _quit(self, icon, item):
        icon.stop()
        self._on_quit()

    def run(self):
        self._icon = pystray.Icon(
            name="balatro-keysfx",
            icon=_make_icon(self._is_muted()),
            title="Balatro KeySFX",
            menu=self._build_menu(),
        )
        self._icon.run()

    def update_icon(self):
        if self._icon:
            self._icon.icon = _make_icon(self._is_muted())
