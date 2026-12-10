"""Экспорт паролей в CSV (для бэкапа в читаемом виде — осторожно!)"""

from __future__ import annotations

import csv
from pathlib import Path


def export_passwords_csv(items: list[dict], dest: Path) -> None:
    dest = Path(dest)
    with dest.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["title", "username", "password", "url", "notes"],
            extrasaction="ignore",
        )
        writer.writeheader()
        for item in items:
            writer.writerow({
                "title": item.get("title", ""),
                "username": item.get("username", ""),
                "password": item.get("password", ""),
                "url": item.get("url", ""),
                "notes": item.get("notes", ""),
            })
