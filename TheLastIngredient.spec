# -*- mode: python ; coding: utf-8 -*-
"""Cross-platform PyInstaller --onedir spec for The Last Ingredient (Windows & macOS)."""
import os
import sys
from pathlib import Path

# Prevent pyglet from opening an OpenGL shadow window or audio device during headless CI builds
os.environ.setdefault("PYGLET_SHADOW_WINDOW", "0")
os.environ.setdefault("PYGLET_AUDIO", "silent")

from PyInstaller.utils.hooks import (
    collect_data_files,
    collect_dynamic_libs,
    collect_submodules,
)

ROOT = Path(SPECPATH).resolve()

# Enumerate all local core and scenes modules directly from disk (no subprocess import)
project_hidden = (
    [f"core.{p.stem}" for p in sorted((ROOT / "core").glob("*.py")) if p.stem != "__init__"]
    + [f"scenes.{p.stem}" for p in sorted((ROOT / "scenes").glob("*.py")) if p.stem != "__init__"]
)

# Collect runtime data files and native binaries safely (without importing arcade.examples)
datas = [
    (str(ROOT / "assets"), "assets"),
]
datas += collect_data_files("arcade", subdir="resources/system")
datas += collect_data_files("pyglet")

binaries = (
    collect_dynamic_libs("arcade")
    + collect_dynamic_libs("pyglet")
    + collect_dynamic_libs("pymunk")
)

runtime_hidden = []
for pkg in (
    "arcade.gl",
    "pyglet.gl",
    "pyglet.media",
    "pyglet.image",
    "pyglet.font",
    "pyglet.window",
    "pyglet.input",
    "pyglet.text",
    "PIL",
):
    runtime_hidden += collect_submodules(pkg, on_error="ignore")

hiddenimports = list(dict.fromkeys(project_hidden + runtime_hidden + ["pymunk", "pytiled_parser"]))

a = Analysis(
    [str(ROOT / "main.py")],
    pathex=[str(ROOT)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["tkinter", "matplotlib", "scipy", "pandas", "pytest", "IPython", "arcade.examples"],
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
            "CFBundleShortVersionString": "1.0.1",
            "LSMinimumSystemVersion": "11.0",
            "NSHighResolutionCapable": True,
        },
    )
