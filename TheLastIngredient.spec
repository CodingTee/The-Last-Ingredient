# -*- mode: python ; coding: utf-8 -*-
"""Cross-platform PyInstaller --onedir spec for The Last Ingredient (Windows & macOS)."""
import sys
from pathlib import Path
from PyInstaller.utils.hooks import collect_all, collect_submodules

ROOT = Path(SPECPATH)

# Collect all bundled package resources, binaries, and hidden imports for arcade & pyglet
arcade_datas, arcade_binaries, arcade_hidden = collect_all("arcade")
pyglet_datas, pyglet_binaries, pyglet_hidden = collect_all("pyglet")

# Ensure every lazy-imported scene and core module is always included
project_hidden = collect_submodules("core") + collect_submodules("scenes")

datas = [
    (str(ROOT / "assets"), "assets"),
] + arcade_datas + pyglet_datas

binaries = arcade_binaries + pyglet_binaries
hiddenimports = list(dict.fromkeys(project_hidden + arcade_hidden + pyglet_hidden))

a = Analysis(
    [str(ROOT / "main.py")],
    pathex=[str(ROOT)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["tkinter", "matplotlib", "scipy", "pandas", "pytest", "IPython"],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="TheLastIngredient",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="TheLastIngredient",
)

if sys.platform == "darwin":
    app = BUNDLE(
        coll,
        name="TheLastIngredient.app",
        icon=None,
        bundle_identifier="com.thelastingredient.game",
        info_plist={
            "CFBundleName": "The Last Ingredient",
            "CFBundleDisplayName": "The Last Ingredient",
            "CFBundleShortVersionString": "1.0.0",
            "NSHighResolutionCapable": True,
        },
    )
