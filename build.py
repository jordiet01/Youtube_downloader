"""Genera la aplicación para el sistema en el que se ejecuta."""
import platform
import shutil
import subprocess
import sys
from pathlib import Path

import deno
import PyInstaller.__main__

sistema = platform.system()
args = ["app.py", "--name", "Youtube Downloader", "--noconfirm", "--windowed",
        "--collect-all", "yt_dlp", "--collect-all", "yt_dlp_ejs",
        "--collect-all", "imageio_ffmpeg",
        # app.py espera encontrar deno en la raíz del paquete
        "--add-binary", f"{deno.find_deno_bin()}{';' if sistema == 'Windows' else ':'}."]
if sistema in ("Windows", "Darwin"):
    args += ["--icon", "icono.ico" if sistema == "Windows" else "icono.icns"]
PyInstaller.__main__.run(args)

if sistema == "Darwin":
    dmg = Path("dmg")
    shutil.rmtree(dmg, ignore_errors=True)
    dmg.mkdir()
    shutil.copytree("dist/Youtube Downloader.app", dmg / "Youtube Downloader.app", symlinks=True)
    (dmg / "Applications").symlink_to("/Applications")
    subprocess.run(["hdiutil", "create", "-volname", "Youtube Downloader", "-srcfolder", "dmg",
                    "-ov", "-format", "UDZO",
                    f"dist/Youtube-Downloader-{platform.machine()}.dmg"], check=True)
elif sistema == "Windows":
    iscc = shutil.which("iscc") or r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
    subprocess.run([iscc, "instalador.iss"], check=True)
else:
    shutil.copy("instalar_linux.sh", "dist/Youtube Downloader/instalar.sh")
    shutil.copy("icono.png", "dist/Youtube Downloader/icono.png")
    shutil.make_archive("dist/Youtube-Downloader-linux", "gztar", "dist", "Youtube Downloader")
