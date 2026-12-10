"""Notes keys files mixin"""
from __future__ import annotations
import customtkinter as ctk
from tkinter import messagebox, filedialog
from pathlib import Path


class _RestMixin:
    def _build_notes_tab(self):
        for w in self.tab_notes.winfo_children():
            w.destroy()
        tb = ctk.CTkFrame(self.tab_notes, fg_color="transparent")
        tb.pack(fill="x", pady=(8, 4))
        ctk.CTkButton(tb, text="+ Добавить", width=120, command=lambda: self._note_dialog()).pack(side="left")
        self.note_search = ctk.CTkEntry(tb, placeholder_text="Поиск…", width=220)
        self.note_search.pack(side="right")
        self.note_search.bind(
            "<KeyRelease>",
            lambda e: setattr(self, "_note_query", self.note_search.get()) or self._refresh_notes(),
        )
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
            row = ctk.CTkFrame(self.notes_list, corner_radius=12, fg_color="#151e2f")
            row.pack(fill="x", pady=3, padx=2)
            left = ctk.CTkFrame(row, fg_color="transparent")
            left.pack(side="left", fill="x", expand=True, padx=12, pady=8)
            ctk.CTkLabel(left, text=item["title"], font=ctk.CTkFont(size=14, weight="bold"), anchor="w").pack(fill="x")
            preview = (item.get("content") or "")[:90]
            ctk.CTkLabel(
                left,
                text=preview + ("…" if len(item.get("content") or "") > 90 else ""),
                text_color="gray65", anchor="w",
            ).pack(fill="x")
            btns = ctk.CTkFrame(row, fg_color="transparent")
            btns.pack(side="right", padx=6)
            ctk.CTkButton(
                btns, text="Открыть", width=80, height=28, fg_color="#3a4a6b",
                command=lambda i=item["id"]: self._note_dialog(i),
            ).pack(side="left", padx=2, pady=8)
            ctk.CTkButton(
                btns, text="✕", width=36, height=28, fg_color="#6b2b2b",
                command=lambda i=item["id"]: self._delete_note(i),
            ).pack(side="left", padx=2, pady=8)

    def _note_dialog(self, edit_id=None):
        item = self.vault.get_note(edit_id) if edit_id else None
        d = ctk.CTkToplevel(self)
        d.title("Заметка")
        d.geometry("500x420")
        d.transient(self)
        d.grab_set()
        ctk.CTkLabel(d, text="Заголовок", anchor="w").pack(padx=20, pady=(16, 2), fill="x")
        title_entry = ctk.CTkEntry(d, height=34)
        title_entry.pack(padx=20, fill="x")
        ctk.CTkLabel(d, text="Текст", anchor="w").pack(padx=20, pady=(12, 2), fill="x")
        content_box = ctk.CTkTextbox(d, height=220)
        content_box.pack(padx=20, fill="both", expand=True)
        if item:
            title_entry.insert(0, item.get("title", ""))
            content_box.insert("1.0", item.get("content", ""))

        def save():
            title = title_entry.get().strip()
            if not title:
                messagebox.showwarning("Ошибка", "Укажите заголовок", parent=d)
                return
            content = content_box.get("1.0", "end").strip()
            if item:
                self.vault.update_note(edit_id, title, content)
            else:
                self.vault.add_note(title, content)
            d.destroy()
            self._refresh_notes()

        ctk.CTkButton(d, text="Сохранить", height=40, command=save).pack(padx=20, pady=14, fill="x")

    def _delete_note(self, item_id):
        if messagebox.askyesno("Удалить", "Удалить заметку?"):
            self.vault.delete_note(item_id)
            self._refresh_notes()

    def _build_keys_tab(self):
        for w in self.tab_keys.winfo_children():
            w.destroy()
        tb = ctk.CTkFrame(self.tab_keys, fg_color="transparent")
        tb.pack(fill="x", pady=(8, 4))
        ctk.CTkButton(tb, text="+ Добавить", width=120, command=lambda: self._key_dialog()).pack(side="left")
        self.key_search = ctk.CTkEntry(tb, placeholder_text="Поиск…", width=220)
        self.key_search.pack(side="right")
        self.key_search.bind(
            "<KeyRelease>",
            lambda e: setattr(self, "_key_query", self.key_search.get()) or self._refresh_keys(),
        )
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
            ctk.CTkLabel(left, text=item["title"], font=ctk.CTkFont(size=14, weight="bold"), anchor="w").pack(fill="x")
            masked = item.get("key", "")
            if len(masked) > 10:
                masked = masked[:4] + "••••••••" + masked[-4:]
            ctk.CTkLabel(
                left, text=f"{item.get('service', '')}  ·  {masked}", text_color="gray65", anchor="w"
            ).pack(fill="x")
            btns = ctk.CTkFrame(row, fg_color="transparent")
            btns.pack(side="right", padx=6)
            ctk.CTkButton(
                btns, text="Копировать", width=90, height=28,
                command=lambda k=item.get("key", ""): self.copy_text(k, "Ключ скопирован"),
            ).pack(side="left", padx=2, pady=8)
            ctk.CTkButton(
                btns, text="Открыть", width=80, height=28, fg_color="#3a4a6b",
                command=lambda i=item["id"]: self._key_dialog(i),
            ).pack(side="left", padx=2, pady=8)
            ctk.CTkButton(
                btns, text="✕", width=36, height=28, fg_color="#6b2b2b",
                command=lambda i=item["id"]: self._delete_key(i),
            ).pack(side="left", padx=2, pady=8)

    def _key_dialog(self, edit_id=None):
        item = self.vault.get_api_key(edit_id) if edit_id else None
        d = ctk.CTkToplevel(self)
        d.title("API-ключ")
        d.geometry("420x320")
        d.transient(self)
        d.grab_set()
        ctk.CTkLabel(d, text="Название", anchor="w").pack(padx=20, pady=(16, 2), fill="x")
        title_entry = ctk.CTkEntry(d, height=34)
        title_entry.pack(padx=20, fill="x")
        ctk.CTkLabel(d, text="Сервис", anchor="w").pack(padx=20, pady=(12, 2), fill="x")
        service_entry = ctk.CTkEntry(d, height=34)
        service_entry.pack(padx=20, fill="x")
        ctk.CTkLabel(d, text="Ключ", anchor="w").pack(padx=20, pady=(12, 2), fill="x")
        key_entry = ctk.CTkEntry(d, height=34, show="•")
        key_entry.pack(padx=20, fill="x")
        if item:
            title_entry.insert(0, item.get("title", ""))
            service_entry.insert(0, item.get("service", ""))
            key_entry.insert(0, item.get("key", ""))

        def toggle():
            key_entry.configure(show="" if key_entry.cget("show") == "•" else "•")

        ctk.CTkButton(d, text="Показать / скрыть", height=30, fg_color="#444", command=toggle).pack(
            padx=20, pady=8, fill="x"
        )

        def save():
            title, key = title_entry.get().strip(), key_entry.get().strip()
            if not title or not key:
                messagebox.showwarning("Ошибка", "Заполните поля", parent=d)
                return
            if item:
                self.vault.update_api_key(
                    edit_id, title=title, key=key, service=service_entry.get().strip()
                )
            else:
                self.vault.add_api_key(title, key, service_entry.get().strip())
            d.destroy()
            self._refresh_keys()

        ctk.CTkButton(d, text="Сохранить", height=40, command=save).pack(padx=20, pady=14, fill="x")

    def _delete_key(self, item_id):
        if messagebox.askyesno("Удалить", "Удалить ключ?"):
            self.vault.delete_api_key(item_id)
            self._refresh_keys()

    def _build_files_tab(self):
        for w in self.tab_files.winfo_children():
            w.destroy()
        tb = ctk.CTkFrame(self.tab_files, fg_color="transparent")
        tb.pack(fill="x", pady=(8, 4))
        ctk.CTkButton(tb, text="+ Добавить файл", width=140, command=self._add_file).pack(side="left")
        self.file_search = ctk.CTkEntry(tb, placeholder_text="Поиск…", width=220)
        self.file_search.pack(side="right")
        self.file_search.bind(
            "<KeyRelease>",
            lambda e: setattr(self, "_file_query", self.file_search.get()) or self._refresh_files(),
        )
        self.files_list = ctk.CTkScrollableFrame(self.tab_files)
        self.files_list.pack(expand=True, fill="both", pady=6)
        self._refresh_files()

    def _refresh_files(self):
        for w in self.files_list.winfo_children():
            w.destroy()
        items = self.vault.get_files(self._file_query)
        if not items:
            ctk.CTkLabel(self.files_list, text="Нет файлов (макс. 5 МБ)", text_color="gray60").pack(pady=30)
            return
        for item in items:
            row = ctk.CTkFrame(self.files_list, corner_radius=8)
            row.pack(fill="x", pady=3, padx=2)
            left = ctk.CTkFrame(row, fg_color="transparent")
            left.pack(side="left", fill="x", expand=True, padx=12, pady=8)
            ctk.CTkLabel(
                left, text=item.get("title", ""), font=ctk.CTkFont(size=14, weight="bold"), anchor="w"
            ).pack(fill="x")
            size_kb = (item.get("size") or 0) / 1024
            ctk.CTkLabel(
                left,
                text=f"{item.get('filename', '')}  ·  {size_kb:.1f} КБ",
                text_color="gray65", anchor="w",
            ).pack(fill="x")
            btns = ctk.CTkFrame(row, fg_color="transparent")
            btns.pack(side="right", padx=6)
            ctk.CTkButton(
                btns, text="Сохранить как…", width=120, height=28,
                command=lambda i=item["id"]: self._export_file(i),
            ).pack(side="left", padx=2, pady=8)
            ctk.CTkButton(
                btns, text="✕", width=36, height=28, fg_color="#6b2b2b",
                command=lambda i=item["id"]: self._delete_file(i),
            ).pack(side="left", padx=2, pady=8)

    def _add_file(self):
        path = filedialog.askopenfilename(title="Файл")
        if not path:
            return
        try:
            self.vault.add_file(Path(path).name, Path(path))
            self._refresh_files()
            messagebox.showinfo("Готово", "Файл добавлен")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def _export_file(self, item_id):
        dest = filedialog.askdirectory(title="Куда")
        if not dest:
            return
        if self.vault.export_file(item_id, Path(dest)):
            messagebox.showinfo("Готово", "Сохранено")
        else:
            messagebox.showerror("Ошибка", "Не удалось")

    def _delete_file(self, item_id):
        if messagebox.askyesno("Удалить", "Удалить файл?"):
            self.vault.delete_file(item_id)
            self._refresh_files()
