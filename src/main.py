"""tviv Safe entry — loads full UI from ui_main"""
from __future__ import annotations

import sys
from pathlib import Path

_SRC = Path(__file__).resolve().parent
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from ui_main import TvivSafeApp, APP_NAME, APP_VERSION


def main():
    app = TvivSafeApp()
    app.mainloop()


if __name__ == "__main__":
    main()
