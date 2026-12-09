"""
tviv Safe - Локальный защищённый сейф
"""

import customtkinter as ctk
from pathlib import Path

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
        # Временный заглушечный экран
        label = ctk.CTkLabel(
            self,
            text="tviv Safe\n\nСкоро здесь будет защищённый сейф",
            font=ctk.CTkFont(size=24, weight="bold"),
            justify="center"
        )
        label.pack(expand=True)


def main():
    # Создаём папку данных, если её нет
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    app = TvivSafeApp()
    app.mainloop()


if __name__ == "__main__":
    main()
