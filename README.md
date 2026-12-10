# tviv Safe

**Локальный защищённый сейф** для паролей, заметок и API-ключей.

Работает на **Windows** и **Linux**. Данные только на твоём устройстве.

Репозиторий: https://github.com/hello666kuliam-alt/tviv-safe

## Возможности (v0.3)

- Мастер-пароль + AES-256-GCM / Argon2id
- Пароли, заметки, API-ключи
- **Поиск** по записям
- **Копирование** пароля/ключа в буфер
- **Просмотр и редактирование** записей
- **Генератор паролей**
- Показать / скрыть секрет
- Блокировка сейфа

## Быстрый старт

```bash
pip install -r requirements.txt
python src/main.py
```

## Сборка

**Windows:** `build\windows\build.bat` → `dist\tviv Safe.exe`

**Linux:**
```bash
chmod +x build/linux/build.sh
./build/linux/build.sh
# → dist/tviv-safe
```

## Данные

- Windows: `%USERPROFILE%\.tviv_safe`
- Linux: `~/.tviv_safe`

На GitHub лежит только код, не твои секреты.

## Структура

```
src/
  main.py           # интерфейс
  vault.py          # хранилище
  crypto.py         # шифрование
  password_gen.py   # генератор паролей
build/
  windows/
  linux/
```
