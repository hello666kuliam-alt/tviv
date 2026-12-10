"""
Хранилище tviv Safe
Шифрованная JSON-база на диске
"""

from __future__ import annotations

import json
import shutil
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    from crypto import CryptoEngine
except ImportError:
    from src.crypto import CryptoEngine


def _new_id() -> str:
    return uuid.uuid4().hex[:12]


def _sorted_passwords(items: list[dict]) -> list[dict]:
    # избранные сверху, потом по названию
    return sorted(
        items,
        key=lambda x: (0 if x.get("favorite") else 1, (x.get("title") or "").lower()),
    )


def _sorted_by_title(items: list[dict]) -> list[dict]:
    return sorted(items, key=lambda x: (x.get("title") or "").lower())


class Vault:
    """Управляет зашифрованным хранилищем"""

    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.vault_file = data_dir / "vault.dat"
        self.meta_file = data_dir / "meta.json"
        self.files_dir = data_dir / "files"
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
        self.files_dir.mkdir(parents=True, exist_ok=True)
        salt = self.crypto.generate_salt()
        key = self.crypto.derive_key(master_password, salt)
        self.crypto.set_key(key)
        self.meta_file.write_text(
            json.dumps({"salt": salt.hex(), "version": 4}), encoding="utf-8"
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
            self.files_dir.mkdir(parents=True, exist_ok=True)
            return True
        except Exception:
            self.crypto.clear_key()
            return False

    def lock(self) -> None:
        self.crypto.clear_key()
        self._data = self._empty()

    def change_master_password(self, old_password: str, new_password: str) -> bool:
        if len(new_password) < 8:
            return False
        meta = json.loads(self.meta_file.read_text(encoding="utf-8"))
        old_salt = bytes.fromhex(meta["salt"])
        test_key = self.crypto.derive_key(old_password, old_salt)
        try:
            probe = CryptoEngine()
            probe.set_key(test_key)
            probe.decrypt(self.vault_file.read_bytes())
        except Exception:
            return False
        new_salt = self.crypto.generate_salt()
        new_key = self.crypto.derive_key(new_password, new_salt)
        self.crypto.set_key(new_key)
        self.meta_file.write_text(
            json.dumps({"salt": new_salt.hex(), "version": 4}), encoding="utf-8"
        )
        self._save()
        return True

    def _save(self) -> None:
        raw = json.dumps(self._data, ensure_ascii=False, indent=2).encode("utf-8")
        self.vault_file.write_bytes(self.crypto.encrypt(raw))

    def counts(self) -> dict[str, int]:
        return {
            "passwords": len(self._data.get("passwords", [])),
            "notes": len(self._data.get("notes", [])),
            "api_keys": len(self._data.get("api_keys", [])),
            "files": len(self._data.get("files", [])),
        }

    def export_backup(self, dest: Path) -> Path:
        dest = Path(dest)
        dest.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        folder = dest / f"tviv_backup_{stamp}"
        folder.mkdir(parents=True, exist_ok=True)
        shutil.copy2(self.vault_file, folder / "vault.dat")
        shutil.copy2(self.meta_file, folder / "meta.json")
        if self.files_dir.exists():
            shutil.copytree(self.files_dir, folder / "files", dirs_exist_ok=True)
        return folder

    def restore_backup(self, backup_folder: Path, master_password: str) -> bool:
        backup_folder = Path(backup_folder)
        v = backup_folder / "vault.dat"
        m = backup_folder / "meta.json"
        if not v.exists() or not m.exists():
            return False
        meta = json.loads(m.read_text(encoding="utf-8"))
        salt = bytes.fromhex(meta["salt"])
        key = self.crypto.derive_key(master_password, salt)
        probe = CryptoEngine()
        probe.set_key(key)
        try:
            probe.decrypt(v.read_bytes())
        except Exception:
            return False
        self.data_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(v, self.vault_file)
        shutil.copy2(m, self.meta_file)
        files_src = backup_folder / "files"
        if self.files_dir.exists():
            shutil.rmtree(self.files_dir)
        if files_src.exists():
            shutil.copytree(files_src, self.files_dir)
        else:
            self.files_dir.mkdir(parents=True, exist_ok=True)
        return self.unlock(master_password)

    def add_password(
        self, title: str, username: str, password: str, url: str = "", notes: str = "",
        favorite: bool = False,
    ) -> None:
        self._data["passwords"].append({
            "id": _new_id(),
            "title": title,
            "username": username,
            "password": password,
            "url": url,
            "notes": notes,
            "favorite": bool(favorite),
        })
        self._save()

    def update_password(self, item_id: str, **fields) -> None:
        for p in self._data["passwords"]:
            if str(p["id"]) == str(item_id):
                for k, v in fields.items():
                    if k in ("title", "username", "password", "url", "notes", "favorite"):
                        p[k] = v
                self._save()
                return

    def toggle_favorite_password(self, item_id: str) -> None:
        for p in self._data["passwords"]:
            if str(p["id"]) == str(item_id):
                p["favorite"] = not bool(p.get("favorite"))
                self._save()
                return

    def get_passwords(self, query: str = "") -> list[dict]:
        items = list(self._data.get("passwords", []))
        q = query.strip().lower()
        if q:
            items = [
                p for p in items
                if q in (p.get("title") or "").lower()
                or q in (p.get("username") or "").lower()
                or q in (p.get("url") or "").lower()
            ]
        return _sorted_passwords(items)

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

    def add_note(self, title: str, content: str) -> None:
        self._data["notes"].append({"id": _new_id(), "title": title, "content": content})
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
        if q:
            items = [
                n for n in items
                if q in (n.get("title") or "").lower()
                or q in (n.get("content") or "").lower()
            ]
        return _sorted_by_title(items)

    def get_note(self, item_id: str) -> dict | None:
        for n in self._data.get("notes", []):
            if str(n["id"]) == str(item_id):
                return n
        return None

    def delete_note(self, item_id: str) -> None:
        self._data["notes"] = [n for n in self._data["notes"] if str(n["id"]) != str(item_id)]
        self._save()

    def add_api_key(self, title: str, key: str, service: str = "") -> None:
        self._data["api_keys"].append({
            "id": _new_id(), "title": title, "key": key, "service": service,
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
        if q:
            items = [
                k for k in items
                if q in (k.get("title") or "").lower()
                or q in (k.get("service") or "").lower()
            ]
        return _sorted_by_title(items)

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

    def add_file(self, title: str, source_path: Path) -> None:
        source_path = Path(source_path)
        data = source_path.read_bytes()
        if len(data) > 5 * 1024 * 1024:
            raise ValueError("Файл больше 5 МБ")
        fid = _new_id()
        self.files_dir.mkdir(parents=True, exist_ok=True)
        (self.files_dir / f"{fid}.bin").write_bytes(self.crypto.encrypt(data))
        self._data["files"].append({
            "id": fid,
            "title": title or source_path.name,
            "filename": source_path.name,
            "size": len(data),
        })
        self._save()

    def get_files(self, query: str = "") -> list[dict]:
        items = list(self._data.get("files", []))
        q = query.strip().lower()
        if q:
            items = [
                f for f in items
                if q in (f.get("title") or "").lower()
                or q in (f.get("filename") or "").lower()
            ]
        return _sorted_by_title(items)

    def export_file(self, item_id: str, dest: Path) -> bool:
        meta = next(
            (f for f in self._data.get("files", []) if str(f["id"]) == str(item_id)), None
        )
        if not meta:
            return False
        enc_path = self.files_dir / f"{item_id}.bin"
        if not enc_path.exists():
            return False
        plain = self.crypto.decrypt(enc_path.read_bytes())
        dest = Path(dest)
        if dest.is_dir():
            dest = dest / meta.get("filename", f"{item_id}.bin")
        dest.write_bytes(plain)
        return True

    def delete_file(self, item_id: str) -> None:
        self._data["files"] = [
            f for f in self._data["files"] if str(f["id"]) != str(item_id)
        ]
        enc_path = self.files_dir / f"{item_id}.bin"
        if enc_path.exists():
            enc_path.unlink()
        self._save()
