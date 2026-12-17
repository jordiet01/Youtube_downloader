#!/bin/sh
set -e
ORIGEN="$(cd "$(dirname "$0")" && pwd)"
DESTINO="$HOME/.local/opt/Youtube Downloader"
mkdir -p "$DESTINO" "$HOME/.local/share/applications"
cp -R "$ORIGEN/." "$DESTINO/"
cat > "$HOME/.local/share/applications/descargador.desktop" <<FIN
[Desktop Entry]
Type=Application
Name=Youtube Downloader
Exec="$DESTINO/Youtube Downloader"
Icon=$DESTINO/icono.png
Terminal=false
Categories=AudioVideo;
FIN
echo "Instalado. Búscalo como 'Youtube Downloader' en el menú de aplicaciones."
