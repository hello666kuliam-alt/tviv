"""
tviv Safe - Локальный защищённый сейф
"""

from __future__ import annotations

import customtkinter as ctk
from pathlib import Path
from tkinter import messagebox

from vault import Vault

APP_NAME = "tviv Safe"
APP_VERSION = "0.2.0"
DATA_DIR = Path.home() / ".tviv_safe"


class TvivSafeApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.geometry("920x640")
        self.minsize(780, 520)

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.vault = Vault(DATA_DIR)
        self.current_frame: ctk.CTkFrame | None = None

        DATA_DIR.mkdir(parents=True, exist_ok=True)

        if self.vault.is_initialized:
            self.show_unlock()
        else:
            self.show_setup()

    # ---------- helpers ----------
    def clear_frame(self):
        if self.current_frame is not None:
            self.current_frame.destroy()
            self.current_frame = None

    def set_frame(self, frame: ctk.CTkFrame):
        self.clear_frame()
        self.current_frame = frame
        frame.pack(expand=True, fill="both", padx=30, pady=30)

    # ---------- SETUP ----------
    def show_setup(self):
        frame = ctk.CTkFrame(self, fg_color="transparent")

        ctk.CTkLabel(
            frame,
            text="Добро пожаловать в tviv Safe",
            font=ctk.CTkFont(size=28, weight="bold"),
        ).pack(pady=(10, 6))

        ctk.CTkLabel(
            frame,
            text="Создайте мастер-пароль. Его нельзя восстановить — запомните его.",
            font=ctk.CTkFont(size=14),
            text_color="gray70",
        ).pack(pady=(0, 25))

        form = ctk.CTkFrame(frame, corner_radius=12)
        form.pack(padx=80, fill="x")

        ctk.CTkLabel(form, text="Мастер-пароль", anchor="w").pack(padx=24, pady=(20, 4), fill="x")
        self.setup_pass1 = ctk.CTkEntry(form, show="•", height=38)
        self.setup_pass1.pack(padx=24, fill="x")

        ctk.CTkLabel(form, text="Повторите пароль", anchor="w").pack(padx=24, pady=(16, 4), fill="x")
        self.setup_pass2 = ctk.CTkEntry(form, show="•", height=38)
        self.setup_pass2.pack(padx=24, fill="x")

        self.setup_error = ctk.CTkLabel(form, text="", text_color="#ff6b6b")
        self.setup_error.pack(padx=24, pady=(10, 0), fill="x")

        ctk.CTkButton(
            form,
            text="Создать сейф",
            height=42,
            command=self._do_setup,
        ).pack(padx=24, pady=24, fill="x")

        self.set_frame(frame)

    def _do_setup(self):
        p1 = self.setup_pass1.get()
        p2 = self.setup_pass2.get()

        if len(p1) < 8:
            self.setup_error.configure(text="Пароль должен быть не короче 8 символов")
            return
        if p1 != p2:
            self.setup_error.configure(text="Пароли не совпадают")
            return

        try:
            self.vault.create(p1)
            messagebox.showinfo("Готово", "Сейф создан. Не забудьте мастер-пароль!")
            self.show_main()
        except Exception as e:
            self.setup_error.configure(text=f"Ошибка: {e}")

    # ---------- UNLOCK ----------
    def show_unlock(self):
        frame = ctk.CTkFrame(self, fg_color="transparent")

        ctk.CTkLabel(
            frame,
            text="tviv Safe",
            font=ctk.CTkFont(size=32, weight="bold"),
        ).pack(pady=(30, 8))

        ctk.CTkLabel(
            frame,
            text="Введите мастер-пароль",
            font=ctk.CTkFont(size=15),
            text_color="gray70",
        ).pack(pady=(0, 20))

        form = ctk.CTkFrame(frame, corner_radius=12)
        form.pack(padx=120, fill="x")

        self.unlock_entry = ctk.CTkEntry(form, show="•", height=40, placeholder_text="Мастер-пароль")
        self.unlock_entry.pack(padx=24, pady=(24, 8), fill="x")
        self.unlock_entry.bind("<Return>", lambda e: self._do_unlock())

        self.unlock_error = ctk.CTkLabel(form, text="", text_color="#ff6b6b")
        self.unlock_error.pack(padx=24, fill="x")

        ctk.CTkButton(
            form,
            text="Разблокировать",
            height=42,
            command=self._do_unlock,
        ).pack(padx=24, pady=20, fill="x")

        self.set_frame(frame)
        self.unlock_entry.focus()

    def _do_unlock(self):
        password = self.unlock_entry.get()
        if not password:
            self.unlock_error.configure(text="Введите пароль")
            return

        ok = self.vault.unlock(password)
        if ok:
            self.show_main()
        else:
            self.unlock_error.configure(text="Неверный мастер-пароль")

    # ---------- MAIN ----------
    def show_main(self):
        frame = ctk.CTkFrame(self, fg_color="transparent")

        # Верхняя панель
        top = ctk.CTkFrame(frame, fg_color="transparent")
        top.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(
            top,
            text="tviv Safe",
            font=ctk.CTkFont(size=22, weight="bold"),
        ).pack(side="left")

        ctk.CTkButton(
            top,
            text="Заблокировать",
            width=130,
            fg_color="#444",
            hover_color="#555",
            command=self._lock,
        ).pack(side="right")

        # Вкладки
        self.tabs = ctk.CTkTabview(frame)
        self.tabs.pack(expand=True, fill="both")

        self.tab_passwords = self.tabs.add("Пароли")
        self.tab_notes = self.tabs.add("Заметки")
        self.tab_keys = self.tabs.add("API-ключи")

        self._build_passwords_tab()
        self._build_notes_tab()
        self._build_keys_tab()

        self.set_frame(frame)

    def _lock(self):
        self.vault.lock()
        self.show_unlock()

    # ---- Passwords tab ----
    def _build_passwords_tab(self):
        for w in self.tab_passwords.winfo_children():
            w.destroy()

        toolbar = ctk.CTkFrame(self.tab_passwords, fg_color="transparent")
        toolbar.pack(fill="x", pady=(8, 6))

        ctk.CTkButton(
            toolbar,
            text="+ Добавить пароль",
            width=160,
            command=self._add_password_dialog,
        ).pack(side="left")

        self.passwords_list = ctk.CTkScrollableFrame(self.tab_passwords)
        self.passwords_list.pack(expand=True, fill="both", pady=6)

        self._refresh_passwords()

    def _refresh_passwords(self):
        for w in self.passwords_list.winfo_children():
            w.destroy()

        items = self.vault.get_passwords()
        if not items:
            ctk.CTkLabel(
                self.passwords_list,
                text="Пока нет сохранённых паролей",
                text_color="gray60",
            ).pack(pady=30)
            return

        for item in items:
            row = ctk.CTkFrame(self.passwords_list, corner_radius=8)
            row.pack(fill="x", pady=4, padx=4)

            left = ctk.CTkFrame(row, fg_color="transparent")
            left.pack(side="left", fill="x", expand=True, padx=12, pady=10)

            ctk.CTkLabel(
                left,
                text=item["title"],
                font=ctk.CTkFont(size=15, weight="bold"),
                anchor="w",
            ).pack(fill="x")

            ctk.CTkLabel(
                left,
                text=f"{item.get('username', '')}  •  {item.get('url', '')}",
                text_color="gray65",
                anchor="w",
            ).pack(fill="x")

            ctk.CTkButton(
                row,
                text="Удалить",
                width=90,
                fg_color="#6b2b2b",
                hover_color="#8a3535",
                command=lambda i=item["id"]: self._delete_password(i),
            ).pack(side="right", padx=10, pady=10)

    def _add_password_dialog(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Новый пароль")
        dialog.geometry("420x420")
        dialog.transient(self)
        dialog.grab_set()

        fields = {}
        for label, key, show in [
            ("Название", "title", None),
            ("Логин", "username", None),
            ("Пароль", "password", "•"),
            ("URL", "url", None),
            ("Заметка", "notes", None),
        ]:
            ctk.CTkLabel(dialog, text=label, anchor="w").pack(padx=20, pady=(12, 2), fill="x")
            entry = ctk.CTkEntry(dialog, show=show, height=34)
            entry.pack(padx=20, fill="x")
            fields[key] = entry

        def save():
            title = fields["title"].get().strip()
            if not title:
                messagebox.showwarning("Ошибка", "Укажите название", parent=dialog)
                return
            self.vault.add_password(
                title=title,
                username=fields["username"].get().strip(),
                password=fields["password"].get(),
                url=fields["url"].get().strip(),
                notes=fields["notes"].get().strip(),
            )
            dialog.destroy()
            self._refresh_passwords()

        ctk.CTkButton(dialog, text="Сохранить", height=40, command=save).pack(
            padx=20, pady=20, fill="x"
        )

    def _delete_password(self, item_id: int):
        if messagebox.askyesno("Удалить", "Удалить эту запись?"):
            self.vault.delete_password(item_id)
            self._refresh_passwords()

    # ---- Notes tab ----
    def _build_notes_tab(self):
        for w in self.tab_notes.winfo_children():
            w.destroy()

        toolbar = ctk.CTkFrame(self.tab_notes, fg_color="transparent")
        toolbar.pack(fill="x", pady=(8, 6))

        ctk.CTkButton(
            toolbar,
            text="+ Добавить заметку",
            width=160,
            command=self._add_note_dialog,
        ).pack(side="left")

        self.notes_list = ctk.CTkScrollableFrame(self.tab_notes)
        self.notes_list.pack(expand=True, fill="both", pady=6)

        self._refresh_notes()

    def _refresh_notes(self):
        for w in self.notes_list.winfo_children():
            w.destroy()

        items = self.vault.get_notes()
        if not items:
            ctk.CTkLabel(
                self.notes_list,
                text="Пока нет заметок",
                text_color="gray60",
            ).pack(pady=30)
            return

        for item in items:
            row = ctk.CTkFrame(self.notes_list, corner_radius=8)
            row.pack(fill="x", pady=4, padx=4)

            left = ctk.CTkFrame(row, fg_color="transparent")
            left.pack(side="left", fill="x", expand=True, padx=12, pady=10)

            ctk.CTkLabel(
                left,
                text=item["title"],
                font=ctk.CTkFont(size=15, weight="bold"),
                anchor="w",
            ).pack(fill="x")

            preview = (item.get("content") or "")[:80]
            ctk.CTkLabel(
                left,
                text=preview + ("…" if len(item.get("content", "")) > 80 else ""),
                text_color="gray65",
                anchor="w",
            ).pack(fill="x")

            ctk.CTkButton(
                row,
                text="Удалить",
                width=90,
                fg_color="#6b2b2b",
                hover_color="#8a3535",
                command=lambda i=item["id"]: self._delete_note(i),
            ).pack(side="right", padx=10, pady=10)

    def _add_note_dialog(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Новая заметка")
        dialog.geometry("480x420")
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="Заголовок", anchor="w").pack(padx=20, pady=(16, 2), fill="x")
        title_entry = ctk.CTkEntry(dialog, height=34)
        title_entry.pack(padx=20, fill="x")

        ctk.CTkLabel(dialog, text="Текст", anchor="w").pack(padx=20, pady=(12, 2), fill="x")
        content_box = ctk.CTkTextbox(dialog, height=220)
        content_box.pack(padx=20, fill="both", expand=True)

        def save():
            title = title_entry.get().strip()
            if not title:
                messagebox.showwarning("Ошибка", "Укажите заголовок", parent=dialog)
                return
            self.vault.add_note(title=title, content=content_box.get("1.0", "end").strip())
            dialog.destroy()
            self._refresh_notes()

        ctk.CTkButton(dialog, text="Сохранить", height=40, command=save).pack(
            padx=20, pady=16, fill="x"
        )

    def _delete_note(self, item_id: int):
        if messagebox.askyesno("Удалить", "Удалить заметку?"):
            self.vault.delete_note(item_id)
            self._refresh_notes()

    # ---- API keys tab ----
    def _build_keys_tab(self):
        for w in self.tab_keys.winfo_children():
            w.destroy()

        toolbar = ctk.CTkFrame(self.tab_keys, fg_color="transparent")
        toolbar.pack(fill="x", pady=(8, 6))

        ctk.CTkButton(
            toolbar,
            text="+ Добавить ключ",
            width=160,
            command=self._add_key_dialog,
        ).pack(side="left")

        self.keys_list = ctk.CTkScrollableFrame(self.tab_keys)
        self.keys_list.pack(expand=True, fill="both", pady=6)

        self._refresh_keys()

    def _refresh_keys(self):
        for w in self.keys_list.winfo_children():
            w.destroy()

        items = self.vault.get_api_keys()
        if not items:
            ctk.CTkLabel(
                self.keys_list,
                text="Пока нет API-ключей",
                text_color="gray60",
            ).pack(pady=30)
            return

        for item in items:
            row = ctk.CTkFrame(self.keys_list, corner_radius=8)
            row.pack(fill="x", pady=4, padx=4)

            left = ctk.CTkFrame(row, fg_color="transparent")
            left.pack(side="left", fill="x", expand=True, padx=12, pady=10)

            ctk.CTkLabel(
                left,
                text=item["title"],
                font=ctk.CTkFont(size=15, weight="bold"),
                anchor="w",
            ).pack(fill="x")

            masked = item.get("key", "")
            if len(masked) > 10:
                masked = masked[:4] + "••••••••" + masked[-4:]
            ctk.CTkLabel(
                left,
                text=f"{item.get('service', '')}  •  {masked}",
                text_color="gray65",
                anchor="w",
            ).pack(fill="x")

            ctk.CTkButton(
                row,
                text="Удалить",
                width=90,
                fg_color="#6b2b2b",
                hover_color="#8a3535",
                command=lambda i=item["id"]: self._delete_key(i),
            ).pack(side="right", padx=10, pady=10)

    def _add_key_dialog(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Новый API-ключ")
        dialog.geometry("420x320")
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="Название", anchor="w").pack(padx=20, pady=(16, 2), fill="x")
        title_entry = ctk.CTkEntry(dialog, height=34)
        title_entry.pack(padx=20, fill="x")

        ctk.CTkLabel(dialog, text="Сервис (OpenAI, Claude…)", anchor="w").pack(
            padx=20, pady=(12, 2), fill="x"
        )
        service_entry = ctk.CTkEntry(dialog, height=34)
        service_entry.pack(padx=20, fill="x")

        ctk.CTkLabel(dialog, text="Ключ", anchor="w").pack(padx=20, pady=(12, 2), fill="x")
        key_entry = ctk.CTkEntry(dialog, height=34, show="•")
        key_entry.pack(padx=20, fill="x")

        def save():
            title = title_entry.get().strip()
            key = key_entry.get().strip()
            if not title or not key:
                messagebox.showwarning("Ошибка", "Заполните название и ключ", parent=dialog)
                return
            self.vault.add_api_key(
                title=title,
                key=key,
                service=service_entry.get().strip(),
            )
            dialog.destroy()
            self._refresh_keys()

        ctk.CTkButton(dialog, text="Сохранить", height=40, command=save).pack(
            padx=20, pady=20, fill="x"
        )

    def _delete_key(self, item_id: int):
        if messagebox.askyesno("Удалить", "Удалить этот ключ?"):
            self.vault.delete_api_key(item_id)
            self._refresh_keys()


def main():
    app = TvivSafeApp()
    app.mainloop()


if __name__ == "__main__":
    main()
