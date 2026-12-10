"""
tviv Safe - Локальный защищённый сейф
"""

from __future__ import annotations

import sys
from pathlib import Path

_SRC = Path(__file__).resolve().parent
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

import customtkinter as ctk
from tkinter import messagebox, filedialog

from vault import Vault
from password_gen import generate_password
from app_helpers import set_theme, next_theme

APP_NAME = "tviv Safe"
APP_VERSION = "0.5.0"
DATA_DIR = Path.home() / ".tviv_safe"
AUTO_LOCK_MS = 5 * 60 * 1000
CLIPBOARD_CLEAR_MS = 30 * 1000


class TvivSafeApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.geometry("980x700")
        self.minsize(820, 560)
        self._theme = "dark"
        set_theme(self._theme)
        ctk.set_default_color_theme("blue")

        self.vault = Vault(DATA_DIR)
        self.current_frame: ctk.CTkFrame | None = None
        self._pw_query = self._note_query = self._key_query = self._file_query = ""
        self._idle_job = None
        self._clip_job = None
        self._unlocked = False

        DATA_DIR.mkdir(parents=True, exist_ok=True)
        self.bind_all("<Any-KeyPress>", self._bump_idle)
        self.bind_all("<Any-Button>", self._bump_idle)
        self.bind_all("<Motion>", self._bump_idle)

        if self.vault.is_initialized:
            self.show_unlock()
        else:
            self.show_setup()

    def _bump_idle(self, _event=None):
        if not self._unlocked:
            return
        if self._idle_job is not None:
            self.after_cancel(self._idle_job)
        self._idle_job = self.after(AUTO_LOCK_MS, self._auto_lock)

    def _auto_lock(self):
        if self._unlocked:
            self.vault.lock()
            self._unlocked = False
            self.show_unlock()
            messagebox.showinfo("Блокировка", "Сейф заблокирован из‑за бездействия.")

    def copy_text(self, text: str, label: str = "Скопировано"):
        if not text:
            return
        self.clipboard_clear()
        self.clipboard_append(text)
        self.update()
        if self._clip_job is not None:
            self.after_cancel(self._clip_job)
        self._clip_job = self.after(CLIPBOARD_CLEAR_MS, self._clear_clipboard)
        messagebox.showinfo("Буфер", f"{label}\n(очистится через 30 сек)")

    def _clear_clipboard(self):
        try:
            self.clipboard_clear()
            self.clipboard_append("")
        except Exception:
            pass
        self._clip_job = None

    def clear_frame(self):
        if self.current_frame is not None:
            self.current_frame.destroy()
            self.current_frame = None

    def set_frame(self, frame: ctk.CTkFrame):
        self.clear_frame()
        self.current_frame = frame
        frame.pack(expand=True, fill="both", padx=28, pady=24)

    def show_setup(self):
        self._unlocked = False
        frame = ctk.CTkFrame(self, fg_color="transparent")
        ctk.CTkLabel(frame, text="Добро пожаловать в tviv Safe",
                     font=ctk.CTkFont(size=28, weight="bold")).pack(pady=(10, 6))
        ctk.CTkLabel(frame, text="Создайте мастер-пароль. Его нельзя восстановить.",
                     font=ctk.CTkFont(size=14), text_color="gray70").pack(pady=(0, 22))
        form = ctk.CTkFrame(frame, corner_radius=12)
        form.pack(padx=80, fill="x")
        ctk.CTkLabel(form, text="Мастер-пароль", anchor="w").pack(padx=24, pady=(20, 4), fill="x")
        self.setup_pass1 = ctk.CTkEntry(form, show="•", height=38)
        self.setup_pass1.pack(padx=24, fill="x")
        ctk.CTkLabel(form, text="Повторите пароль", anchor="w").pack(padx=24, pady=(14, 4), fill="x")
        self.setup_pass2 = ctk.CTkEntry(form, show="•", height=38)
        self.setup_pass2.pack(padx=24, fill="x")
        self.setup_error = ctk.CTkLabel(form, text="", text_color="#ff6b6b")
        self.setup_error.pack(padx=24, pady=(8, 0), fill="x")
        ctk.CTkButton(form, text="Создать сейф", height=42, command=self._do_setup).pack(
            padx=24, pady=22, fill="x")
        self.set_frame(frame)

    def _do_setup(self):
        p1, p2 = self.setup_pass1.get(), self.setup_pass2.get()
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

    def show_unlock(self):
        self._unlocked = False
        frame = ctk.CTkFrame(self, fg_color="transparent")
        ctk.CTkLabel(frame, text="tviv Safe", font=ctk.CTkFont(size=32, weight="bold")).pack(pady=(30, 8))
        ctk.CTkLabel(frame, text="Введите мастер-пароль", font=ctk.CTkFont(size=15),
                     text_color="gray70").pack(pady=(0, 18))
        form = ctk.CTkFrame(frame, corner_radius=12)
        form.pack(padx=120, fill="x")
        self.unlock_entry = ctk.CTkEntry(form, show="•", height=40, placeholder_text="Мастер-пароль")
        self.unlock_entry.pack(padx=24, pady=(24, 8), fill="x")
        self.unlock_entry.bind("<Return>", lambda e: self._do_unlock())
        self.unlock_error = ctk.CTkLabel(form, text="", text_color="#ff6b6b")
        self.unlock_error.pack(padx=24, fill="x")
        ctk.CTkButton(form, text="Разблокировать", height=42, command=self._do_unlock).pack(
            padx=24, pady=18, fill="x")
        self.set_frame(frame)
        self.unlock_entry.focus()

    def _do_unlock(self):
        password = self.unlock_entry.get()
        if not password:
            self.unlock_error.configure(text="Введите пароль")
            return
        if self.vault.unlock(password):
            self.show_main()
        else:
            self.unlock_error.configure(text="Неверный мастер-пароль")

    def show_main(self):
        self._unlocked = True
        self._bump_idle()
        frame = ctk.CTkFrame(self, fg_color="transparent")
        top = ctk.CTkFrame(frame, fg_color="transparent")
        top.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(top, text="tviv Safe", font=ctk.CTkFont(size=22, weight="bold")).pack(side="left")
        c = self.vault.counts()
        ctk.CTkLabel(
            top,
            text=f"  {c['passwords']} пар. · {c['notes']} зам. · {c['api_keys']} ключ. · {c['files']} файл.",
            text_color="gray60",
        ).pack(side="left", padx=8)
        ctk.CTkButton(top, text="Тема", width=70, fg_color="#555",
                      command=self._toggle_theme).pack(side="right", padx=(0, 6))
        ctk.CTkButton(top, text="Настройки", width=110, fg_color="#3a4a6b",
                      hover_color="#4a5a7b", command=self._settings).pack(side="right", padx=(0, 8))
        ctk.CTkButton(top, text="Заблокировать", width=130, fg_color="#444", hover_color="#555",
                      command=self._lock).pack(side="right")

        self.tabs = ctk.CTkTabview(frame)
        self.tabs.pack(expand=True, fill="both")
        self.tab_passwords = self.tabs.add("Пароли")
        self.tab_notes = self.tabs.add("Заметки")
        self.tab_keys = self.tabs.add("API-ключи")
        self.tab_files = self.tabs.add("Файлы")
        self._build_passwords_tab()
        self._build_notes_tab()
        self._build_keys_tab()
        self._build_files_tab()
        self.set_frame(frame)

    def _toggle_theme(self):
        self._theme = next_theme(self._theme)
        set_theme(self._theme)

    def _lock(self):
        if self._idle_job is not None:
            self.after_cancel(self._idle_job)
            self._idle_job = None
        self.vault.lock()
        self._unlocked = False
        self.show_unlock()

    def _settings(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Настройки")
        dialog.geometry("440x420")
        dialog.transient(self)
        dialog.grab_set()
        ctk.CTkLabel(dialog, text="Настройки tviv Safe",
                     font=ctk.CTkFont(size=18, weight="bold")).pack(pady=(20, 8))
        ctk.CTkLabel(dialog, text="Автоблокировка: 5 мин · буфер чистится через 30 сек",
                     text_color="gray65").pack(pady=4)
        ctk.CTkButton(dialog, text="Сменить мастер-пароль", height=40,
                      command=lambda: (dialog.destroy(), self._change_password())).pack(
            padx=30, pady=8, fill="x")
        ctk.CTkButton(dialog, text="Сделать резервную копию", height=40, fg_color="#2d5a3d",
                      hover_color="#3a734d", command=lambda: (dialog.destroy(), self._backup())).pack(
            padx=30, pady=6, fill="x")
        ctk.CTkButton(dialog, text="Восстановить из бэкапа", height=40, fg_color="#6b5a2d",
                      hover_color="#8a7435", command=lambda: (dialog.destroy(), self._restore_backup())).pack(
            padx=30, pady=6, fill="x")
        ctk.CTkButton(dialog, text="Закрыть", height=36, fg_color="#444",
                      command=dialog.destroy).pack(padx=30, pady=16, fill="x")

    def _change_password(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Смена мастер-пароля")
        dialog.geometry("400x340")
        dialog.transient(self)
        dialog.grab_set()
        ctk.CTkLabel(dialog, text="Текущий пароль", anchor="w").pack(padx=20, pady=(16, 2), fill="x")
        old_e = ctk.CTkEntry(dialog, show="•", height=34)
        old_e.pack(padx=20, fill="x")
        ctk.CTkLabel(dialog, text="Новый пароль", anchor="w").pack(padx=20, pady=(12, 2), fill="x")
        new_e = ctk.CTkEntry(dialog, show="•", height=34)
        new_e.pack(padx=20, fill="x")
        ctk.CTkLabel(dialog, text="Повтор нового", anchor="w").pack(padx=20, pady=(12, 2), fill="x")
        new2_e = ctk.CTkEntry(dialog, show="•", height=34)
        new2_e.pack(padx=20, fill="x")
        err = ctk.CTkLabel(dialog, text="", text_color="#ff6b6b")
        err.pack(padx=20, pady=6, fill="x")

        def save():
            old, new, new2 = old_e.get(), new_e.get(), new2_e.get()
            if len(new) < 8:
                err.configure(text="Новый пароль ≥ 8 символов")
                return
            if new != new2:
                err.configure(text="Новые пароли не совпадают")
                return
            if self.vault.change_master_password(old, new):
                messagebox.showinfo("Готово", "Мастер-пароль изменён", parent=dialog)
                dialog.destroy()
            else:
                err.configure(text="Неверный текущий пароль")

        ctk.CTkButton(dialog, text="Сохранить", height=40, command=save).pack(padx=20, pady=12, fill="x")

    def _backup(self):
        folder = filedialog.askdirectory(title="Куда сохранить резервную копию")
        if not folder:
            return
        try:
            path = self.vault.export_backup(Path(folder))
            messagebox.showinfo("Бэкап", f"Сохранено в:\n{path}")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def _restore_backup(self):
        folder = filedialog.askdirectory(title="Выбери папку бэкапа (tviv_backup_...)")
        if not folder:
            return
        dialog = ctk.CTkToplevel(self)
        dialog.title("Пароль от бэкапа")
        dialog.geometry("380x200")
        dialog.transient(self)
        dialog.grab_set()
        ctk.CTkLabel(dialog, text="Мастер-пароль этого бэкапа:").pack(pady=(20, 8))
        entry = ctk.CTkEntry(dialog, show="•", height=36)
        entry.pack(padx=24, fill="x")

        def go():
            ok = self.vault.restore_backup(Path(folder), entry.get())
            dialog.destroy()
            if ok:
                messagebox.showinfo("Готово", "Сейф восстановлен из бэкапа.")
                self.show_main()
            else:
                messagebox.showerror("Ошибка", "Неверный пароль или повреждённый бэкап.")

        ctk.CTkButton(dialog, text="Восстановить", height=40, command=go).pack(padx=24, pady=16, fill="x")

    def _build_passwords_tab(self):
        for w in self.tab_passwords.winfo_children():
            w.destroy()
        toolbar = ctk.CTkFrame(self.tab_passwords, fg_color="transparent")
        toolbar.pack(fill="x", pady=(8, 4))
        ctk.CTkButton(toolbar, text="+ Добавить", width=120,
                      command=self._add_password_dialog).pack(side="left")
        ctk.CTkButton(toolbar, text="Генератор", width=110, fg_color="#2d5a3d",
                      hover_color="#3a734d", command=self._password_generator).pack(side="left", padx=8)
        self.pw_search = ctk.CTkEntry(toolbar, placeholder_text="Поиск…", width=220)
        self.pw_search.pack(side="right")
        self.pw_search.bind("<KeyRelease>", lambda e: setattr(self, "_pw_query", self.pw_search.get()) or self._refresh_passwords())
        self.passwords_list = ctk.CTkScrollableFrame(self.tab_passwords)
        self.passwords_list.pack(expand=True, fill="both", pady=6)
        self._refresh_passwords()

    def _refresh_passwords(self):
        for w in self.passwords_list.winfo_children():
            w.destroy()
        items = self.vault.get_passwords(self._pw_query)
        if not items:
            ctk.CTkLabel(self.passwords_list, text="Нет записей", text_color="gray60").pack(pady=30)
            return
        for item in items:
            row = ctk.CTkFrame(self.passwords_list, corner_radius=8)
            row.pack(fill="x", pady=3, padx=2)
            left = ctk.CTkFrame(row, fg_color="transparent")
            left.pack(side="left", fill="x", expand=True, padx=12, pady=8)
            ctk.CTkLabel(left, text=item["title"], font=ctk.CTkFont(size=14, weight="bold"),
                         anchor="w").pack(fill="x")
            ctk.CTkLabel(left, text=f"{item.get('username', '')}  ·  {item.get('url', '')}",
                         text_color="gray65", anchor="w").pack(fill="x")
            btns = ctk.CTkFrame(row, fg_color="transparent")
            btns.pack(side="right", padx=6)
            ctk.CTkButton(btns, text="Копировать", width=90, height=28,
                          command=lambda p=item.get("password", ""): self.copy_text(p, "Пароль скопирован")).pack(
                side="left", padx=2, pady=8)
            ctk.CTkButton(btns, text="Открыть", width=80, height=28, fg_color="#3a4a6b",
                          hover_color="#4a5a7b",
                          command=lambda i=item["id"]: self._view_password(i)).pack(side="left", padx=2, pady=8)
            ctk.CTkButton(btns, text="✕", width=36, height=28, fg_color="#6b2b2b",
                          hover_color="#8a3535",
                          command=lambda i=item["id"]: self._delete_password(i)).pack(side="left", padx=2, pady=8)

    def _add_password_dialog(self, edit_id: str | None = None):
        item = self.vault.get_password(edit_id) if edit_id else None
        dialog = ctk.CTkToplevel(self)
        dialog.title("Редактировать" if item else "Новый пароль")
        dialog.geometry("440x480")
        dialog.transient(self)
        dialog.grab_set()
        fields = {}
        for label, key, show in [
            ("Название", "title", None), ("Логин", "username", None),
            ("Пароль", "password", "•"), ("URL", "url", None), ("Заметка", "notes", None),
        ]:
            ctk.CTkLabel(dialog, text=label, anchor="w").pack(padx=20, pady=(12, 2), fill="x")
            entry = ctk.CTkEntry(dialog, show=show, height=34)
            entry.pack(padx=20, fill="x")
            if item:
                entry.insert(0, item.get(key, "") or "")
            fields[key] = entry

        def toggle():
            fields["password"].configure(show="" if fields["password"].cget("show") == "•" else "•")

        ctk.CTkButton(dialog, text="Показать / скрыть", height=30, fg_color="#444", command=toggle).pack(
            padx=20, pady=(8, 0), fill="x")
        ctk.CTkButton(dialog, text="Сгенерировать", height=30, fg_color="#2d5a3d", hover_color="#3a734d",
                      command=lambda: (fields["password"].delete(0, "end"),
                                       fields["password"].insert(0, generate_password(16)))).pack(
            padx=20, pady=6, fill="x")

        def save():
            title = fields["title"].get().strip()
            if not title:
                messagebox.showwarning("Ошибка", "Укажите название", parent=dialog)
                return
            data = {k: fields[k].get().strip() if k != "password" else fields[k].get() for k in fields}
            if item:
                self.vault.update_password(edit_id, **data)
            else:
                self.vault.add_password(**data)
            dialog.destroy()
            self._refresh_passwords()

        ctk.CTkButton(dialog, text="Сохранить", height=40, command=save).pack(padx=20, pady=14, fill="x")

    def _view_password(self, item_id: str):
        item = self.vault.get_password(item_id)
        if not item:
            return
        dialog = ctk.CTkToplevel(self)
        dialog.title(item["title"])
        dialog.geometry("420x340")
        dialog.transient(self)
        dialog.grab_set()
        for label, value, secret in [
            ("Логин", item.get("username", ""), False),
            ("Пароль", item.get("password", ""), True),
            ("URL", item.get("url", ""), False),
            ("Заметка", item.get("notes", ""), False),
        ]:
            ctk.CTkLabel(dialog, text=label, anchor="w", text_color="gray65").pack(padx=20, pady=(10, 0), fill="x")
            row = ctk.CTkFrame(dialog, fg_color="transparent")
            row.pack(fill="x", padx=20)
            lbl = ctk.CTkLabel(row, text=("••••••••" if secret else (value or "—")), anchor="w",
                               font=ctk.CTkFont(size=14, weight="bold"))
            lbl.pack(side="left", fill="x", expand=True)
            if value:
                ctk.CTkButton(row, text="Копировать", width=90, height=28,
                              command=lambda v=value: self.copy_text(v)).pack(side="right")
            if secret and value:
                ctk.CTkButton(row, text="Показать", width=80, height=28, fg_color="#444",
                              command=lambda l=lbl, v=value: l.configure(text=v)).pack(side="right", padx=4)
        ctk.CTkButton(dialog, text="Редактировать", height=36,
                      command=lambda: (dialog.destroy(), self._add_password_dialog(item_id))).pack(
            padx=20, pady=14, fill="x")

    def _delete_password(self, item_id: str):
        if messagebox.askyesno("Удалить", "Удалить эту запись?"):
            self.vault.delete_password(item_id)
            self._refresh_passwords()

    def _password_generator(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Генератор паролей")
        dialog.geometry("400x280")
        dialog.transient(self)
        dialog.grab_set()
        result = ctk.CTkEntry(dialog, height=40, font=ctk.CTkFont(size=16))
        result.pack(padx=20, pady=(20, 8), fill="x")
        result.insert(0, generate_password(16))
        length_var = ctk.IntVar(value=16)
        ctk.CTkLabel(dialog, text="Длина").pack()
        ctk.CTkSlider(dialog, from_=8, to=32, number_of_steps=24, variable=length_var).pack(
            padx=20, fill="x")

        def regen():
            result.delete(0, "end")
            result.insert(0, generate_password(int(length_var.get())))

        ctk.CTkButton(dialog, text="Сгенерировать", command=regen).pack(padx=20, pady=8, fill="x")
        ctk.CTkButton(dialog, text="Копировать",
                      command=lambda: self.copy_text(result.get())).pack(padx=20, pady=6, fill="x")

    def _build_notes_tab(self):
        for w in self.tab_notes.winfo_children():
            w.destroy()
        toolbar = ctk.CTkFrame(self.tab_notes, fg_color="transparent")
        toolbar.pack(fill="x", pady=(8, 4))
        ctk.CTkButton(toolbar, text="+ Добавить", width=120,
                      command=lambda: self._note_dialog()).pack(side="left")
        self.note_search = ctk.CTkEntry(toolbar, placeholder_text="Поиск…", width=220)
        self.note_search.pack(side="right")
        self.note_search.bind("<KeyRelease>", lambda e: setattr(self, "_note_query", self.note_search.get()) or self._refresh_notes())
        self.notes_list = ctk.CTkScrollableFrame(self.tab_notes)
        self.notes_list.pack(expand=True, fill="both", pady=6)
        self._refresh_notes()

    def _refresh_notes(self):
        for w in self.notes_list.winfo_children():
            w.destroy()
        items = self.vault.get_notes(self._note_query)
        if not items:
            ctk.CTkLabel(self.notes_list, text="Нет заметок", text_color="gray60").pack(pady=30)
            return
        for item in items:
            row = ctk.CTkFrame(self.notes_list, corner_radius=8)
            row.pack(fill="x", pady=3, padx=2)
            left = ctk.CTkFrame(row, fg_color="transparent")
            left.pack(side="left", fill="x", expand=True, padx=12, pady=8)
            ctk.CTkLabel(left, text=item["title"], font=ctk.CTkFont(size=14, weight="bold"),
                         anchor="w").pack(fill="x")
            preview = (item.get("content") or "")[:90]
            ctk.CTkLabel(left, text=preview + ("…" if len(item.get("content", "")) > 90 else ""),
                         text_color="gray65", anchor="w").pack(fill="x")
            btns = ctk.CTkFrame(row, fg_color="transparent")
            btns.pack(side="right", padx=6)
            ctk.CTkButton(btns, text="Открыть", width=80, height=28, fg_color="#3a4a6b",
                          hover_color="#4a5a7b",
                          command=lambda i=item["id"]: self._note_dialog(i)).pack(side="left", padx=2, pady=8)
            ctk.CTkButton(btns, text="✕", width=36, height=28, fg_color="#6b2b2b",
                          hover_color="#8a3535",
                          command=lambda i=item["id"]: self._delete_note(i)).pack(side="left", padx=2, pady=8)

    def _note_dialog(self, edit_id: str | None = None):
        item = self.vault.get_note(edit_id) if edit_id else None
        dialog = ctk.CTkToplevel(self)
        dialog.title("Заметка")
        dialog.geometry("500x440")
        dialog.transient(self)
        dialog.grab_set()
        ctk.CTkLabel(dialog, text="Заголовок", anchor="w").pack(padx=20, pady=(16, 2), fill="x")
        title_entry = ctk.CTkEntry(dialog, height=34)
        title_entry.pack(padx=20, fill="x")
        ctk.CTkLabel(dialog, text="Текст", anchor="w").pack(padx=20, pady=(12, 2), fill="x")
        content_box = ctk.CTkTextbox(dialog, height=240)
        content_box.pack(padx=20, fill="both", expand=True)
        if item:
            title_entry.insert(0, item.get("title", ""))
            content_box.insert("1.0", item.get("content", ""))

        def save():
            title = title_entry.get().strip()
            if not title:
                messagebox.showwarning("Ошибка", "Укажите заголовок", parent=dialog)
                return
            content = content_box.get("1.0", "end").strip()
            if item:
                self.vault.update_note(edit_id, title, content)
            else:
                self.vault.add_note(title, content)
            dialog.destroy()
            self._refresh_notes()

        ctk.CTkButton(dialog, text="Сохранить", height=40, command=save).pack(padx=20, pady=14, fill="x")

    def _delete_note(self, item_id: str):
        if messagebox.askyesno("Удалить", "Удалить заметку?"):
            self.vault.delete_note(item_id)
            self._refresh_notes()

    def _build_keys_tab(self):
        for w in self.tab_keys.winfo_children():
            w.destroy()
        toolbar = ctk.CTkFrame(self.tab_keys, fg_color="transparent")
        toolbar.pack(fill="x", pady=(8, 4))
        ctk.CTkButton(toolbar, text="+ Добавить", width=120,
                      command=lambda: self._key_dialog()).pack(side="left")
        self.key_search = ctk.CTkEntry(toolbar, placeholder_text="Поиск…", width=220)
        self.key_search.pack(side="right")
        self.key_search.bind("<KeyRelease>", lambda e: setattr(self, "_key_query", self.key_search.get()) or self._refresh_keys())
        self.keys_list = ctk.CTkScrollableFrame(self.tab_keys)
        self.keys_list.pack(expand=True, fill="both", pady=6)
        self._refresh_keys()

    def _refresh_keys(self):
        for w in self.keys_list.winfo_children():
            w.destroy()
        items = self.vault.get_api_keys(self._key_query)
        if not items:
            ctk.CTkLabel(self.keys_list, text="Нет API-ключей", text_color="gray60").pack(pady=30)
            return
        for item in items:
            row = ctk.CTkFrame(self.keys_list, corner_radius=8)
            row.pack(fill="x", pady=3, padx=2)
            left = ctk.CTkFrame(row, fg_color="transparent")
            left.pack(side="left", fill="x", expand=True, padx=12, pady=8)
            ctk.CTkLabel(left, text=item["title"], font=ctk.CTkFont(size=14, weight="bold"),
                         anchor="w").pack(fill="x")
            masked = item.get("key", "")
            if len(masked) > 10:
                masked = masked[:4] + "••••••••" + masked[-4:]
            ctk.CTkLabel(left, text=f"{item.get('service', '')}  ·  {masked}",
                         text_color="gray65", anchor="w").pack(fill="x")
            btns = ctk.CTkFrame(row, fg_color="transparent")
            btns.pack(side="right", padx=6)
            ctk.CTkButton(btns, text="Копировать", width=90, height=28,
                          command=lambda k=item.get("key", ""): self.copy_text(k, "Ключ скопирован")).pack(
                side="left", padx=2, pady=8)
            ctk.CTkButton(btns, text="Открыть", width=80, height=28, fg_color="#3a4a6b",
                          hover_color="#4a5a7b",
                          command=lambda i=item["id"]: self._key_dialog(i)).pack(side="left", padx=2, pady=8)
            ctk.CTkButton(btns, text="✕", width=36, height=28, fg_color="#6b2b2b",
                          hover_color="#8a3535",
                          command=lambda i=item["id"]: self._delete_key(i)).pack(side="left", padx=2, pady=8)

    def _key_dialog(self, edit_id: str | None = None):
        item = self.vault.get_api_key(edit_id) if edit_id else None
        dialog = ctk.CTkToplevel(self)
        dialog.title("API-ключ")
        dialog.geometry("420x340")
        dialog.transient(self)
        dialog.grab_set()
        ctk.CTkLabel(dialog, text="Название", anchor="w").pack(padx=20, pady=(16, 2), fill="x")
        title_entry = ctk.CTkEntry(dialog, height=34)
        title_entry.pack(padx=20, fill="x")
        ctk.CTkLabel(dialog, text="Сервис", anchor="w").pack(padx=20, pady=(12, 2), fill="x")
        service_entry = ctk.CTkEntry(dialog, height=34)
        service_entry.pack(padx=20, fill="x")
        ctk.CTkLabel(dialog, text="Ключ", anchor="w").pack(padx=20, pady=(12, 2), fill="x")
        key_entry = ctk.CTkEntry(dialog, height=34, show="•")
        key_entry.pack(padx=20, fill="x")
        if item:
            title_entry.insert(0, item.get("title", ""))
            service_entry.insert(0, item.get("service", ""))
            key_entry.insert(0, item.get("key", ""))

        def toggle():
            key_entry.configure(show="" if key_entry.cget("show") == "•" else "•")

        ctk.CTkButton(dialog, text="Показать / скрыть", height=30, fg_color="#444", command=toggle).pack(
            padx=20, pady=(8, 0), fill="x")

        def save():
            title, key = title_entry.get().strip(), key_entry.get().strip()
            if not title or not key:
                messagebox.showwarning("Ошибка", "Заполните название и ключ", parent=dialog)
                return
            if item:
                self.vault.update_api_key(edit_id, title=title, key=key,
                                          service=service_entry.get().strip())
            else:
                self.vault.add_api_key(title, key, service_entry.get().strip())
            dialog.destroy()
            self._refresh_keys()

        ctk.CTkButton(dialog, text="Сохранить", height=40, command=save).pack(padx=20, pady=14, fill="x")

    def _delete_key(self, item_id: str):
        if messagebox.askyesno("Удалить", "Удалить этот ключ?"):
            self.vault.delete_api_key(item_id)
            self._refresh_keys()

    def _build_files_tab(self):
        for w in self.tab_files.winfo_children():
            w.destroy()
        toolbar = ctk.CTkFrame(self.tab_files, fg_color="transparent")
        toolbar.pack(fill="x", pady=(8, 4))
        ctk.CTkButton(toolbar, text="+ Добавить файл", width=140,
                      command=self._add_file).pack(side="left")
        self.file_search = ctk.CTkEntry(toolbar, placeholder_text="Поиск…", width=220)
        self.file_search.pack(side="right")
        self.file_search.bind("<KeyRelease>", lambda e: setattr(self, "_file_query", self.file_search.get()) or self._refresh_files())
        self.files_list = ctk.CTkScrollableFrame(self.tab_files)
        self.files_list.pack(expand=True, fill="both", pady=6)
        self._refresh_files()

    def _refresh_files(self):
        for w in self.files_list.winfo_children():
            w.destroy()
        items = self.vault.get_files(self._file_query)
        if not items:
            ctk.CTkLabel(self.files_list, text="Нет файлов (макс. 5 МБ каждый)",
                         text_color="gray60").pack(pady=30)
            return
        for item in items:
            row = ctk.CTkFrame(self.files_list, corner_radius=8)
            row.pack(fill="x", pady=3, padx=2)
            left = ctk.CTkFrame(row, fg_color="transparent")
            left.pack(side="left", fill="x", expand=True, padx=12, pady=8)
            ctk.CTkLabel(left, text=item.get("title", ""),
                         font=ctk.CTkFont(size=14, weight="bold"), anchor="w").pack(fill="x")
            size_kb = (item.get("size") or 0) / 1024
            ctk.CTkLabel(left, text=f"{item.get('filename', '')}  ·  {size_kb:.1f} КБ",
                         text_color="gray65", anchor="w").pack(fill="x")
            btns = ctk.CTkFrame(row, fg_color="transparent")
            btns.pack(side="right", padx=6)
            ctk.CTkButton(btns, text="Сохранить как…", width=120, height=28,
                          command=lambda i=item["id"]: self._export_file(i)).pack(side="left", padx=2, pady=8)
            ctk.CTkButton(btns, text="✕", width=36, height=28, fg_color="#6b2b2b",
                          hover_color="#8a3535",
                          command=lambda i=item["id"]: self._delete_file(i)).pack(side="left", padx=2, pady=8)

    def _add_file(self):
        path = filedialog.askopenfilename(title="Выберите файл")
        if not path:
            return
        try:
            self.vault.add_file(Path(path).name, Path(path))
            self._refresh_files()
            messagebox.showinfo("Готово", "Файл добавлен в сейф (зашифрован).")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def _export_file(self, item_id: str):
        dest = filedialog.askdirectory(title="Куда сохранить файл")
        if not dest:
            return
        if self.vault.export_file(item_id, Path(dest)):
            messagebox.showinfo("Готово", "Файл сохранён.")
        else:
            messagebox.showerror("Ошибка", "Не удалось сохранить файл.")

    def _delete_file(self, item_id: str):
        if messagebox.askyesno("Удалить", "Удалить файл из сейфа?"):
            self.vault.delete_file(item_id)
            self._refresh_files()


def main():
    app = TvivSafeApp()
    app.mainloop()


if __name__ == "__main__":
    main()
