@echo off
chcp 65001 >nul
echo ========================================
echo   Сборка tviv Safe в .exe
echo ========================================
echo.

:: Проверяем, установлен ли Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ОШИБКА] Python не найден!
    echo Установи Python 3.11+ с https://python.org
    pause
    exit /b 1
)

echo [1/3] Устанавливаю зависимости...
pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo [ОШИБКА] Не удалось установить зависимости
    pause
    exit /b 1
)

echo [2/3] Собираю .exe (это может занять 1-2 минуты)...
pyinstaller --noconfirm tviv_safe.spec
if errorlevel 1 (
    echo [ОШИБКА] Сборка не удалась
    pause
    exit /b 1
)

echo.
echo [3/3] Готово!
echo.
echo Файл находится здесь:
echo   dist\tviv Safe.exe
echo.
echo ========================================
pause
