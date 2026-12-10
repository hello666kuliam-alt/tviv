# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller build for TVIV Safe (single-file desktop app)."""

from pathlib import Path
from PyInstaller.utils.hooks import collect_all

ROOT = Path(SPECPATH).resolve()
SRC = ROOT / "src"

datas = []
binaries = []
hiddenimports = []

# CustomTkinter needs its bundled themes/fonts; cryptography and Argon2
# also contain package resources and extension modules that must ship.
for package in ("customtkinter", "cryptography", "argon2"):
    package_datas, package_binaries, package_hiddenimports = collect_all(package)
    datas += package_datas
    binaries += package_binaries
    hiddenimports += package_hiddenimports

hiddenimports += [
    "ui_main",
    "ui_core",
    "ui_passwords",
    "ui_rest",
    "vault",
    "crypto",
    "app_helpers",
    "settings_store",
    "export_csv",
    "password_gen",
    "password_strength",
]

a = Analysis(
    [str(SRC / "main.py")],
    pathex=[str(SRC)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="tviv-safe",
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
