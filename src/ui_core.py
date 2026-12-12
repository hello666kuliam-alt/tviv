"""TVIV Safe v0.5.3 core mixin — desktop Windows/Linux"""
from __future__ import annotations
import sys
from pathlib import Path
_SRC = Path(__file__).resolve().parent
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))
import customtkinter as ctk
from tkinter import messagebox, filedialog
from vault import Vault
from app_helpers import set_theme, next_theme
from settings_store import SettingsStore
from export_csv import export_passwords_csv

APP_NAME, APP_VERSION = "TVIV Safe", "0.5.3"
DATA_DIR = Path.home() / ".tviv_safe"


class _CoreMixin:
    def __init__(self):
        super().__init__()
        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.geometry("1040x720")
        self.minsize(900, 620)
        ctk.set_default_color_theme("dark-blue")
        self.vault = Vault(DATA_DIR)
        self.settings = SettingsStore(DATA_DIR)
        self._theme = self.settings.get("theme", "dark")
        set_theme(self._theme)
        self.current_frame = None
        self._pw_query = self._note_query = self._key_query = self._file_query = ""
        self._idle_job = self._clip_job = None
        self._unlocked = False
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        for e in ("<Any-KeyPress>", "<Any-Button>", "<Motion>"):
            self.bind_all(e, self._bump_idle)
        (self.show_unlock if self.vault.is_initialized else self.show_setup)()

    def _bump_idle(self, _e=None):
        if not self._unlocked:
            return
        if self._idle_job:
            self.after_cancel(self._idle_job)
        self._idle_job = self.after(self.settings.auto_lock_ms, self._auto_lock)

    def _auto_lock(self):
        if self._unlocked:
            self.vault.lock()
            self._unlocked = False
            self.show_unlock()
            messagebox.showinfo("Блокировка", "Сейф заблокирован из‑за бездействия.")

    def copy_text(self, text, label="Скопировано"):
        if not text:
            return
        self.clipboard_clear()
        self.clipboard_append(text)
        self.update()
        if self._clip_job:
            self.after_cancel(self._clip_job)
        sec = int(self.settings.get("clipboard_clear_seconds", 30))
        self._clip_job = self.after(self.settings.clipboard_clear_ms, self._clear_clipboard)
        messagebox.showinfo("Буфер", f"{label}\n(очистится через {sec} сек)")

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

    def set_frame(self, frame):
        self.clear_frame()
        self.current_frame = frame
        frame.pack(expand=True, fill="both", padx=28, pady=24)

    def show_setup(self):
        self._unlocked = False
        frame = ctk.CTkFrame(self, fg_color="transparent")
        ctk.CTkLabel(frame, text="Добро пожаловать в TVIV Safe", font=ctk.CTkFont(size=28, weight="bold")).pack(pady=(10, 6))
        ctk.CTkLabel(frame, text="Создайте мастер-пароль. Его нельзя восстановить.", font=ctk.CTkFont(size=14), text_color="gray70").pack(pady=(0, 22))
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
        ctk.CTkButton(form, text="Создать сейф", height=42, command=self._do_setup).pack(padx=24, pady=22, fill="x")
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
        ctk.CTkLabel(frame, text="TVIV Safe", font=ctk.CTkFont(size=32, weight="bold")).pack(pady=(30, 8))
        ctk.CTkLabel(frame, text="Введите мастер-пароль", font=ctk.CTkFont(size=15), text_color="gray70").pack(pady=(0, 18))
        form = ctk.CTkFrame(frame, corner_radius=12)
        form.pack(padx=120, fill="x")
        self.unlock_entry = ctk.CTkEntry(form, show="•", height=40, placeholder_text="Мастер-пароль")
        self.unlock_entry.pack(padx=24, pady=(24, 8), fill="x")
        self.unlock_entry.bind("<Return>", lambda e: self._do_unlock())
        self.unlock_error = ctk.CTkLabel(form, text="", text_color="#ff6b6b")
        self.unlock_error.pack(padx=24, fill="x")
        ctk.CTkButton(form, text="Разблокировать", height=42, command=self._do_unlock).pack(padx=24, pady=18, fill="x")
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
        top = ctk.CTkFrame(frame, fg_color="#111827", corner_radius=14)
        top.pack(fill="x", pady=(0, 14), padx=2)
        ctk.CTkLabel(top, text="TVIV Safe", font=ctk.CTkFont(size=22, weight="bold")).pack(side="left", padx=12, pady=10)
        c = self.vault.counts()
        ctk.CTkLabel(
            top,
            text=f"  {c['passwords']} пар. · {c['notes']} зам. · {c['api_keys']} ключ. · {c['files']} файл.",
            text_color="gray60",
        ).pack(side="left", padx=8)
        ctk.CTkButton(top, text="Тема", width=70, fg_color="#555", command=self._toggle_theme).pack(side="right", padx=(0, 6), pady=8)
        ctk.CTkButton(top, text="Настройки", width=110, fg_color="#3a4a6b", hover_color="#4a5a7b", command=self._settings).pack(side="right", padx=(0, 8), pady=8)
        ctk.CTkButton(top, text="Заблокировать", width=130, fg_color="#444", hover_color="#555", command=self._lock).pack(side="right", pady=8)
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
        self.settings.set("theme", self._theme)

    def _lock(self):
        if self._idle_job:
            self.after_cancel(self._idle_job)
            self._idle_job = None
        self.vault.lock()
        self._unlocked = False
        self.show_unlock()

    def _settings(self):
        d = ctk.CTkToplevel(self)
        d.title("Настройки")
        d.geometry("440x500")
        d.transient(self)
        d.grab_set()
        ctk.CTkLabel(d, text="Настройки TVIV Safe", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=(20, 8))
        mins = int(self.settings.get("auto_lock_minutes", 5))
        ctk.CTkLabel(d, text=f"Автолок: {mins} мин", text_color="gray65").pack()
        lock_var = ctk.IntVar(value=mins)
        ctk.CTkSlider(d, from_=1, to=30, number_of_steps=29, variable=lock_var).pack(padx=30, fill="x")

        def save_lock():
            self.settings.set("auto_lock_minutes", int(lock_var.get()))
            messagebox.showinfo("Ок", "Сохранено", parent=d)

        ctk.CTkButton(d, text="Сохранить автолок", height=32, fg_color="#555", command=save_lock).pack(padx=30, pady=6, fill="x")
        ctk.CTkButton(d, text="Сменить мастер-пароль", height=40, command=lambda: (d.destroy(), self._change_password())).pack(padx=30, pady=6, fill="x")
        ctk.CTkButton(d, text="Резервная копия", height=40, fg_color="#2d5a3d", hover_color="#3a734d", command=lambda: (d.destroy(), self._backup())).pack(padx=30, pady=6, fill="x")
        ctk.CTkButton(d, text="Восстановить бэкап", height=40, fg_color="#6b5a2d", hover_color="#8a7435", command=lambda: (d.destroy(), self._restore_backup())).pack(padx=30, pady=6, fill="x")
        ctk.CTkButton(d, text="Экспорт паролей CSV", height=40, fg_color="#2d4a6b", hover_color="#3a5a7b", command=lambda: (d.destroy(), self._export_csv())).pack(padx=30, pady=6, fill="x")
        ctk.CTkButton(d, text="Закрыть", height=36, fg_color="#444", command=d.destroy).pack(padx=30, pady=12, fill="x")

    def _export_csv(self):
        path = filedialog.asksaveasfilename(title="CSV", defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if not path:
            return
        try:
            export_passwords_csv(self.vault.get_passwords(), Path(path))
            messagebox.showinfo("CSV", "Готово. Файл содержит пароли открытым текстом!")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def _change_password(self):
        d = ctk.CTkToplevel(self)
        d.title("Смена пароля")
        d.geometry("400x320")
        d.transient(self)
        d.grab_set()
        ctk.CTkLabel(d, text="Текущий", anchor="w").pack(padx=20, pady=(16, 2), fill="x")
        old_e = ctk.CTkEntry(d, show="•", height=34)
        old_e.pack(padx=20, fill="x")
        ctk.CTkLabel(d, text="Новый", anchor="w").pack(padx=20, pady=(12, 2), fill="x")
        new_e = ctk.CTkEntry(d, show="•", height=34)
        new_e.pack(padx=20, fill="x")
        ctk.CTkLabel(d, text="Повтор", anchor="w").pack(padx=20, pady=(12, 2), fill="x")
        new2_e = ctk.CTkEntry(d, show="•", height=34)
        new2_e.pack(padx=20, fill="x")
        err = ctk.CTkLabel(d, text="", text_color="#ff6b6b")
        err.pack(padx=20, pady=6, fill="x")

        def save():
            old, new, new2 = old_e.get(), new_e.get(), new2_e.get()
            if len(new) < 8:
                err.configure(text="≥ 8 символов")
                return
            if new != new2:
                err.configure(text="Не совпадают")
                return
            if self.vault.change_master_password(old, new):
                messagebox.showinfo("Готово", "Изменён", parent=d)
                d.destroy()
            else:
                err.configure(text="Неверный текущий пароль")

        ctk.CTkButton(d, text="Сохранить", height=40, command=save).pack(padx=20, pady=12, fill="x")

    def _backup(self):
        folder = filedialog.askdirectory(title="Куда сохранить")
        if not folder:
            return
        try:
            path = self.vault.export_backup(Path(folder))
            messagebox.showinfo("Бэкап", f"Сохранено:\n{path}")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def _restore_backup(self):
        folder = filedialog.askdirectory(title="Папка бэкапа")
        if not folder:
            return
        d = ctk.CTkToplevel(self)
        d.title("Пароль бэкапа")
        d.geometry("380x200")
        d.transient(self)
        d.grab_set()
        ctk.CTkLabel(d, text="Мастер-пароль бэкапа:").pack(pady=(20, 8))
        entry = ctk.CTkEntry(d, show="•", height=36)
        entry.pack(padx=24, fill="x")

        def go():
            ok = self.vault.restore_backup(Path(folder), entry.get())
            d.destroy()
            if ok:
                messagebox.showinfo("Готово", "Восстановлено")
                self.show_main()
            else:
                messagebox.showerror("Ошибка", "Неверный пароль или бэкап")

        ctk.CTkButton(d, text="Восстановить", height=40, command=go).pack(padx=24, pady=16, fill="x")
