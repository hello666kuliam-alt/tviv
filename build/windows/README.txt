TVIV Safe — Windows
===================

Готовый файл (если уже собран):
  build/windows/tviv-safe.exe

Собрать заново из исходников:
  1. Установи Python 3.11+ (галочка Add to PATH)
  2. В корне проекта запусти:
       build.bat
     или:
       build\windows\build.bat
  3. Готовые файлы:
       dist\tviv-safe.exe
       build\windows\tviv-safe.exe

Полный код приложения:
  src/main.py
  src/ui_main.py, ui_core.py, ui_passwords.py, ui_rest.py
  src/vault.py, crypto.py, ...
  tviv_safe.spec  — конфиг PyInstaller
