#!/usr/bin/env bash
set -Eeuo pipefail

ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"

echo "========================================"
echo "  TVIV Safe - сборка Linux"
echo "========================================"

if ! command -v python3 >/dev/null 2>&1; then
  echo "[ОШИБКА] Не найден python3."
  exit 1
fi

if ! python3 -c "import tkinter" >/dev/null 2>&1; then
  echo "[ОШИБКА] Не найден tkinter. Установи системный пакет python3-tk / python3-tkinter."
  exit 1
fi

if [[ ! -x ".build-venv/bin/python" ]]; then
  echo "[1/4] Создаю отдельное окружение сборки..."
  python3 -m venv .build-venv
fi

source .build-venv/bin/activate

echo "[2/4] Обновляю pip и устанавливаю зависимости..."
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo "[3/4] Собираю приложение..."
python -m PyInstaller --clean --noconfirm tviv_safe.spec

if [[ ! -f "dist/tviv-safe" ]]; then
  echo "[ОШИБКА] PyInstaller завершился без dist/tviv-safe."
  exit 1
fi

chmod +x "dist/tviv-safe"
mkdir -p "build/linux"
cp -f "dist/tviv-safe" "build/linux/tviv-safe"
chmod +x "build/linux/tviv-safe"
echo
echo "[4/4] Сборка завершена!"
echo "Файл: $ROOT/dist/tviv-safe"
echo "Копия: $ROOT/build/linux/tviv-safe"
