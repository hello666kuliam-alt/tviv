"""Настройки приложения (не секреты) — рядом с сейфом"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

DEFAULTS: dict[str, Any] = {
    "auto_lock_minutes": 5,
    "theme": "dark",
    "clipboard_clear_seconds": 30,
}


class SettingsStore:
    def __init__(self, data_dir: Path):
        self.path = data_dir / "settings.json"
        self._data = dict(DEFAULTS)
        self.load()

    def load(self) -> None:
        if self.path.exists():
            try:
                raw = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(raw, dict):
                    self._data = {**DEFAULTS, **raw}
            except Exception:
                self._data = dict(DEFAULTS)

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps(self._data, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def get(self, key: str, default: Any = None) -> Any:
        return self._data.get(key, default)

    def set(self, key: str, value: Any) -> None:
        self._data[key] = value
        self.save()

    @property
    def auto_lock_ms(self) -> int:
        minutes = int(self._data.get("auto_lock_minutes", 5))
        minutes = max(1, min(60, minutes))
        return minutes * 60 * 1000

    @property
    def clipboard_clear_ms(self) -> int:
        sec = int(self._data.get("clipboard_clear_seconds", 30))
        sec = max(5, min(300, sec))
        return sec * 1000
