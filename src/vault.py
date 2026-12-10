"""
Хранилище tviv Safe
Шифрованная JSON-база на диске
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from crypto import CryptoEngine


class Vault:
    """Управляет зашифрованным хранилищем"""

    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.vault_file = data_dir / "vault.dat"
        self.meta_file = data_dir / "meta.json"
        self.crypto = CryptoEngine()
        self._data: dict[str, Any] = {
            "passwords": [],
            "notes": [],
            "files": [],
            "api_keys": [],
        }

    @property
    def is_initialized(self) -> bool:
        return self.meta_file.exists() and self.vault_file.exists()

    def create(self, master_password: str) -> None:
        """Первичное создание сейфа"""
        self.data_dir.mkdir(parents=True, exist_ok=True)

        salt = self.crypto.generate_salt()
        key = self.crypto.derive_key(master_password, salt)
        self.crypto.set_key(key)

        # Сохраняем соль (не секрет)
        meta = {"salt": salt.hex(), "version": 1}
        self.meta_file.write_text(json.dumps(meta), encoding="utf-8")

        # Пустое хранилище
        self._data = {
            "passwords": [],
            "notes": [],
            "files": [],
            "api_keys": [],
        }
        self._save()

    def unlock(self, master_password: str) -> bool:
        """Разблокировка сейфа. Возвращает True при успехе."""
        if not self.is_initialized:
            return False

        try:
            meta = json.loads(self.meta_file.read_text(encoding="utf-8"))
            salt = bytes.fromhex(meta["salt"])
            key = self.crypto.derive_key(master_password, salt)
            self.crypto.set_key(key)

            encrypted = self.vault_file.read_bytes()
            plaintext = self.crypto.decrypt(encrypted)
            self._data = json.loads(plaintext.decode("utf-8"))
            return True
        except Exception:
            self.crypto.clear_key()
            return False

    def lock(self) -> None:
        self.crypto.clear_key()
        self._data = {
            "passwords": [],
            "notes": [],
            "files": [],
            "api_keys": [],
        }

    def _save(self) -> None:
        raw = json.dumps(self._data, ensure_ascii=False, indent=2).encode("utf-8")
        encrypted = self.crypto.encrypt(raw)
        self.vault_file.write_bytes(encrypted)

    # ---------- Passwords ----------
    def add_password(self, title: str, username: str, password: str, url: str = "", notes: str = "") -> None:
        self._data["passwords"].append({
            "id": len(self._data["passwords"]) + 1,
            "title": title,
            "username": username,
            "password": password,
            "url": url,
            "notes": notes,
        })
        self._save()

    def get_passwords(self) -> list[dict]:
        return list(self._data.get("passwords", []))

    def delete_password(self, item_id: int) -> None:
        self._data["passwords"] = [p for p in self._data["passwords"] if p["id"] != item_id]
        self._save()

    # ---------- Notes ----------
    def add_note(self, title: str, content: str) -> None:
        self._data["notes"].append({
            "id": len(self._data["notes"]) + 1,
            "title": title,
            "content": content,
        })
        self._save()

    def get_notes(self) -> list[dict]:
        return list(self._data.get("notes", []))

    def delete_note(self, item_id: int) -> None:
        self._data["notes"] = [n for n in self._data["notes"] if n["id"] != item_id]
        self._save()

    # ---------- API keys ----------
    def add_api_key(self, title: str, key: str, service: str = "") -> None:
        self._data["api_keys"].append({
            "id": len(self._data["api_keys"]) + 1,
            "title": title,
            "key": key,
            "service": service,
        })
        self._save()

    def get_api_keys(self) -> list[dict]:
        return list(self._data.get("api_keys", []))

    def delete_api_key(self, item_id: int) -> None:
        self._data["api_keys"] = [k for k in self._data["api_keys"] if k["id"] != item_id]
        self._save()
