"""
tviv Safe — прототип для Android (KivyMD)
Запуск на ПК для проверки UI:
  pip install kivymd cryptography argon2-cffi
  python android/main.py

Сборка APK: см. android/README.md (Buildozer)
"""

from __future__ import annotations

import json
import secrets
from pathlib import Path

from kivy.lang import Builder
from kivy.properties import StringProperty
from kivymd.app import MDApp
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.dialog import MDDialog
from kivymd.uix.list import OneLineListItem, TwoLineListItem
from kivymd.uix.screen import MDScreen
from kivymd.uix.screenmanager import MDScreenManager
from kivymd.uix.snackbar import MDSnackbar, MDSnackbarText
from kivymd.uix.textfield import MDTextField

try:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from argon2.low_level import hash_secret_raw, Type

    HAS_CRYPTO = True
except ImportError:
    HAS_CRYPTO = False


DATA_DIR = Path.home() / ".tviv_safe_android"
VAULT_FILE = DATA_DIR / "vault.dat"
META_FILE = DATA_DIR / "meta.json"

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
            hint_text: "Мастер-пароль"
            password: True
        MDTextField:
            id: p2
            hint_text: "Повтор пароля"
            password: True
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
            hint_text: "Мастер-пароль"
            password: True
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
    def __init__(self):
        self.crypto = CryptoLite()
        self.data = {"passwords": []}

    @property
    def ready(self) -> bool:
        return META_FILE.exists() and VAULT_FILE.exists()

    def create(self, password: str):
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        salt = secrets.token_bytes(16)
        self.crypto.set_key(self.crypto.derive(password, salt))
        META_FILE.write_text(json.dumps({"salt": salt.hex()}), encoding="utf-8")
        self.data = {"passwords": []}
        self._save()

    def unlock(self, password: str) -> bool:
        try:
            meta = json.loads(META_FILE.read_text(encoding="utf-8"))
            salt = bytes.fromhex(meta["salt"])
            self.crypto.set_key(self.crypto.derive(password, salt))
            plain = self.crypto.decrypt(VAULT_FILE.read_bytes())
            self.data = json.loads(plain.decode("utf-8"))
            self.data.setdefault("passwords", [])
            return True
        except Exception:
            self.crypto.clear()
            return False

    def lock(self):
        self.crypto.clear()
        self.data = {"passwords": []}

    def _save(self):
        raw = json.dumps(self.data, ensure_ascii=False).encode("utf-8")
        VAULT_FILE.write_bytes(self.crypto.encrypt(raw))

    def add_password(self, title: str, username: str, password: str):
        self.data["passwords"].append(
            {
                "title": title,
                "username": username,
                "password": password,
            }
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
        self.vault = VaultLite()
        self.root = Builder.load_string(KV)
        return self.root

    def on_start(self):
        if not HAS_CRYPTO:
            self.snack("Нужны: cryptography, argon2-cffi")
            return
        if self.vault.ready:
            self.root.current = "unlock"
        else:
            self.root.current = "setup"

    def snack(self, text: str):
        MDSnackbar(MDSnackbarText(text=text), y="24dp", pos_hint={"center_x": 0.5}).open()

    def do_setup(self):
        scr = self.root.get_screen("setup")
        p1 = scr.ids.p1.text or ""
        p2 = scr.ids.p2.text or ""
        if len(p1) < 8:
            scr.ids.err.text = "Пароль от 8 символов"
            return
        if p1 != p2:
            scr.ids.err.text = "Пароли не совпадают"
            return
        self.vault.create(p1)
        self.root.current = "main"
        self.refresh_list()

    def do_unlock(self):
        scr = self.root.get_screen("unlock")
        pw = scr.ids.pw.text or ""
        if not self.vault.unlock(pw):
            scr.ids.err.text = "Неверный пароль"
            return
        self.root.current = "main"
        self.refresh_list()

    def do_lock(self):
        self.vault.lock()
        self.root.current = "unlock"

    def refresh_list(self):
        scr = self.root.get_screen("main")
        scr.ids.plist.clear_widgets()
        items = self.vault.data.get("passwords", [])
        if not items:
            scr.ids.plist.add_widget(OneLineListItem(text="Пока нет паролей — нажми +"))
            return
        for it in items:
            scr.ids.plist.add_widget(
                TwoLineListItem(
                    text=it.get("title") or "Без названия",
                    secondary_text=it.get("username") or "",
                )
            )

    def add_password_dialog(self):
        title_f = MDTextField(hint_text="Название")
        user_f = MDTextField(hint_text="Логин")
        pass_f = MDTextField(hint_text="Пароль", password=True)
        box = MDBoxLayout(orientation="vertical", spacing="8dp", size_hint_y=None, height="180dp")
        box.add_widget(title_f)
        box.add_widget(user_f)
        box.add_widget(pass_f)

        def save(*_):
            t = (title_f.text or "").strip()
            if not t:
                self.snack("Укажи название")
                return
            self.vault.add_password(t, (user_f.text or "").strip(), pass_f.text or "")
            dialog.dismiss()
            self.refresh_list()

        dialog = MDDialog(
            title="Новый пароль",
            content=box,
            buttons=[
                type("B", (), {})(),  # placeholder avoided
            ],
        )
        # Simple path without complex button API differences across KivyMD versions
        from kivymd.uix.button import MDButton, MDButtonText

        btn = MDButton(style="filled", on_release=save)
        btn.add_widget(MDButtonText(text="Сохранить"))
        dialog.add_widget(btn)
        dialog.open()


if __name__ == "__main__":
    TvivSafeApp().run()
