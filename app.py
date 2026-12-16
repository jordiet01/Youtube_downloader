#!/usr/bin/env python3
"""Descargador de YouTube con interfaz web local."""
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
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
REPO = "https://github.com/jordiet01/Youtube_downloader"
pendiente = {}  # archivo ya preparado que aún no se ha guardado
CALIDADES = ("max", "2160", "1440", "1080", "720", "480", "360", "240")
estado = {"ocupado": False, "mensaje": "", "porcentaje": None, "resultado": "",
          "pasos": [], "paso": 0, "segundos": 0}
inicio_paso = time.time()
ultimo_contacto = time.time()

PAGINA = """<!doctype html>
<html lang="es"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Descargador</title>
<style>
 :root{--fondo:#f4f5fb;--tarjeta:#fff;--texto:#1c1e2b;--suave:#6b7085;--borde:#e2e4ef;
       --a:#e5383b;--b:#7b2ff7}
 @media (prefers-color-scheme:dark){:root{--fondo:#12131a;--tarjeta:#1c1e28;--texto:#eef0f8;
       --suave:#9a9fb5;--borde:#2e3140}}
 *{box-sizing:border-box}
 body{margin:0;min-height:100vh;display:flex;flex-direction:column;background:var(--fondo);
      color:var(--texto);font-family:system-ui,-apple-system,"Segoe UI",sans-serif}
 header{display:flex;align-items:center;justify-content:space-between;padding:1rem 1.5rem;
        background:linear-gradient(120deg,var(--a),var(--b));color:#fff}
 header strong{font-size:1.2rem}
 header button{background:rgba(255,255,255,.18);color:#fff;border:0;border-radius:8px;
        padding:.5rem .9rem}
 main{flex:1;display:flex;align-items:center;justify-content:center;padding:1.5rem}
 .tarjeta{width:100%;max-width:34rem;background:var(--tarjeta);border:1px solid var(--borde);
        border-radius:18px;padding:2rem;box-shadow:0 12px 32px rgba(20,20,60,.08)}
 h1{margin:0 0 .3rem;font-size:1.5rem}
 .sub{margin:0 0 1.4rem;color:var(--suave)}
 input,button{font:inherit}
 button{cursor:pointer}
 input{width:100%;padding:.85rem 1rem;border-radius:10px;border:1px solid var(--borde);
        background:var(--fondo);color:var(--texto)}
 input:focus{outline:2px solid var(--b);border-color:transparent}
 .botones{display:grid;grid-template-columns:1fr 1fr;gap:.8rem;margin-top:1rem}
 .botones button{padding:.85rem;border:0;border-radius:10px;color:#fff;font-weight:600}
 #mp3{background:var(--b)} #mp4{background:var(--a)}
 button:hover{filter:brightness(1.08)}
 button:disabled{opacity:.5;cursor:default}
 label{display:block;margin-top:1rem;color:var(--suave)}
 select{width:100%;margin-top:.35rem;padding:.7rem;border-radius:10px;font:inherit;
        border:1px solid var(--borde);background:var(--fondo);color:var(--texto)}
 select{appearance:none;-webkit-appearance:none;padding-right:2.8rem!important;
        background-image:linear-gradient(45deg,transparent 50%,var(--suave) 50%),
          linear-gradient(135deg,var(--suave) 50%,transparent 50%);
        background-position:right 1.35rem center,right 1rem center;
        background-size:.36rem .36rem;background-repeat:no-repeat}
 #guardar{display:block;width:100%;margin-top:.8rem;padding:.85rem;border:0;border-radius:10px;
        background:var(--b);color:#fff;font-weight:600}
 #guardar[hidden]{display:none}
 #pasos{list-style:none;padding:0;margin:0 0 1rem}
 #pasos li{padding:.2rem 0;color:var(--suave)}
 #pasos li::before{content:"○";display:inline-block;width:1.6rem}
 #pasos li.hecho::before{content:"✓";color:#1f9d55}
 #pasos li.actual{color:var(--texto);font-weight:600}
 #pasos li.actual::before{content:"●";color:var(--b)}
 #progreso{margin-top:1.5rem}
 .pista{height:12px;background:var(--borde);border-radius:99px;overflow:hidden}
 #barra{height:100%;width:0;border-radius:99px;transition:width .4s;
        background:linear-gradient(90deg,var(--a),var(--b))}
 #barra.indefinida{width:35%!important;animation:ir 1.2s ease-in-out infinite}
 @keyframes ir{from{margin-left:-35%}to{margin-left:100%}}
 .linea{display:flex;justify-content:space-between;margin-top:.5rem;color:var(--suave)}
 #estado{margin:1rem 0 0;white-space:pre-wrap;overflow-wrap:anywhere}
 #estado.ok{color:#1f9d55} #estado.error{color:var(--a)}
 footer{text-align:center;padding:1rem;color:var(--suave);font-size:.9rem}
 footer a{color:inherit;font-weight:600}
</style>
<header><strong>&#11015; Descargador</strong><button onclick="salir()">Cerrar aplicación</button></header>
<main><section class="tarjeta">
 <h1>Descarga audio o vídeo</h1>
 <p class="sub">Pega un enlace de YouTube y elige el formato.</p>
 <input id="url" placeholder="https://www.youtube.com/watch?v=..." autofocus>
 <label>Calidad del vídeo (solo MP4)
  <select id="calidad">
   <option value="max">Máxima disponible</option>
   <option value="2160">2160p (4K)</option>
   <option value="1440">1440p</option>
   <option value="1080" selected>1080p</option>
   <option value="720">720p</option>
   <option value="480">480p</option>
   <option value="360">360p</option>
   <option value="240">240p</option>
  </select>
 </label>
 <div class="botones">
  <button id="mp3" onclick="bajar('mp3')">&#9835; MP3 · Audio</button>
  <button id="mp4" onclick="bajar('mp4')">&#9654; MP4 · Vídeo</button>
 </div>
 <div id="progreso" hidden>
  <ol id="pasos"></ol>
  <div class="pista"><div id="barra"></div></div>
  <div class="linea"><span id="fase"></span><span id="pct"></span></div>
 </div>
 <p id="estado"></p>
 <button id="guardar" onclick="guardar()" hidden>Elegir carpeta y guardar</button>
</section></main>
<footer><a href="__REPO__" target="_blank" rel="noopener">GitHub · jordiet01/Youtube_downloader</a></footer>
<script>
const T="__TOKEN__", $=id=>document.getElementById(id);
const api=(ruta,datos)=>fetch(ruta,{method:"POST",headers:{"X-Token":T},
  body:JSON.stringify(datos||{})}).then(r=>r.json());
function pintar(r){
  const p=r.porcentaje, ok=r.resultado==="ok";
  $("mp3").disabled=$("mp4").disabled=$("calidad").disabled=r.ocupado;
  $("progreso").hidden=!r.ocupado && !ok;
  $("pasos").replaceChildren(...r.pasos.map((texto,i)=>{
    const li=document.createElement("li");
    li.textContent=texto;
    li.className=ok||i<r.paso?"hecho":i===r.paso?"actual":"";
    return li;
  }));
  $("barra").className=r.ocupado&&p===null?"indefinida":"";
  $("barra").style.width=(p||0)+"%";
  $("fase").textContent=!r.ocupado?(ok?"Completado":""):
    r.pasos.length?`Paso ${r.paso+1} de ${r.pasos.length} · ${r.segundos} s`:r.mensaje;
  $("pct").textContent=p===null?"":p+" %";
  $("estado").textContent=r.ocupado?"":r.mensaje;
  $("estado").className=r.resultado;
  $("guardar").hidden=r.ocupado||r.resultado!=="pendiente";
}
async function guardar(){pintar(await api("/guardar"))}
async function bajar(formato){
  pintar(await api("/descargar",{url:$("url").value.trim(),formato,calidad:$("calidad").value}));
}
async function salir(){
  clearInterval(reloj); await api("/salir");
  document.body.innerHTML="<main><p>Aplicación cerrada. Ya puedes cerrar la pestaña.</p></main>";
}
const reloj=setInterval(async()=>{
  try{pintar(await api("/estado"))}
  catch{$("estado").textContent="La aplicación está cerrada. Ábrela de nuevo."}
},700);
</script></html>"""


def elegir_carpeta():
    """Abre el selector de carpetas del sistema. Devuelve None si se cancela."""
    titulo = "Elige dónde guardar la descarga"
    entorno, extra = os.environ.copy(), {}
    if sys.platform == "darwin":
        orden = ["osascript", "-e", "activate",
                 "-e", f'POSIX path of (choose folder with prompt "{titulo}")']
    elif os.name == "nt":
        script = (
            "[Console]::OutputEncoding=[Text.Encoding]::UTF8;"
            "Add-Type -AssemblyName System.Windows.Forms;"
            "$v=New-Object System.Windows.Forms.Form -Property @{TopMost=$true};"
            "$d=New-Object System.Windows.Forms.FolderBrowserDialog;"
            "$d.Description='Elige donde guardar la descarga';"
            "if($d.ShowDialog($v) -eq 'OK'){$d.SelectedPath}"
        )
        orden = ["powershell", "-NoProfile", "-STA", "-Command", script]
        extra["creationflags"] = subprocess.CREATE_NO_WINDOW
    else:
        # la app empaquetada cambia esta variable y puede romper zenity
        entorno.pop("LD_LIBRARY_PATH", None)
        if "LD_LIBRARY_PATH_ORIG" in entorno:
            entorno["LD_LIBRARY_PATH"] = entorno["LD_LIBRARY_PATH_ORIG"]
        if shutil.which("zenity"):
            orden = ["zenity", "--file-selection", "--directory", f"--title={titulo}"]
        elif shutil.which("kdialog"):
            orden = ["kdialog", "--getexistingdirectory", str(Path.home())]
        else:
            return CARPETA  # sin selector disponible
    r = subprocess.run(orden, capture_output=True, encoding="utf-8", env=entorno, **extra)
    ruta = r.stdout.strip()
    return Path(ruta) if r.returncode == 0 and ruta else None


def limpiar_pendiente():
    """Borra la carpeta temporal que creó la propia aplicación."""
    if pendiente:
        shutil.rmtree(pendiente["temporal"], ignore_errors=True)
        pendiente.clear()


def empezar_paso(numero, porcentaje=None):
    global inicio_paso
    inicio_paso = time.time()
    estado.update(paso=numero, porcentaje=porcentaje)


def progreso(d):
    if d["status"] != "downloading":
        return
    solo_audio = d.get("info_dict", {}).get("vcodec") == "none"
    buscado = "Descargar audio" if solo_audio else "Descargar vídeo"
    if buscado in estado["pasos"]:
        numero = estado["pasos"].index(buscado)
        if numero > estado["paso"]:
            empezar_paso(numero, 0)
    total = d.get("total_bytes") or d.get("total_bytes_estimate")
    estado["porcentaje"] = (min(100, int(d["downloaded_bytes"] * 100 / total))
                            if total else None)


def ruta_deno():
    if getattr(sys, "frozen", False):  # incluido dentro de la app
        return str(Path(sys._MEIPASS) / ("deno.exe" if os.name == "nt" else "deno"))
    import deno
    return deno.find_deno_bin()


def opciones(formato, calidad, temporal):
    opts = {
        "outtmpl": str(temporal / "%(format_id)s.%(ext)s"),
        "noplaylist": True,
        "quiet": True,
        "noprogress": True,
        "ffmpeg_location": imageio_ffmpeg.get_ffmpeg_exe(),
        "js_runtimes": {"deno": {"path": ruta_deno()}},
        "progress_hooks": [progreso],
    }
    if formato == "mp3":
        opts["format"] = "bestaudio/best"
    else:
        # la coma baja vídeo y audio por separado; se unen después con FFmpeg
        opts["format"] = "bv*,ba"
        resolucion = "res" if calidad == "max" else f"res:{calidad}"
        opts["format_sort"] = [resolucion, "vcodec:h264", "acodec:aac"]
    return opts


def ejecutar_ffmpeg(argumentos, origen):
    """Ejecuta FFmpeg actualizando el porcentaje."""
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    extra = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}
    info = subprocess.run([ffmpeg, "-hide_banner", "-i", str(origen)], capture_output=True,
                          encoding="utf-8", errors="replace", **extra).stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", info)
    duracion = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]) if m else 0
    with tempfile.TemporaryFile("w+", encoding="utf-8", errors="replace") as errores:
        with subprocess.Popen([ffmpeg, "-v", "error", "-nostats", "-progress", "pipe:1", "-y",
                               *argumentos], stdout=subprocess.PIPE, stderr=errores,
                              stdin=subprocess.DEVNULL, text=True, **extra) as proceso:
            for linea in proceso.stdout:
                clave, _, valor = linea.strip().partition("=")
                if clave == "out_time_us" and valor.isdigit() and duracion:
                    estado["porcentaje"] = min(99, int(int(valor) / 10_000 / duracion))
        if proceso.returncode:
            errores.seek(0)
            raise RuntimeError(errores.read()[-500:])


def nombre_libre(carpeta, titulo, extension):
    base = yt_dlp.utils.sanitize_filename(titulo)[:120] or "descarga"
    destino, n = carpeta / f"{base}.{extension}", 2
    while destino.exists():
        destino, n = carpeta / f"{base} ({n}).{extension}", n + 1
    return destino


def procesar(url, formato, calidad, temporal):
    """Descarga y convierte en una carpeta temporal. Devuelve (archivo, título)."""
    estado["pasos"] = (["Analizar el enlace", "Descargar audio", "Convertir a MP3"]
                       if formato == "mp3" else
                       ["Analizar el enlace", "Descargar vídeo", "Descargar audio",
                        "Unir vídeo y audio"]) + ["Guardar en tu carpeta"]
    empezar_paso(0)
    with yt_dlp.YoutubeDL(opciones(formato, calidad, temporal)) as ydl:
        info = ydl.extract_info(url, download=False)
        empezar_paso(1, 0)
        info = ydl.process_ie_result(info, download=True)
    partes = info["requested_downloads"]
    rutas = [p["filepath"] for p in partes]
    empezar_paso(len(estado["pasos"]) - 2, 0)
    salida = temporal / f"salida.{formato}"
    if formato == "mp3":
        argumentos = ["-i", rutas[0], "-vn", "-c:a", "libmp3lame", "-b:a", "192k"]
    else:
        audio = partes[-1].get("acodec") or ""
        argumentos = [x for ruta in rutas for x in ("-i", ruta)]
        argumentos += ["-map", "0:v:0", "-map", f"{len(rutas) - 1}:a:0?", "-c:v", "copy",
                       "-c:a", "copy" if audio.startswith("mp4a") else "aac",
                       "-movflags", "+faststart"]
    ejecutar_ffmpeg([*argumentos, str(salida)], rutas[0])
    return salida, info.get("title") or ""


def guardar():
    """Pregunta la carpeta y mueve allí el archivo preparado."""
    empezar_paso(len(estado["pasos"]) - 1)
    estado["mensaje"] = "Elige una carpeta…"
    carpeta = elegir_carpeta()
    if carpeta is None:
        estado.update(mensaje="Aún no se ha guardado. Pulsa el botón para elegir carpeta.",
                      resultado="pendiente")
        return
    salida = pendiente["salida"]
    destino = nombre_libre(carpeta, pendiente["titulo"], salida.suffix[1:])
    shutil.move(salida, destino)
    limpiar_pendiente()
    estado.update(mensaje=f"Listo. Guardado como {destino}", porcentaje=100, resultado="ok")


def descargar(url, formato, calidad):
    limpiar_pendiente()
    pendiente["temporal"] = Path(tempfile.mkdtemp(prefix="descargador-"))
    salida, titulo = procesar(url, formato, calidad, pendiente["temporal"])
    pendiente.update(salida=salida, titulo=titulo)
    guardar()


def trabajar(tarea):
    """Ejecuta una tarea en segundo plano y recoge sus errores."""
    global ultimo_contacto
    try:
        tarea()
    except Exception as e:
        texto = re.sub(r"\x1b\[[0-9;]*m", "", str(e))  # quita los códigos de color
        estado.update(mensaje=f"No se ha podido completar:\n{texto}",
                      resultado="pendiente" if pendiente.get("salida") else "error")
    finally:
        estado["ocupado"] = False
        ultimo_contacto = time.time()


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
        self.responder(PAGINA.replace("__TOKEN__", TOKEN).replace("__REPO__", REPO), "text/html")

    def do_POST(self):
        global ultimo_contacto
        if not self.host_valido() or self.headers.get("X-Token") != TOKEN:
            return self.responder('{"mensaje":"Recarga la página"}', codigo=403)
        ultimo_contacto = time.time()
        largo = int(self.headers.get("Content-Length", 0))
        datos = json.loads(self.rfile.read(largo) or "{}")

        if self.path == "/descargar":
            url, formato = datos.get("url", ""), datos.get("formato")
            calidad = datos.get("calidad")
            if calidad not in CALIDADES:
                calidad = "1080"
            if not url.startswith(("http://", "https://")) or formato not in ("mp3", "mp4"):
                estado.update(mensaje="Pega un enlace válido.", resultado="error")
            elif not estado["ocupado"]:
                estado.update(ocupado=True, mensaje="Preparando…",
                              porcentaje=None, resultado="", pasos=[], paso=0)
                threading.Thread(target=trabajar, daemon=True,
                                 args=(lambda: descargar(url, formato, calidad),)).start()
        if self.path == "/guardar" and pendiente.get("salida") and not estado["ocupado"]:
            estado.update(ocupado=True, resultado="")
            threading.Thread(target=trabajar, args=(guardar,), daemon=True).start()
        estado["segundos"] = int(time.time() - inicio_paso)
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
    limpiar_pendiente()


if __name__ == "__main__":
    main()
