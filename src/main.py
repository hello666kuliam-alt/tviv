"""
tviv Safe - Локальный защищённый сейф
"""

import customtkinter as ctk
from pathlib import Path
import sys

# Настройки приложения
APP_NAME = "tviv Safe"
APP_VERSION = "0.1.0"
DATA_DIR = Path.home() / ".tviv_safe"


class TvivSafeApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.geometry("900x600")
        self.minsize(700, 500)

        # Тема
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self._build_ui()

    def _build_ui(self):
        # Главный контейнер
        self.main_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_frame.pack(expand=True, fill="both", padx=40, pady=40)

        # Заголовок
        title = ctk.CTkLabel(
            self.main_frame,
            text="tviv Safe",
            font=ctk.CTkFont(size=36, weight="bold")
        )
        title.pack(pady=(40, 10))

        subtitle = ctk.CTkLabel(
            self.main_frame,
            text="Защищённый локальный сейф",
            font=ctk.CTkFont(size=16),
            text_color="gray70"
        )
        subtitle.pack(pady=(0, 40))

        # Карточка статуса
        card = ctk.CTkFrame(self.main_frame, corner_radius=12)
        card.pack(pady=20, padx=60, fill="x")

        status_label = ctk.CTkLabel(
            card,
            text="Версия 0.1.0\n\nСейчас доступен только каркас приложения.\nШифрование и хранение данных уже подготовлены.\n\nСледующий шаг — экран создания мастер-пароля.",
            font=ctk.CTkFont(size=14),
            justify="center"
        )
        status_label.pack(padx=30, pady=30)

        # Кнопка выхода
        exit_btn = ctk.CTkButton(
            self.main_frame,
            text="Закрыть",
            width=160,
            height=40,
            command=self.destroy
        )
        exit_btn.pack(pady=30)


def main():
    # Создаём папку данных, если её нет
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    app = TvivSafeApp()
    app.mainloop()


if __name__ == "__main__":
    main()
