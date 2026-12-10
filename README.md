# TVIV Safe

Локальный защищённый сейф для паролей, заметок, API-ключей и файлов.
Это настольная версия экосистемы TVIV; Android-прототип находится отдельно
в папке `android/` и не использует ту же базу данных.

## Скачать для ПК

- **Windows x64:** [последняя сборка](https://github.com/hello666kuliam-alt/tviv-safe/releases/tag/desktop-latest)
- **Linux x64:** [последняя сборка](https://github.com/hello666kuliam-alt/tviv-safe/releases/tag/desktop-latest)
- [Все сборки и запуски CI](https://github.com/hello666kuliam-alt/tviv-safe/actions)

Архивы в rolling-релизе обновляются после успешной сборки ветки `main`.
На Windows скачай `tviv-safe-windows-x64.zip`, на Linux — `tviv-safe-linux-x64.zip`.

## Возможности

- Пароли, заметки, API-ключи и зашифрованные файлы
- Поиск, редактирование, избранное и генератор паролей
- Индикатор силы пароля
- Резервное копирование и восстановление
- Автоблокировка, выбор темы и очистка буфера обмена
- AES-256-GCM и Argon2id

## Запуск из исходников

Требуется Python 3.10+.

```bash
python -m pip install -r requirements.txt
python src/main.py
```

## Сборка

Windows: запусти `build.bat` из корня проекта.
Linux: `./build/linux/build.sh`.

Сборка использует изолированное окружение `.build-venv` и общую конфигурацию
PyInstaller `tviv_safe.spec`. На выходе получается один исполняемый файл
в папке `dist/`.

GitHub Actions автоматически собирает Windows x64 и Linux x64 после
изменений в `main`. Для формального релиза создай тег вида `v0.5.2`.

## Данные

`%USERPROFILE%\\.tviv_safe` на Windows и `~/.tviv_safe` на Linux.
Файлы данных не включаются в EXE или сборочные архивы.
