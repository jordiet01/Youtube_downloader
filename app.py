#!/usr/bin/env python3
"""Descargador de YouTube con interfaz web local."""
import json
import os
import secrets
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import imageio_ffmpeg
import yt_dlp

# En la app empaquetada sin consola no hay stdout/stderr
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w")

CARPETA = Path.home() / "Downloads"
TOKEN = secrets.token_urlsafe(16)  # impide que otras webs usen este servidor
INACTIVIDAD = 300  # segundos sin página abierta antes de cerrarse
estado = {"ocupado": False, "mensaje": ""}
ultimo_contacto = time.time()

PAGINA = """<!doctype html>
<html lang="es"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Descargador</title>
<style>
 body{font-family:system-ui,sans-serif;max-width:32rem;margin:3rem auto;padding:0 1rem}
 input,button{font:inherit;padding:.6rem;box-sizing:border-box}
 input{width:100%;margin-bottom:.8rem}
 button{cursor:pointer;margin-right:.5rem}
 #estado{min-height:3rem;white-space:pre-wrap}
</style>
<h1>Descargador</h1>
<input id="url" placeholder="Pega el enlace de YouTube" autofocus>
<button onclick="bajar('mp3')">MP3 (audio)</button>
<button onclick="bajar('mp4')">MP4 (vídeo)</button>
<p id="estado"></p>
<button onclick="salir()">Cerrar aplicación</button>
<script>
const T="__TOKEN__", $=id=>document.getElementById(id);
const api=(ruta,datos)=>fetch(ruta,{method:"POST",headers:{"X-Token":T},
  body:JSON.stringify(datos||{})}).then(r=>r.json());
async function bajar(formato){
  const r=await api("/descargar",{url:$("url").value.trim(),formato});
  $("estado").textContent=r.mensaje;
}
async function salir(){
  await api("/salir"); document.body.textContent="Cerrado. Ya puedes cerrar la pestaña.";
  clearInterval(reloj);
}
const reloj=setInterval(async()=>{
  try{const r=await api("/estado"); if(r.mensaje)$("estado").textContent=r.mensaje}
  catch{$("estado").textContent="La aplicación está cerrada. Ábrela de nuevo."}
},1000);
</script></html>"""


def progreso(d):
    if d["status"] == "downloading":
        total = d.get("total_bytes") or d.get("total_bytes_estimate")
        if total:
            estado["mensaje"] = f"Descargando… {d['downloaded_bytes'] / total:.0%}"
        else:
            estado["mensaje"] = "Descargando…"
    elif d["status"] == "finished":
        estado["mensaje"] = "Convirtiendo…"


def ruta_deno():
    if getattr(sys, "frozen", False):  # incluido dentro de la app
        return str(Path(sys._MEIPASS) / ("deno.exe" if os.name == "nt" else "deno"))
    import deno
    return deno.find_deno_bin()


def opciones(formato):
    opts = {
        "outtmpl": str(CARPETA / "%(title)s.%(ext)s"),
        "noplaylist": True,
        "quiet": True,
        "noprogress": True,
        "ffmpeg_location": imageio_ffmpeg.get_ffmpeg_exe(),
        "js_runtimes": {"deno": {"path": ruta_deno()}},
        "progress_hooks": [progreso],
    }
    if formato == "mp3":
        opts["format"] = "bestaudio/best"
        opts["postprocessors"] = [{"key": "FFmpegExtractAudio",
                                   "preferredcodec": "mp3",
                                   "preferredquality": "192"}]
    else:
        opts["format"] = "bestvideo*+bestaudio/best"
        opts["format_sort"] = ["vcodec:h264", "res", "acodec:aac"]
        opts["merge_output_format"] = "mp4"
        opts["postprocessors"] = [{"key": "FFmpegVideoRemuxer",
                                   "preferedformat": "mp4"}]
    return opts


def descargar(url, formato):
    try:
        CARPETA.mkdir(exist_ok=True)
        with yt_dlp.YoutubeDL(opciones(formato)) as ydl:
            ydl.download([url])
        estado["mensaje"] = f"Listo. Lo tienes en {CARPETA}"
    except Exception as e:
        estado["mensaje"] = f"No se ha podido descargar:\n{e}"
    finally:
        estado["ocupado"] = False


class Servidor(BaseHTTPRequestHandler):
    def responder(self, contenido, tipo="application/json", codigo=200):
        datos = contenido.encode()
        self.send_response(codigo)
        self.send_header("Content-Type", tipo + "; charset=utf-8")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

    def host_valido(self):
        return self.headers.get("Host") == f"127.0.0.1:{self.server.server_port}"

    def do_GET(self):
        if not self.host_valido() or self.path != "/":
            return self.responder("{}", codigo=404)
        self.responder(PAGINA.replace("__TOKEN__", TOKEN), "text/html")

    def do_POST(self):
        global ultimo_contacto
        if not self.host_valido() or self.headers.get("X-Token") != TOKEN:
            return self.responder('{"mensaje":"Recarga la página"}', codigo=403)
        ultimo_contacto = time.time()
        largo = int(self.headers.get("Content-Length", 0))
        datos = json.loads(self.rfile.read(largo) or "{}")

        if self.path == "/descargar":
            url, formato = datos.get("url", ""), datos.get("formato")
            if not url.startswith(("http://", "https://")) or formato not in ("mp3", "mp4"):
                estado["mensaje"] = "Pega un enlace válido."
            elif not estado["ocupado"]:
                estado.update(ocupado=True, mensaje="Preparando…")
                threading.Thread(target=descargar, args=(url, formato), daemon=True).start()
        self.responder(json.dumps(estado))
        if self.path == "/salir":  # primero responder, luego cerrar
            threading.Thread(target=self.server.shutdown).start()

    def log_message(self, *args):
        pass


def vigilar(servidor):
    while True:
        time.sleep(10)
        if not estado["ocupado"] and time.time() - ultimo_contacto > INACTIVIDAD:
            servidor.shutdown()
            return


def main():
    servidor = ThreadingHTTPServer(("127.0.0.1", 0), Servidor)
    direccion = f"http://127.0.0.1:{servidor.server_port}/"
    print("Abierto en", direccion, flush=True)
    threading.Thread(target=vigilar, args=(servidor,), daemon=True).start()
    if "--sin-navegador" not in sys.argv:
        webbrowser.open(direccion)
    servidor.serve_forever()


if __name__ == "__main__":
    main()
