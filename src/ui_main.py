"""TVIV Safe v0.5.3 — полный код desktop (Windows .exe + Linux)"""
from __future__ import annotations
import sys
from pathlib import Path

_SRC = Path(__file__).resolve().parent
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

import customtkinter as ctk
from ui_core import _CoreMixin
from ui_passwords import _PasswordMixin
from ui_rest import _RestMixin

APP_NAME, APP_VERSION = "TVIV Safe", "0.5.3"
DATA_DIR = Path.home() / ".tviv_safe"


class TvivSafeApp(_PasswordMixin, _RestMixin, _CoreMixin, ctk.CTk):
    """Полное приложение: сейф + UI. Собирается в .exe (Windows) и бинарник (Linux)."""

    pass


def main():
    TvivSafeApp().mainloop()


if __name__ == "__main__":
    main()
