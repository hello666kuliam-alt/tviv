"""Password tab mixin"""
from __future__ import annotations
import customtkinter as ctk
from tkinter import messagebox
from password_gen import generate_password
from password_strength import score_password


class _PasswordMixin:
    def _build_passwords_tab(self):
        for w in self.tab_passwords.winfo_children():
            w.destroy()
        tb = ctk.CTkFrame(self.tab_passwords, fg_color="transparent")
        tb.pack(fill="x", pady=(8, 4))
        ctk.CTkButton(tb, text="+ Добавить", width=120, command=self._add_password_dialog).pack(side="left")
        ctk.CTkButton(
            tb, text="Генератор", width=110, fg_color="#2d5a3d", hover_color="#3a734d",
            command=self._password_generator,
        ).pack(side="left", padx=8)
        self.pw_search = ctk.CTkEntry(tb, placeholder_text="Поиск…", width=220)
        self.pw_search.pack(side="right")
        self.pw_search.bind(
            "<KeyRelease>",
            lambda e: setattr(self, "_pw_query", self.pw_search.get()) or self._refresh_passwords(),
        )
        self.passwords_list = ctk.CTkScrollableFrame(self.tab_passwords)
        self.passwords_list.pack(expand=True, fill="both", pady=6)
        self._refresh_passwords()

    def _toggle_fav(self, item_id):
        self.vault.toggle_favorite_password(item_id)
        self._refresh_passwords()

    def _refresh_passwords(self):
        for w in self.passwords_list.winfo_children():
            w.destroy()
        items = self.vault.get_passwords(self._pw_query)
        if not items:
            ctk.CTkLabel(self.passwords_list, text="Нет записей", text_color="gray60").pack(pady=30)
            return
        for item in items:
            row = ctk.CTkFrame(self.passwords_list, corner_radius=12, fg_color="#151e2f")
            row.pack(fill="x", pady=3, padx=2)
            left = ctk.CTkFrame(row, fg_color="transparent")
            left.pack(side="left", fill="x", expand=True, padx=12, pady=8)
            star = "★" if item.get("favorite") else "☆"
            ctk.CTkLabel(
                left, text=f"{star} {item['title']}",
                font=ctk.CTkFont(size=14, weight="bold"), anchor="w",
            ).pack(fill="x")
            ctk.CTkLabel(
                left,
                text=f"{item.get('username', '')}  ·  {item.get('url', '')}",
                text_color="gray65", anchor="w",
            ).pack(fill="x")
            btns = ctk.CTkFrame(row, fg_color="transparent")
            btns.pack(side="right", padx=6)
            ctk.CTkButton(
                btns, text=star, width=36, height=28, fg_color="#5a4a20", hover_color="#6a5a30",
                command=lambda i=item["id"]: self._toggle_fav(i),
            ).pack(side="left", padx=2, pady=8)
            ctk.CTkButton(
                btns, text="Копировать", width=90, height=28,
                command=lambda p=item.get("password", ""): self.copy_text(p, "Пароль скопирован"),
            ).pack(side="left", padx=2, pady=8)
            ctk.CTkButton(
                btns, text="Открыть", width=80, height=28, fg_color="#3a4a6b", hover_color="#4a5a7b",
                command=lambda i=item["id"]: self._view_password(i),
            ).pack(side="left", padx=2, pady=8)
            ctk.CTkButton(
                btns, text="✕", width=36, height=28, fg_color="#6b2b2b", hover_color="#8a3535",
                command=lambda i=item["id"]: self._delete_password(i),
            ).pack(side="left", padx=2, pady=8)

    def _add_password_dialog(self, edit_id=None):
        item = self.vault.get_password(edit_id) if edit_id else None
        d = ctk.CTkToplevel(self)
        d.title("Пароль")
        d.geometry("440x500")
        d.transient(self)
        d.grab_set()
        fields = {}
        for label, key, show in [
            ("Название", "title", None),
            ("Логин", "username", None),
            ("Пароль", "password", "•"),
            ("URL", "url", None),
            ("Заметка", "notes", None),
        ]:
            ctk.CTkLabel(d, text=label, anchor="w").pack(padx=20, pady=(10, 2), fill="x")
            e = ctk.CTkEntry(d, show=show, height=34)
            e.pack(padx=20, fill="x")
            if item:
                e.insert(0, item.get(key, "") or "")
            fields[key] = e
        strength_lbl = ctk.CTkLabel(d, text="Сила: —", text_color="gray65")
        strength_lbl.pack(padx=20, pady=4, fill="x")

        def update_strength(*_):
            _s, label, color = score_password(fields["password"].get())
            strength_lbl.configure(text=f"Сила: {label}", text_color=color)

        fields["password"].bind("<KeyRelease>", update_strength)

        def toggle():
            fields["password"].configure(
                show="" if fields["password"].cget("show") == "•" else "•"
            )

        def do_gen():
            fields["password"].delete(0, "end")
            fields["password"].insert(0, generate_password(16))
            update_strength()

        ctk.CTkButton(d, text="Показать / скрыть", height=30, fg_color="#444", command=toggle).pack(
            padx=20, pady=4, fill="x"
        )
        ctk.CTkButton(
            d, text="Сгенерировать", height=30, fg_color="#2d5a3d", hover_color="#3a734d", command=do_gen
        ).pack(padx=20, pady=4, fill="x")
        update_strength()

        def save():
            title = fields["title"].get().strip()
            if not title:
                messagebox.showwarning("Ошибка", "Укажите название", parent=d)
                return
            data = {
                k: fields[k].get().strip() if k != "password" else fields[k].get()
                for k in fields
            }
            if item:
                self.vault.update_password(edit_id, **data)
            else:
                self.vault.add_password(**data)
            d.destroy()
            self._refresh_passwords()

        ctk.CTkButton(d, text="Сохранить", height=40, command=save).pack(padx=20, pady=12, fill="x")

    def _view_password(self, item_id):
        item = self.vault.get_password(item_id)
        if not item:
            return
        d = ctk.CTkToplevel(self)
        d.title(item["title"])
        d.geometry("420x320")
        d.transient(self)
        d.grab_set()
        for label, value, secret in [
            ("Логин", item.get("username", ""), False),
            ("Пароль", item.get("password", ""), True),
            ("URL", item.get("url", ""), False),
        ]:
            ctk.CTkLabel(d, text=label, anchor="w", text_color="gray65").pack(
                padx=20, pady=(10, 0), fill="x"
            )
            row = ctk.CTkFrame(d, fg_color="transparent")
            row.pack(fill="x", padx=20)
            lbl = ctk.CTkLabel(
                row,
                text=("••••••••" if secret else (value or "—")),
                anchor="w",
                font=ctk.CTkFont(size=14, weight="bold"),
            )
            lbl.pack(side="left", fill="x", expand=True)
            if value:
                ctk.CTkButton(
                    row, text="Копировать", width=90, height=28,
                    command=lambda v=value: self.copy_text(v),
                ).pack(side="right")
            if secret and value:
                ctk.CTkButton(
                    row, text="Показать", width=80, height=28, fg_color="#444",
                    command=lambda l=lbl, v=value: l.configure(text=v),
                ).pack(side="right", padx=4)
        ctk.CTkButton(
            d, text="Редактировать", height=36,
            command=lambda: (d.destroy(), self._add_password_dialog(item_id)),
        ).pack(padx=20, pady=14, fill="x")

    def _delete_password(self, item_id):
        if messagebox.askyesno("Удалить", "Удалить запись?"):
            self.vault.delete_password(item_id)
            self._refresh_passwords()

    def _password_generator(self):
        d = ctk.CTkToplevel(self)
        d.title("Генератор")
        d.geometry("400x260")
        d.transient(self)
        d.grab_set()
        result = ctk.CTkEntry(d, height=40, font=ctk.CTkFont(size=16))
        result.pack(padx=20, pady=(20, 8), fill="x")
        result.insert(0, generate_password(16))
        length_var = ctk.IntVar(value=16)
        ctk.CTkSlider(d, from_=8, to=32, number_of_steps=24, variable=length_var).pack(
            padx=20, fill="x"
        )

        def regen():
            result.delete(0, "end")
            result.insert(0, generate_password(int(length_var.get())))

        ctk.CTkButton(d, text="Сгенерировать", command=regen).pack(padx=20, pady=8, fill="x")
        ctk.CTkButton(
            d, text="Копировать", command=lambda: self.copy_text(result.get())
        ).pack(padx=20, pady=6, fill="x")
