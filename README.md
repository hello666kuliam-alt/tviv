# tviv Safe

Локальный защищённый сейф для паролей, заметок, API-ключей и файлов.

https://github.com/hello666kuliam-alt/tviv-safe

## Возможности

- Шифрование AES-256-GCM + Argon2id
- Пароли, заметки, API-ключи, файлы (до 5 МБ)
- Поиск, копирование, просмотр, редактирование
- Генератор паролей
- Смена мастер-пароля
- Резервная копия и **восстановление из бэкапа**
- Автоблокировка через 5 минут
- Сортировка записей по названию
- MIT License

## Запуск

```bash
git clone https://github.com/hello666kuliam-alt/tviv-safe.git
cd tviv-safe
pip install -r requirements.txt
python src/main.py
```

## Сборка

- Windows: `build\windows\build.bat`
- Linux: `chmod +x build/linux/build.sh && ./build/linux/build.sh`

## Данные

- Linux: `~/.tviv_safe`
- Windows: `%USERPROFILE%\.tviv_safe`

На GitHub только код программы.
