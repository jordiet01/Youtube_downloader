# Descargador

## Crear los instaladores (GitHub)
1. Crea un repositorio y sube todo el contenido de esta carpeta, incluida `.github`.
2. En la pestaña Actions elige "Crear instaladores" y pulsa "Run workflow".
3. Al terminar, descarga los archivos del apartado "Artifacts".

## O en tu propio ordenador (solo genera el de ese sistema)
    python -m venv .venv
    .venv/bin/python -m pip install -U -r requirements.txt      (Windows: .venv\Scripts\python)
    .venv/bin/python build.py
En Windows necesitas antes Inno Setup 6.

## Instalar
- Windows: ejecuta Descargador-instalador.exe. Si salta SmartScreen: "Más información" > "Ejecutar de todas formas".
- Mac: abre el .dmg y arrastra a Applications. La primera vez: Ajustes > Privacidad y seguridad > "Abrir igualmente".
- Linux: descomprime y ejecuta ./instalar.sh

## Actualizar
Si deja de descargar, vuelve a generar el instalador (coge la última versión de yt-dlp) e instálalo encima.
