@echo off
echo Building tviv Safe .exe...
echo.

pyinstaller --noconfirm --onefile --windowed ^
    --name "tviv Safe" ^
    --add-data "src;src" ^
    --hidden-import=customtkinter ^
    --hidden-import=cryptography ^
    --hidden-import=argon2 ^
    --hidden-import=pyotp ^
    --hidden-import=qrcode ^
    src/main.py

echo.
echo Готово! Файл находится в папке dist\
pause
