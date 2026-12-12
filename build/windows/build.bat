@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0..\.."
if errorlevel 1 goto fail

echo ========================================
echo   TVIV Safe - сборка Windows EXE
echo ========================================
echo.

set "PY_CMD="
where py >nul 2>&1
if not errorlevel 1 set "PY_CMD=py -3"
if not defined PY_CMD (
    where python >nul 2>&1
    if not errorlevel 1 set "PY_CMD=python"
)
if not defined PY_CMD (
    echo [ОШИБКА] Python не найден. Установи Python 3.11+ и включи Add Python to PATH.
    goto fail
)

%PY_CMD% -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)"
if errorlevel 1 (
    echo [ОШИБКА] Нужен Python 3.10 или новее.
    goto fail
)

if not exist ".build-venv\Scripts\python.exe" (
    echo [1/4] Создаю отдельное окружение сборки...
    %PY_CMD% -m venv .build-venv
    if errorlevel 1 goto fail
)

call ".build-venv\Scripts\activate.bat"
if errorlevel 1 goto fail

echo [2/4] Обновляю pip и устанавливаю зависимости...
python -m pip install --upgrade pip
if errorlevel 1 goto fail
python -m pip install -r requirements.txt
if errorlevel 1 goto fail

echo [3/4] Собираю приложение...
python -m PyInstaller --clean --noconfirm tviv_safe.spec
if errorlevel 1 goto fail

if not exist "dist\tviv-safe.exe" (
    echo [ОШИБКА] PyInstaller завершился без dist\tviv-safe.exe
    goto fail
)

if not exist "build\windows" mkdir "build\windows"
copy /Y "dist\tviv-safe.exe" "build\windows\tviv-safe.exe" >nul
if errorlevel 1 goto fail

echo.
echo [4/4] Сборка завершена!
echo Файл: %CD%\dist\tviv-safe.exe
echo Копия: %CD%\build\windows\tviv-safe.exe
echo.
pause
exit /b 0

:fail
echo.
echo [ОШИБКА] Сборка TVIV Safe не завершена. Проверь сообщения выше.
echo.
pause
exit /b 1
