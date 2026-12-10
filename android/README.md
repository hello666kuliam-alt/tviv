# tviv Safe для Android

Прототип на **KivyMD** (Python → можно собрать в APK).

## Что уже есть

- Создание мастер-пароля
- Разблокировка
- Список паролей + добавление
- Шифрование (AES-GCM + Argon2), данные в `~/.tviv_safe_android`

Это **отдельный** сейф от десктопной версии.

## Проверка UI на компьютере

```bash
pip install -r android/requirements-android.txt
python android/main.py
```

Должно открыться окно приложения.

## Сборка APK (на Linux ПК / WSL)

Нужны: Linux, Python, Java, Android SDK, Buildozer.

```bash
cd android
pip install buildozer cython
buildozer android debug
```

Готовый файл обычно здесь:

```text
android/bin/*.apk
```

Сборка долгая (часто 30–90 минут в первый раз) и требует много места.

## Статус

| Часть | Статус |
|--------|--------|
| Прототип UI | есть (`main.py`) |
| Шифрование | упрощённое, работает |
| Готовый APK в репозитории | ещё нет |
| Синхронизация с ПК | ещё нет |

Когда APK соберём — положим в Releases и обновим `docs/КАК_СКАЧАТЬ_Android.txt`.
