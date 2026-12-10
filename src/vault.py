"""
Хранилище tviv Safe
Шифрованная JSON-база на диске
"""

from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Any

try:
    from crypto import CryptoEngine
except ImportError:
    from src.crypto import CryptoEngine


def _new_id() -> str:
    return uuid.uuid4().hex[:12]


class Vault:
    """Управляет зашифрованным хранилищем"""

    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.vault_file = data_dir / "vault.dat"
        self.meta_file = data_dir / "meta.json"
        self.crypto = CryptoEngine()
        self._data: dict[str, Any] = self._empty()

    @staticmethod
    def _empty() -> dict[str, Any]:
        return {"passwords": [], "notes": [], "files": [], "api_keys": []}

    @property
    def is_initialized(self) -> bool:
        return self.meta_file.exists() and self.vault_file.exists()

    def create(self, master_password: str) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        salt = self.crypto.generate_salt()
        key = self.crypto.derive_key(master_password, salt)
        self.crypto.set_key(key)
        self.meta_file.write_text(
            json.dumps({"salt": salt.hex(), "version": 2}), encoding="utf-8"
        )
        self._data = self._empty()
        self._save()

    def unlock(self, master_password: str) -> bool:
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
            for section in ("passwords", "notes", "api_keys", "files"):
                self._data.setdefault(section, [])
            return True
        except Exception:
            self.crypto.clear_key()
            return False

    def lock(self) -> None:
        self.crypto.clear_key()
        self._data = self._empty()

    def _save(self) -> None:
        raw = json.dumps(self._data, ensure_ascii=False, indent=2).encode("utf-8")
        self.vault_file.write_bytes(self.crypto.encrypt(raw))

    def counts(self) -> dict[str, int]:
        return {
            "passwords": len(self._data.get("passwords", [])),
            "notes": len(self._data.get("notes", [])),
            "api_keys": len(self._data.get("api_keys", [])),
        }

    # ---- passwords ----
    def add_password(
        self, title: str, username: str, password: str, url: str = "", notes: str = ""
    ) -> None:
        self._data["passwords"].append({
            "id": _new_id(),
            "title": title,
            "username": username,
            "password": password,
            "url": url,
            "notes": notes,
        })
        self._save()

    def update_password(self, item_id: str, **fields: str) -> None:
        for p in self._data["passwords"]:
            if str(p["id"]) == str(item_id):
                for k, v in fields.items():
                    if k in ("title", "username", "password", "url", "notes"):
                        p[k] = v
                self._save()
                return

    def get_passwords(self, query: str = "") -> list[dict]:
        items = list(self._data.get("passwords", []))
        q = query.strip().lower()
        if not q:
            return items
        return [
            p for p in items
            if q in (p.get("title") or "").lower()
            or q in (p.get("username") or "").lower()
            or q in (p.get("url") or "").lower()
        ]

    def get_password(self, item_id: str) -> dict | None:
        for p in self._data.get("passwords", []):
            if str(p["id"]) == str(item_id):
                return p
        return None

    def delete_password(self, item_id: str) -> None:
        self._data["passwords"] = [
            p for p in self._data["passwords"] if str(p["id"]) != str(item_id)
        ]
        self._save()

    # ---- notes ----
    def add_note(self, title: str, content: str) -> None:
        self._data["notes"].append({
            "id": _new_id(),
            "title": title,
            "content": content,
        })
        self._save()

    def update_note(self, item_id: str, title: str, content: str) -> None:
        for n in self._data["notes"]:
            if str(n["id"]) == str(item_id):
                n["title"] = title
                n["content"] = content
                self._save()
                return

    def get_notes(self, query: str = "") -> list[dict]:
        items = list(self._data.get("notes", []))
        q = query.strip().lower()
        if not q:
            return items
        return [
            n for n in items
            if q in (n.get("title") or "").lower()
            or q in (n.get("content") or "").lower()
        ]

    def get_note(self, item_id: str) -> dict | None:
        for n in self._data.get("notes", []):
            if str(n["id"]) == str(item_id):
                return n
        return None

    def delete_note(self, item_id: str) -> None:
        self._data["notes"] = [
            n for n in self._data["notes"] if str(n["id"]) != str(item_id)
        ]
        self._save()

    # ---- api keys ----
    def add_api_key(self, title: str, key: str, service: str = "") -> None:
        self._data["api_keys"].append({
            "id": _new_id(),
            "title": title,
            "key": key,
            "service": service,
        })
        self._save()

    def update_api_key(self, item_id: str, **fields: str) -> None:
        for k in self._data["api_keys"]:
            if str(k["id"]) == str(item_id):
                for field, value in fields.items():
                    if field in ("title", "key", "service"):
                        k[field] = value
                self._save()
                return

    def get_api_keys(self, query: str = "") -> list[dict]:
        items = list(self._data.get("api_keys", []))
        q = query.strip().lower()
        if not q:
            return items
        return [
            k for k in items
            if q in (k.get("title") or "").lower()
            or q in (k.get("service") or "").lower()
        ]

    def get_api_key(self, item_id: str) -> dict | None:
        for k in self._data.get("api_keys", []):
            if str(k["id"]) == str(item_id):
                return k
        return None

    def delete_api_key(self, item_id: str) -> None:
        self._data["api_keys"] = [
            k for k in self._data["api_keys"] if str(k["id"]) != str(item_id)
        ]
        self._save()
