"""First-run setup wizard — finds Balatro sounds and copies them to app data."""

import threading
import tkinter as tk
from tkinter import filedialog
from pathlib import Path

from ..finder import find_balatro_sounds, copy_sounds, get_sounds_dir, SOUND_FILES


class SetupWizard:
    def __init__(self, on_complete: callable):
        self._on_complete = on_complete
        self._root = tk.Tk()
        self._root.title("Balatro KeySFX — Setup")
        self._root.geometry("500x350")
        self._root.resizable(False, False)

        self._frame = tk.Frame(self._root, padx=20, pady=20)
        self._frame.pack(fill="both", expand=True)

        self._show_welcome()

    def run(self):
        self._root.mainloop()

    def _clear(self):
        for widget in self._frame.winfo_children():
            widget.destroy()

    def _show_welcome(self):
        self._clear()
        tk.Label(self._frame, text="Balatro KeySFX Setup",
                 font=("TkDefaultFont", 16, "bold")).pack(pady=(0, 15))

        tk.Label(self._frame, text=(
            "This app plays Balatro sound effects when you type.\n\n"
            "Sound files are not included with this app — they are\n"
            "copyrighted by LocalThunk. You need a copy of Balatro\n"
            "installed on this computer.\n\n"
            "The wizard will try to find your Balatro installation\n"
            "automatically, or you can point to the sounds manually."
        ), justify="left").pack(pady=(0, 20))

        tk.Button(self._frame, text="Find Balatro Automatically",
                  command=self._auto_find, width=30).pack(pady=5)
        tk.Button(self._frame, text="Browse for Sound Files...",
                  command=self._manual_browse, width=30).pack(pady=5)

    def _auto_find(self):
        self._clear()
        tk.Label(self._frame, text="Searching...",
                 font=("TkDefaultFont", 12)).pack(pady=20)
        progress = tk.Label(self._frame, text="Looking in Steam library folders...")
        progress.pack()

        def search():
            result = find_balatro_sounds()
            self._root.after(0, lambda: self._handle_search_result(result))

        threading.Thread(target=search, daemon=True).start()

    def _handle_search_result(self, found: Path | None):
        if found:
            self._show_found(found)
        else:
            self._show_not_found()

    def _show_found(self, path: Path):
        self._clear()
        tk.Label(self._frame, text="Balatro sounds found!",
                 font=("TkDefaultFont", 14, "bold")).pack(pady=(0, 10))

        tk.Label(self._frame, text="Location:").pack(anchor="w")
        loc = tk.Entry(self._frame, width=60)
        loc.insert(0, str(path))
        loc.config(state="readonly")
        loc.pack(fill="x", pady=(0, 5))

        count = sum(1 for f in SOUND_FILES if (path / f).exists())
        tk.Label(self._frame, text=f"Found {count} of {len(SOUND_FILES)} sound files.").pack(
            anchor="w", pady=(0, 15))

        tk.Button(self._frame, text="Copy sounds and continue",
                  command=lambda: self._do_copy(path), width=30).pack(pady=5)
        tk.Button(self._frame, text="Choose a different folder...",
                  command=self._manual_browse, width=30).pack(pady=5)

    def _show_not_found(self):
        self._clear()
        tk.Label(self._frame, text="Balatro not found",
                 font=("TkDefaultFont", 14, "bold")).pack(pady=(0, 10))
        tk.Label(self._frame, text=(
            "Could not automatically find Balatro's sound files.\n\n"
            "Please browse to the folder containing the .ogg sound\n"
            "files from your Balatro installation."
        ), justify="left").pack(pady=(0, 15))

        tk.Button(self._frame, text="Browse for Sound Files...",
                  command=self._manual_browse, width=30).pack(pady=5)
        tk.Button(self._frame, text="Try again",
                  command=self._auto_find, width=30).pack(pady=5)

    def _manual_browse(self):
        path = filedialog.askdirectory(title="Select folder containing Balatro .ogg sound files")
        if not path:
            return
        path = Path(path)
        count = sum(1 for f in SOUND_FILES if (path / f).exists())
        if count == 0:
            self._clear()
            tk.Label(self._frame, text="No sound files found",
                     font=("TkDefaultFont", 14, "bold")).pack(pady=(0, 10))
            tk.Label(self._frame, text=(
                f"The selected folder doesn't contain any recognized\n"
                f"Balatro sound files (.ogg).\n\n"
                f"Path: {path}"
            ), justify="left").pack(pady=(0, 15))
            tk.Button(self._frame, text="Try again...",
                      command=self._manual_browse, width=30).pack(pady=5)
            tk.Button(self._frame, text="Back to start",
                      command=self._show_welcome, width=30).pack(pady=5)
        else:
            self._show_found(path)

    def _do_copy(self, source: Path):
        self._clear()
        tk.Label(self._frame, text="Copying sound files...",
                 font=("TkDefaultFont", 12)).pack(pady=20)

        dest = get_sounds_dir()

        def do_it():
            copied = copy_sounds(source, dest)
            self._root.after(0, lambda: self._show_done(len(copied)))

        threading.Thread(target=do_it, daemon=True).start()

    def _show_done(self, count: int):
        self._clear()
        tk.Label(self._frame, text="Setup complete!",
                 font=("TkDefaultFont", 16, "bold")).pack(pady=(0, 15))
        tk.Label(self._frame, text=(
            f"Copied {count} sound files.\n\n"
            f"Sounds stored in:\n{get_sounds_dir()}\n\n"
            "The app will now start. Look for the green circle\n"
            "in your menu bar / system tray."
        ), justify="left").pack(pady=(0, 20))

        tk.Button(self._frame, text="Launch Balatro KeySFX",
                  command=self._finish, width=30).pack(pady=5)

    def _finish(self):
        self._root.destroy()
        self._on_complete()
