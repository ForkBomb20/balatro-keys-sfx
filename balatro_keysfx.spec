# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for Balatro KeySFX."""

import platform

block_cipher = None

a = Analysis(
    ['balatro_keysfx/__main__.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('config.default.yaml', '.'),
    ],
    hiddenimports=[
        'pynput.keyboard._darwin',
        'pynput.keyboard._win32',
        'pynput._util.darwin',
        'pynput._util.win32',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe_name = 'BalatroKeySFX'

if platform.system() == 'Darwin':
    # macOS: onedir mode for .app bundle (onefile + BUNDLE is deprecated)
    exe = EXE(
        pyz,
        a.scripts,
        [],
        exclude_binaries=True,
        name=exe_name,
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=True,
        console=False,
        disable_windowed_traceback=False,
    )
    coll = COLLECT(
        exe,
        a.binaries,
        a.zipfiles,
        a.datas,
        strip=False,
        upx=True,
        name=exe_name,
    )
    app = BUNDLE(
        coll,
        name=f'{exe_name}.app',
        bundle_identifier='com.balatro-keysfx',
        info_plist={
            'CFBundleName': 'Balatro KeySFX',
            'CFBundleDisplayName': 'Balatro KeySFX',
            'CFBundleShortVersionString': '1.0.0',
            'LSBackgroundOnly': False,
            'LSUIElement': True,
            'NSAppleEventsUsageDescription': 'Balatro KeySFX needs accessibility access to listen for keystrokes.',
        },
    )
else:
    # Windows: onefile mode for a single .exe
    exe = EXE(
        pyz,
        a.scripts,
        a.binaries,
        a.zipfiles,
        a.datas,
        [],
        name=exe_name,
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=True,
        console=False,
        disable_windowed_traceback=False,
    )
