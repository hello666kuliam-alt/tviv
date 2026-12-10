# tviv Safe

**Локальный защищённый сейф** для паролей, заметок, API-ключей и файлов.

https://github.com/hello666kuliam-alt/tviv-safe

## v0.4

- Пароли / заметки / API-ключи / **файлы** (до 5 МБ, шифруются)
- Поиск, копирование, просмотр, редактирование
- Генератор паролей
- **Настройки:** смена мастер-пароля, резервная копия
- **Автоблокировка** через 5 минут бездействия
- AES-256-GCM + Argon2id

## Запуск

```bash
pip install -r requirements.txt
python src/main.py
```

## Сборка

- Windows: `build\windows\build.bat`
- Linux: `./build/linux/build.sh`

## Данные

`~/.tviv_safe` (Linux) или `%USERPROFILE%\.tviv_safe` (Windows)

На GitHub только код, не секреты.
