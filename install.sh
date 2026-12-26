#!/usr/bin/env bash

set -e

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

cd "$APP_DIR"

echo "================================"
echo "  Instalador de TranscribeLab"
echo "================================"

echo "[1/4] Instalando dependencias del sistema..."

sudo apt update

sudo apt install -y \
    python3 \
    python3-venv \
    python3-tk \
    ffmpeg \
    fonts-jetbrains-mono \
    libnotify-bin \
    desktop-file-utils \
    xdg-utils

echo "[2/4] Creando entorno virtual..."

python3 -m venv "$APP_DIR/.venv"

echo "[3/4] Instalando dependencias de Python..."

"$APP_DIR/.venv/bin/python" -m pip install --upgrade pip

"$APP_DIR/.venv/bin/python" -m pip install \
    -r "$APP_DIR/requirements.txt"

echo "[4/4] Creando lanzador de escritorio..."

mkdir -p "$HOME/.local/share/applications"

cat > "$HOME/.local/share/applications/transcribelab.desktop" <<EOF
[Desktop Entry]
Name=TranscribeLab
Comment=Transcripción local de audio y vídeo
Exec="$APP_DIR/.venv/bin/python" "$APP_DIR/app.py"
Path=$APP_DIR
Icon=$APP_DIR/assets/icono.png
Terminal=false
Type=Application
Categories=AudioVideo;Utility;
StartupNotify=true
EOF

chmod +x "$HOME/.local/share/applications/transcribelab.desktop"

update-desktop-database "$HOME/.local/share/applications"

echo "================================"
echo "  Instalación completada"
echo "================================"
echo "Busca TranscribeLab en el menú de aplicaciones."
echo "La primera descarga del modelo requiere Internet."
