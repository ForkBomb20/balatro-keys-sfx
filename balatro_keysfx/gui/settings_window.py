"""Main settings window — mappings, profiles, volume, hotkey, startup."""

import tkinter as tk
from tkinter import ttk, messagebox
from collections.abc import Callable

from ..profiles import (
    Profile, KEY_GROUPS, save_profile, load_profile, delete_profile,
    list_profiles, get_default_profile, load_active_profile,
    set_active_profile_name, get_active_profile_name,
)
from ..finder import SOUND_FILES, get_sounds_dir
from ..startup import is_in_startup, add_to_startup, remove_from_startup


class SettingsWindow:
    def __init__(self, on_profile_changed: Callable[[Profile], None],
                 is_muted: Callable[[], bool],
                 on_toggle_mute: Callable[[], None]):
        self._on_profile_changed = on_profile_changed
        self._is_muted = is_muted
        self._on_toggle_mute = on_toggle_mute
        self._root: tk.Toplevel | None = None
        self._profile = load_active_profile()
        self._mapping_lists: dict[str, tk.Listbox] = {}

    def show(self):
        if self._root and self._root.winfo_exists():
            self._root.lift()
            return

        self._root = tk.Toplevel()
        self._root.title("Balatro KeySFX — Settings")
        self._root.geometry("600x500")
        self._root.minsize(500, 400)

        self._profile = load_active_profile()
        self._build_ui()

    def _build_ui(self):
        top = tk.Frame(self._root, padx=10, pady=5)
        top.pack(fill="x")

        status_text = "MUTED" if self._is_muted() else "ACTIVE"
        self._status_label = tk.Label(top, text=f"Status: {status_text}",
                                       font=("TkDefaultFont", 11, "bold"))
        self._status_label.pack(side="left")

        tk.Button(top, text="Toggle Mute", command=self._toggle_mute).pack(side="right")

        sep = ttk.Separator(self._root, orient="horizontal")
        sep.pack(fill="x", padx=10)

        notebook = ttk.Notebook(self._root)
        notebook.pack(fill="both", expand=True, padx=10, pady=5)

        mappings_tab = tk.Frame(notebook)
        profiles_tab = tk.Frame(notebook)
        settings_tab = tk.Frame(notebook)

        notebook.add(mappings_tab, text="  Mappings  ")
        notebook.add(profiles_tab, text="  Profiles  ")
        notebook.add(settings_tab, text="  Settings  ")

        self._build_mappings_tab(mappings_tab)
        self._build_profiles_tab(profiles_tab)
        self._build_settings_tab(settings_tab)

    def _toggle_mute(self):
        self._on_toggle_mute()
        status_text = "MUTED" if self._is_muted() else "ACTIVE"
        self._status_label.config(text=f"Status: {status_text}")

    # --- Mappings Tab ---

    def _build_mappings_tab(self, parent):
        tk.Label(parent, text="Assign sounds to key groups. Select a group, then add/remove sounds.",
                 anchor="w").pack(fill="x", padx=10, pady=(10, 5))

        paned = tk.PanedWindow(parent, orient="horizontal")
        paned.pack(fill="both", expand=True, padx=10, pady=5)

        left = tk.Frame(paned)
        paned.add(left, minsize=150)

        tk.Label(left, text="Key Groups", font=("TkDefaultFont", 10, "bold")).pack(anchor="w")
        self._group_listbox = tk.Listbox(left, exportselection=False)
        self._group_listbox.pack(fill="both", expand=True)
        for g in KEY_GROUPS:
            self._group_listbox.insert("end", g)
        self._group_listbox.bind("<<ListboxSelect>>", self._on_group_select)

        right = tk.Frame(paned)
        paned.add(right, minsize=300)

        tk.Label(right, text="Assigned Sounds", font=("TkDefaultFont", 10, "bold")).pack(anchor="w")
        self._assigned_listbox = tk.Listbox(right, selectmode="extended")
        self._assigned_listbox.pack(fill="both", expand=True)

        btn_frame = tk.Frame(right)
        btn_frame.pack(fill="x", pady=5)

        tk.Button(btn_frame, text="Add Sound...", command=self._add_sound).pack(side="left", padx=2)
        tk.Button(btn_frame, text="Remove Selected", command=self._remove_sound).pack(side="left", padx=2)

        tk.Label(right, text="Available Sounds", font=("TkDefaultFont", 10, "bold")).pack(
            anchor="w", pady=(10, 0))
        self._available_listbox = tk.Listbox(right, selectmode="extended", height=6)
        self._available_listbox.pack(fill="x")
        for f in sorted(SOUND_FILES):
            self._available_listbox.insert("end", f)

        bottom = tk.Frame(parent)
        bottom.pack(fill="x", padx=10, pady=5)
        tk.Button(bottom, text="Save Mappings to Profile",
                  command=self._save_current_mappings).pack(side="right")

        self._group_listbox.select_set(0)
        self._on_group_select(None)

    def _on_group_select(self, event):
        sel = self._group_listbox.curselection()
        if not sel:
            return
        group = KEY_GROUPS[sel[0]]
        self._assigned_listbox.delete(0, "end")
        for f in self._profile.mappings.get(group, []):
            self._assigned_listbox.insert("end", f)

    def _add_sound(self):
        group_sel = self._group_listbox.curselection()
        if not group_sel:
            return
        group = KEY_GROUPS[group_sel[0]]

        avail_sel = self._available_listbox.curselection()
        if not avail_sel:
            return

        for idx in avail_sel:
            filename = self._available_listbox.get(idx)
            if filename not in self._profile.mappings.get(group, []):
                self._profile.mappings.setdefault(group, []).append(filename)

        self._on_group_select(None)

    def _remove_sound(self):
        group_sel = self._group_listbox.curselection()
        if not group_sel:
            return
        group = KEY_GROUPS[group_sel[0]]

        assigned_sel = self._assigned_listbox.curselection()
        if not assigned_sel:
            return

        to_remove = [self._assigned_listbox.get(i) for i in assigned_sel]
        self._profile.mappings[group] = [
            f for f in self._profile.mappings.get(group, []) if f not in to_remove
        ]
        self._on_group_select(None)

    def _save_current_mappings(self):
        save_profile(self._profile)
        set_active_profile_name(self._profile.name)
        self._on_profile_changed(self._profile)
        messagebox.showinfo("Saved", f"Profile '{self._profile.name}' saved and activated.")

    # --- Profiles Tab ---

    def _build_profiles_tab(self, parent):
        top = tk.Frame(parent, padx=10, pady=10)
        top.pack(fill="x")

        tk.Label(top, text=f"Active profile: ", anchor="w").pack(side="left")
        self._active_label = tk.Label(top, text=self._profile.name,
                                       font=("TkDefaultFont", 10, "bold"))
        self._active_label.pack(side="left")

        list_frame = tk.Frame(parent, padx=10)
        list_frame.pack(fill="both", expand=True)

        tk.Label(list_frame, text="Saved Profiles").pack(anchor="w")
        self._profile_listbox = tk.Listbox(list_frame, exportselection=False)
        self._profile_listbox.pack(fill="both", expand=True)
        self._refresh_profile_list()

        btn_frame = tk.Frame(parent, padx=10, pady=10)
        btn_frame.pack(fill="x")

        tk.Button(btn_frame, text="Load", command=self._load_profile).pack(side="left", padx=2)
        tk.Button(btn_frame, text="Save As New...", command=self._save_as_new).pack(side="left", padx=2)
        tk.Button(btn_frame, text="Delete", command=self._delete_profile).pack(side="left", padx=2)

    def _refresh_profile_list(self):
        self._profile_listbox.delete(0, "end")
        for name in list_profiles():
            self._profile_listbox.insert("end", name)

    def _load_profile(self):
        sel = self._profile_listbox.curselection()
        if not sel:
            return
        name = self._profile_listbox.get(sel[0])
        profile = load_profile(name)
        if profile:
            self._profile = profile
            set_active_profile_name(name)
            self._active_label.config(text=name)
            self._on_profile_changed(profile)
            self._on_group_select(None)

    def _save_as_new(self):
        dialog = tk.Toplevel(self._root)
        dialog.title("Save Profile As")
        dialog.geometry("300x100")
        dialog.transient(self._root)
        dialog.grab_set()

        tk.Label(dialog, text="Profile name:").pack(padx=10, pady=(10, 0), anchor="w")
        entry = tk.Entry(dialog, width=30)
        entry.pack(padx=10, pady=5)
        entry.focus_set()

        def save():
            name = entry.get().strip()
            if not name:
                return
            new_profile = Profile(
                name=name,
                mappings=dict(self._profile.mappings),
                volume_min=self._profile.volume_min,
                volume_max=self._profile.volume_max,
                mute_hotkey=self._profile.mute_hotkey,
            )
            save_profile(new_profile)
            self._profile = new_profile
            set_active_profile_name(name)
            self._active_label.config(text=name)
            self._refresh_profile_list()
            self._on_profile_changed(new_profile)
            dialog.destroy()

        tk.Button(dialog, text="Save", command=save).pack(pady=5)
        entry.bind("<Return>", lambda e: save())

    def _delete_profile(self):
        sel = self._profile_listbox.curselection()
        if not sel:
            return
        name = self._profile_listbox.get(sel[0])
        if name == "Default":
            messagebox.showwarning("Cannot delete", "The Default profile cannot be deleted.")
            return
        if messagebox.askyesno("Delete profile", f"Delete profile '{name}'?"):
            delete_profile(name)
            self._refresh_profile_list()
            if get_active_profile_name() == name:
                set_active_profile_name("Default")
                self._profile = load_active_profile()
                self._active_label.config(text=self._profile.name)
                self._on_profile_changed(self._profile)

    # --- Settings Tab ---

    def _build_settings_tab(self, parent):
        frame = tk.Frame(parent, padx=15, pady=15)
        frame.pack(fill="both", expand=True)

        tk.Label(frame, text="Volume Range", font=("TkDefaultFont", 10, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 5))

        tk.Label(frame, text="Min:").grid(row=1, column=0, sticky="w")
        self._vol_min = tk.Scale(frame, from_=0.0, to=1.0, resolution=0.05,
                                  orient="horizontal", length=200)
        self._vol_min.set(self._profile.volume_min)
        self._vol_min.grid(row=1, column=1, sticky="w")

        tk.Label(frame, text="Max:").grid(row=2, column=0, sticky="w")
        self._vol_max = tk.Scale(frame, from_=0.0, to=1.0, resolution=0.05,
                                  orient="horizontal", length=200)
        self._vol_max.set(self._profile.volume_max)
        self._vol_max.grid(row=2, column=1, sticky="w")

        tk.Label(frame, text="Mute Hotkey", font=("TkDefaultFont", 10, "bold")).grid(
            row=3, column=0, columnspan=2, sticky="w", pady=(20, 5))

        self._hotkey_entry = tk.Entry(frame, width=25)
        self._hotkey_entry.insert(0, self._profile.mute_hotkey)
        self._hotkey_entry.grid(row=4, column=0, columnspan=2, sticky="w")
        tk.Label(frame, text="(e.g. cmd+shift+m or ctrl+shift+m)").grid(
            row=5, column=0, columnspan=2, sticky="w")

        tk.Label(frame, text="Startup", font=("TkDefaultFont", 10, "bold")).grid(
            row=6, column=0, columnspan=2, sticky="w", pady=(20, 5))

        self._startup_var = tk.BooleanVar(value=is_in_startup())
        tk.Checkbutton(frame, text="Launch at login", variable=self._startup_var).grid(
            row=7, column=0, columnspan=2, sticky="w")

        tk.Button(frame, text="Apply Settings", command=self._apply_settings).grid(
            row=8, column=0, columnspan=2, sticky="w", pady=(20, 0))

    def _apply_settings(self):
        self._profile.volume_min = self._vol_min.get()
        self._profile.volume_max = self._vol_max.get()
        self._profile.mute_hotkey = self._hotkey_entry.get().strip()

        save_profile(self._profile)
        self._on_profile_changed(self._profile)

        if self._startup_var.get():
            add_to_startup()
        else:
            remove_from_startup()

        messagebox.showinfo("Applied", "Settings saved.")
