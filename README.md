# tviv Safe

Локальный защищённый сейф для паролей, заметок, API-ключей и файлов.

https://github.com/hello666kuliam-alt/tviv-safe

## v0.5.0

- Пароли / заметки / API-ключи / файлы
- Поиск, копирование, редактирование, генератор (со слайдером длины)
- **Тема** (тёмная / светлая / system)
- **Восстановление из бэкапа**
- Смена мастер-пароля, резервная копия
- Автоблокировка 5 мин
- Буфер обмена очищается через 30 сек после копирования
- Сортировка по названию
- AES-256-GCM + Argon2id

## Запуск

```bash
pip install -r requirements.txt
python src/main.py
```

## Сборка

- Windows: `build\\windows\\build.bat`
- Linux: `./build/linux/build.sh`

## Данные

`~/.tviv_safe` или `%USERPROFILE%\\.tviv_safe`

Папка `android/` — заготовка под будущий APK.
