<p align="center"><img src="icono.png" width="120" alt="Youtube Downloader icon"></p>
<h1 align="center">Youtube Downloader</h1>
<p align="center">Audio (MP3) or video (MP4) from a link, in a simple local app.<br>
<a href="#español">Leer en español</a></p>

## English

### Features
- 🎵 **MP3** audio or 🎬 **MP4** video
- 📺 Quality from the best available down to 240p
- 📊 Step-by-step progress
- 📁 You choose where to save each file
- 🌍 English, Spanish, Catalan, French, Italian, Portuguese and German
- 💻 Windows, macOS and Linux, no Python needed

### Install
| System | Download | How to install |
|---|---|---|
| Windows | [⬇️ Download](https://github.com/jordiet01/Youtube_downloader/releases/latest/download/Youtube-Downloader-instalador.exe) | Run the `.exe` |
| Mac (Apple Silicon) | [⬇️ Download](https://github.com/jordiet01/Youtube_downloader/releases/latest/download/Youtube-Downloader-arm64.dmg) | Open the `.dmg`, drag to Applications |
| Mac (Intel) | [⬇️ Download](https://github.com/jordiet01/Youtube_downloader/releases/latest/download/Youtube-Downloader-x86_64.dmg) | Open the `.dmg`, drag to Applications |
| Linux | [⬇️ Download](https://github.com/jordiet01/Youtube_downloader/releases/latest/download/Youtube-Downloader-linux.tar.gz) | Extract and run `./instalar.sh` (needs `zenity` or `kdialog` to choose folders) |

The app is not code-signed. On Windows choose **More info → Run anyway**. On macOS go to **Privacy & Security → Open Anyway**.

### Build it yourself
Run the **Crear instaladores** workflow in Actions, or locally (Windows needs Inno Setup 6):

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -U -r requirements.txt   # Windows: .venv\Scripts\python
.venv/bin/python build.py
```

### Stopped working?
YouTube changes often. Run the workflow again to get the latest [yt-dlp](https://github.com/yt-dlp/yt-dlp) and reinstall.

> Only download content you own, that is freely licensed, or that you have permission to save. YouTube's terms restrict downloading.

---

## Español

### Qué hace
- 🎵 Audio en **MP3** o 🎬 vídeo en **MP4**
- 📺 Calidad desde la máxima disponible hasta 240p
- 📊 Progreso paso a paso
- 📁 Tú eliges dónde guardar cada archivo
- 🌍 Inglés, español, catalán, francés, italiano, portugués y alemán
- 💻 Windows, macOS y Linux, sin necesidad de Python

### Instalación
| Sistema | Descarga | Cómo se instala |
|---|---|---|
| Windows | [⬇️ Descargar](https://github.com/jordiet01/Youtube_downloader/releases/latest/download/Youtube-Downloader-instalador.exe) | Ejecuta el `.exe` |
| Mac (Apple Silicon) | [⬇️ Descargar](https://github.com/jordiet01/Youtube_downloader/releases/latest/download/Youtube-Downloader-arm64.dmg) | Abre el `.dmg` y arrastra a Applications |
| Mac (Intel) | [⬇️ Descargar](https://github.com/jordiet01/Youtube_downloader/releases/latest/download/Youtube-Downloader-x86_64.dmg) | Abre el `.dmg` y arrastra a Applications |
| Linux | [⬇️ Descargar](https://github.com/jordiet01/Youtube_downloader/releases/latest/download/Youtube-Downloader-linux.tar.gz) | Descomprime y ejecuta `./instalar.sh` (necesita `zenity` o `kdialog` para elegir carpeta) |

La app no está firmada. En Windows pulsa **Más información → Ejecutar de todas formas**. En macOS ve a **Privacidad y seguridad → Abrir igualmente**.

### Compilarla tú
Lanza el workflow **Crear instaladores** en Actions, o usa los comandos de la sección en inglés.

### ¿Ha dejado de funcionar?
YouTube cambia a menudo. Vuelve a lanzar el workflow para incluir la última versión de [yt-dlp](https://github.com/yt-dlp/yt-dlp) y reinstala.

> Descarga solo contenido tuyo, con licencia libre o para el que tengas permiso. Las condiciones de YouTube restringen las descargas.
