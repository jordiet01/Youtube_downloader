#!/bin/sh
set -e
ORIGEN="$(cd "$(dirname "$0")" && pwd)"
DESTINO="$HOME/.local/opt/Descargador"
mkdir -p "$DESTINO" "$HOME/.local/share/applications"
cp -R "$ORIGEN/." "$DESTINO/"
cat > "$HOME/.local/share/applications/descargador.desktop" <<FIN
[Desktop Entry]
Type=Application
Name=Descargador
Exec="$DESTINO/Descargador"
Icon=$DESTINO/icono.png
Terminal=false
Categories=AudioVideo;
FIN
echo "Instalado. Búscalo como 'Descargador' en el menú de aplicaciones."
