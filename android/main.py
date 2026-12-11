"""
tviv Safe — прототип для Android (KivyMD)

Проверка UI на ПК:
  pip install -r android/requirements-android.txt
  python android/main.py

Сборка APK: android/README.md (Buildozer)
"""

from __future__ import annotations

import json
import os
import secrets
import tempfile
from pathlib import Path

from kivy.clock import Clock
from kivy.lang import Builder
from kivymd.app import MDApp
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDButton, MDButtonText
from kivymd.uix.dialog import MDDialog, MDDialogButtonContainer, MDDialogHeadlineText
from kivymd.uix.list import MDList, MDListItem, MDListItemHeadlineText, MDListItemSupportingText
from kivymd.uix.screen import MDScreen
from kivymd.uix.screenmanager import MDScreenManager
from kivymd.uix.snackbar import MDSnackbar, MDSnackbarText
from kivymd.uix.textfield import MDTextField, MDTextFieldHintText

try:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from argon2.low_level import hash_secret_raw, Type

    HAS_CRYPTO = True
except ImportError:
    HAS_CRYPTO = False

KV = """
MDScreenManager:
    SetupScreen:
    UnlockScreen:
    MainScreen:

<SetupScreen>:
    name: "setup"
    MDBoxLayout:
        orientation: "vertical"
        padding: "24dp"
        spacing: "12dp"
        MDLabel:
            text: "tviv Safe"
            font_style: "Headline"
            halign: "center"
            size_hint_y: None
            height: "48dp"
        MDLabel:
            text: "Создайте мастер-пароль (от 8 символов)"
            halign: "center"
            theme_text_color: "Secondary"
            size_hint_y: None
            height: "40dp"
        MDTextField:
            id: p1
            password: True
            MDTextFieldHintText:
                text: "Мастер-пароль"
        MDTextField:
            id: p2
            password: True
            MDTextFieldHintText:
                text: "Повтор пароля"
        MDLabel:
            id: err
            text: ""
            theme_text_color: "Error"
            size_hint_y: None
            height: "24dp"
        MDButton:
            style: "filled"
            on_release: app.do_setup()
            MDButtonText:
                text: "Создать сейф"

<UnlockScreen>:
    name: "unlock"
    MDBoxLayout:
        orientation: "vertical"
        padding: "24dp"
        spacing: "12dp"
        MDLabel:
            text: "tviv Safe"
            font_style: "Headline"
            halign: "center"
            size_hint_y: None
            height: "48dp"
        MDLabel:
            text: "Введите мастер-пароль"
            halign: "center"
            theme_text_color: "Secondary"
            size_hint_y: None
            height: "40dp"
        MDTextField:
            id: pw
            password: True
            MDTextFieldHintText:
                text: "Мастер-пароль"
        MDLabel:
            id: err
            text: ""
            theme_text_color: "Error"
            size_hint_y: None
            height: "24dp"
        MDButton:
            style: "filled"
            on_release: app.do_unlock()
            MDButtonText:
                text: "Разблокировать"

<MainScreen>:
    name: "main"
    MDBoxLayout:
        orientation: "vertical"
        MDTopAppBar:
            type: "small"
            MDTopAppBarLeadingButtonContainer:
                MDActionTopAppBarButton:
                    icon: "lock"
                    on_release: app.do_lock()
            MDTopAppBarTitle:
                text: "tviv Safe"
            MDTopAppBarTrailingButtonContainer:
                MDActionTopAppBarButton:
                    icon: "plus"
                    on_release: app.add_password_dialog()
        ScrollView:
            MDList:
                id: plist
"""


class CryptoLite:
    def __init__(self):
        self._key = None

    def derive(self, password: str, salt: bytes) -> bytes:
        return hash_secret_raw(
            secret=password.encode("utf-8"),
            salt=salt,
            time_cost=2,
            memory_cost=32768,
            parallelism=2,
            hash_len=32,
            type=Type.ID,
        )

    def set_key(self, key: bytes):
        self._key = key

    def encrypt(self, data: bytes) -> bytes:
        nonce = secrets.token_bytes(12)
        return nonce + AESGCM(self._key).encrypt(nonce, data, None)

    def decrypt(self, data: bytes) -> bytes:
        return AESGCM(self._key).decrypt(data[:12], data[12:], None)

    def clear(self):
        self._key = None


class VaultLite:
    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.vault_file = self.data_dir / "vault.dat"
        self.meta_file = self.data_dir / "meta.json"
        self.crypto = CryptoLite()
        self.data = {"passwords": []}
        self._migrate_legacy_data()

    def _migrate_legacy_data(self):
        # Preserve vaults created by the earlier prototype storage path.
        legacy_dir = Path.home() / ".tviv_safe_android"
        legacy_vault = legacy_dir / "vault.dat"
        legacy_meta = legacy_dir / "meta.json"
        if self.vault_file.exists() or self.meta_file.exists():
            return
        if legacy_vault.is_file() and legacy_meta.is_file():
            self._atomic_write(self.meta_file, legacy_meta.read_bytes())
            self._atomic_write(self.vault_file, legacy_vault.read_bytes())

    @property
    def ready(self) -> bool:
        return self.meta_file.is_file() and self.vault_file.is_file()

    @staticmethod
    def _atomic_write(path: Path, payload: bytes):
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=str(path.parent))
        try:
            with os.fdopen(fd, "wb") as stream:
                stream.write(payload)
                stream.flush()
                os.fsync(stream.fileno())
            try:
                os.chmod(temp_name, 0o600)
            except OSError:
                pass
            os.replace(temp_name, path)
        except Exception:
            try:
                os.unlink(temp_name)
            except OSError:
                pass
            raise

    def create(self, password: str):
        self.data_dir.mkdir(parents=True, exist_ok=True)
        salt = secrets.token_bytes(16)
        self.crypto.set_key(self.crypto.derive(password, salt))
        metadata = json.dumps({"salt": salt.hex()}).encode("utf-8")
        self._atomic_write(self.meta_file, metadata)
        self.data = {"passwords": []}
        self._save()

    def unlock(self, password: str) -> bool:
        try:
            meta = json.loads(self.meta_file.read_text(encoding="utf-8"))
            salt = bytes.fromhex(meta["salt"])
            if len(salt) != 16:
                raise ValueError("Invalid salt")
            self.crypto.set_key(self.crypto.derive(password, salt))
            plain = self.crypto.decrypt(self.vault_file.read_bytes())
            loaded = json.loads(plain.decode("utf-8"))
            if not isinstance(loaded, dict) or not isinstance(loaded.get("passwords", []), list):
                raise ValueError("Invalid vault format")
            loaded.setdefault("passwords", [])
            self.data = loaded
            return True
        except Exception:
            self.crypto.clear()
            self.data = {"passwords": []}
            return False

    def lock(self):
        self.crypto.clear()
        self.data = {"passwords": []}

    def _save(self):
        if self.crypto._key is None:
            raise RuntimeError("Vault is locked")
        raw = json.dumps(self.data, ensure_ascii=False).encode("utf-8")
        encrypted = self.crypto.encrypt(raw)
        self._atomic_write(self.vault_file, encrypted)

    def add_password(self, title: str, username: str, password: str):
        self.data["passwords"].append(
            {"title": title, "username": username, "password": password}
        )
        self._save()


class SetupScreen(MDScreen):
    pass


class UnlockScreen(MDScreen):
    pass


class MainScreen(MDScreen):
    pass


class TvivSafeApp(MDApp):
    def build(self):
        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_palette = "Blue"
        self.vault = VaultLite(Path(self.user_data_dir))
        self._dialog = None
        self.failed_unlock_attempts = 0
        self.unlock_locked = False
        return Builder.load_string(KV)

    def on_start(self):
        if not HAS_CRYPTO:
            self.snack("Нужны: cryptography, argon2-cffi")
            return
        self.root.current = "unlock" if self.vault.ready else "setup"

    def snack(self, text: str):
        MDSnackbar(
            MDSnackbarText(text=text), y="24dp", pos_hint={"center_x": 0.5}
        ).open()

    def do_setup(self):
        scr = self.root.get_screen("setup")
        p1 = scr.ids.p1.text or ""
        p2 = scr.ids.p2.text or ""
        if len(p1) < 8 or not any(ch.isalpha() for ch in p1) or not any(ch.isdigit() for ch in p1):
            scr.ids.err.text = "Нужно 8+ символов, хотя бы одна буква и одна цифра"
            return
        if p1 != p2:
            scr.ids.err.text = "Пароли не совпадают"
            return
        self.vault.create(p1)
        self.root.current = "main"
        self.refresh_list()

    def do_unlock(self):
        scr = self.root.get_screen("unlock")
        if self.unlock_locked:
            return
        if not self.vault.unlock(scr.ids.pw.text or ""):
            self.failed_unlock_attempts += 1
            if self.failed_unlock_attempts >= 3:
                self.unlock_locked = True
                scr.ids.pw.disabled = True
                scr.ids.err.text = "3 ошибки. Подождите 15 секунд."
                Clock.schedule_once(self._reset_unlock_lock, 15)
            else:
                scr.ids.err.text = "Неверный пароль"
            return
        self.failed_unlock_attempts = 0
        scr.ids.pw.text = ""
        scr.ids.err.text = ""
        self.root.current = "main"
        self.refresh_list()

    def _reset_unlock_lock(self, _dt):
        scr = self.root.get_screen("unlock")
        self.unlock_locked = False
        self.failed_unlock_attempts = 0
        scr.ids.pw.disabled = False
        scr.ids.pw.text = ""
        scr.ids.err.text = ""

    def do_lock(self):
        self.vault.lock()
        scr = self.root.get_screen("unlock")
        scr.ids.pw.text = ""
        scr.ids.err.text = ""
        self.failed_unlock_attempts = 0
        self.unlock_locked = False
        scr.ids.pw.disabled = False
        self.root.current = "unlock"

    def on_pause(self):
        # Hide decrypted data whenever the app leaves the foreground.
        if hasattr(self, "vault"):
            self.vault.lock()
            if self.root:
                scr = self.root.get_screen("unlock")
                scr.ids.pw.text = ""
                scr.ids.err.text = ""
                self.root.current = "unlock"
        return True

    def on_stop(self):
        if hasattr(self, "vault"):
            self.vault.lock()

    def refresh_list(self):
        scr = self.root.get_screen("main")
        scr.ids.plist.clear_widgets()
        items = self.vault.data.get("passwords", [])
        if not items:
            scr.ids.plist.add_widget(
                MDListItem(
                    MDListItemHeadlineText(text="Пока нет паролей — нажми +")
                )
            )
            return
        for it in items:
            scr.ids.plist.add_widget(
                MDListItem(
                    MDListItemHeadlineText(text=it.get("title") or "Без названия"),
                    MDListItemSupportingText(text=it.get("username") or ""),
                )
            )

    def add_password_dialog(self):
        title_f = MDTextField(MDTextFieldHintText(text="Название"))
        user_f = MDTextField(MDTextFieldHintText(text="Логин"))
        pass_f = MDTextField(
            MDTextFieldHintText(text="Пароль"),
            password=True,
        )
        box = MDBoxLayout(
            orientation="vertical",
            spacing="8dp",
            size_hint_y=None,
            height="200dp",
            padding="8dp",
        )
        box.add_widget(title_f)
        box.add_widget(user_f)
        box.add_widget(pass_f)

        def save(*_args):
            t = (title_f.text or "").strip()
            if not t:
                self.snack("Укажи название")
                return
            if not (pass_f.text or ""):
                self.snack("Укажи пароль")
                return
            self.vault.add_password(
                t, (user_f.text or "").strip(), pass_f.text or ""
            )
            if self._dialog:
                self._dialog.dismiss()
            self.refresh_list()

        save_btn = MDButton(style="filled", on_release=save)
        save_btn.add_widget(MDButtonText(text="Сохранить"))

        self._dialog = MDDialog(
            MDDialogHeadlineText(text="Новый пароль"),
            box,
            MDDialogButtonContainer(save_btn),
        )
        self._dialog.open()


if __name__ == "__main__":
    TvivSafeApp().run()
