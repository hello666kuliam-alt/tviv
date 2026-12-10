# tviv Safe

**Локальный защищённый сейф** для хранения паролей, файлов, API-ключей и заметок.

Работает на **Windows** и **Linux**. Данные хранятся только на устройстве.

## Возможности (v0.2)

- Мастер-пароль + шифрование AES-256-GCM / Argon2id
- Пароли, заметки, API-ключи
- Экран создания сейфа и входа
- Блокировка сейфа

## Структура папок сборки

```
build/
├── windows/          # всё для Windows
│   ├── build.bat
│   └── README.txt
└── linux/            # всё для Linux
    ├── build.sh
    └── README.txt
```

## Сборка Windows

```text
build\windows\build.bat
```

или из корня: `build.bat`

Результат: `dist\tviv Safe.exe`

## Сборка Linux

```bash
chmod +x build/linux/build.sh
./build/linux/build.sh
```

Результат: `dist/tviv-safe`

Запуск:
```bash
./dist/tviv-safe
```

## Запуск без сборки (разработка)

```bash
pip install -r requirements.txt
python src/main.py
```

## Где лежат данные

- Windows: `%USERPROFILE%\.tviv_safe`
- Linux: `~/.tviv_safe`

На GitHub **нет** твоих паролей — только код программы.

## Статус

Активная разработка. v0.2 — вход, сейф, пароли/заметки/ключи.
