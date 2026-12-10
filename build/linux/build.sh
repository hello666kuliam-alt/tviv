#!/usr/bin/env bash
set -e

# Переход в корень проекта
cd "$(dirname "$0")/../.."

echo "========================================"
echo "  Сборка tviv Safe (Linux)"
echo "========================================"
echo

if ! command -v python3 &>/dev/null; then
  echo "[ОШИБКА] python3 не найден"
  exit 1
fi

echo "[1/3] Устанавливаю зависимости..."
python3 -m pip install -r requirements.txt -q

echo "[2/3] Собираю бинарник..."
python3 -m PyInstaller --noconfirm \
  --onefile \
  --windowed \
  --name "tviv-safe" \
  --hidden-import=customtkinter \
  --hidden-import=cryptography \
  --hidden-import=argon2 \
  --hidden-import=pyotp \
  --hidden-import=qrcode \
  src/main.py

echo
echo "[3/3] Готово!"
echo "Файл: dist/tviv-safe"
echo "Запуск: ./dist/tviv-safe"
echo "========================================"
