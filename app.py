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
TEXTOS = {
    'es': {
        'nombre': 'Español',
        'titulo': 'Descarga audio o vídeo',
        'sub': 'Pega un enlace de YouTube y elige el formato.',
        'enlace': 'https://www.youtube.com/watch?v=...',
        'calidad': 'Calidad del vídeo (solo MP4)',
        'maxima': 'Máxima disponible',
        'audio': 'Audio',
        'video': 'Vídeo',
        'cerrar': 'Cerrar aplicación',
        'cerrada': 'Aplicación cerrada. Ya puedes cerrar la pestaña.',
        'caida': 'La aplicación está cerrada. Ábrela de nuevo.',
        'guardarBtn': 'Elegir carpeta y guardar',
        'paso': 'Paso {n} de {total}',
        'completado': 'Completado',
        'p_analizar': 'Analizar el enlace',
        'p_video': 'Descargar vídeo',
        'p_audio': 'Descargar audio',
        'p_convertir': 'Convertir a MP3',
        'p_unir': 'Unir vídeo y audio',
        'p_guardar': 'Guardar en tu carpeta',
        'preparando': 'Preparando…',
        'carpeta': 'Elige una carpeta…',
        'invalido': 'Pega un enlace válido.',
        'pendiente': 'Aún no se ha guardado. Pulsa el botón para elegir carpeta.',
        'listo': 'Listo. Guardado como {d}',
        'error': 'No se ha podido completar:\n{d}',
        'recargar': 'Recarga la página.',
        'dialogo': 'Elige dónde guardar la descarga',
    },
    'en': {
        'nombre': 'English',
        'titulo': 'Download audio or video',
        'sub': 'Paste a YouTube link and choose the format.',
        'enlace': 'https://www.youtube.com/watch?v=...',
        'calidad': 'Video quality (MP4 only)',
        'maxima': 'Best available',
        'audio': 'Audio',
        'video': 'Video',
        'cerrar': 'Quit app',
        'cerrada': 'App closed. You can close this tab.',
        'caida': 'The app is closed. Open it again.',
        'guardarBtn': 'Choose folder and save',
        'paso': 'Step {n} of {total}',
        'completado': 'Completed',
        'p_analizar': 'Analyze the link',
        'p_video': 'Download video',
        'p_audio': 'Download audio',
        'p_convertir': 'Convert to MP3',
        'p_unir': 'Merge video and audio',
        'p_guardar': 'Save to your folder',
        'preparando': 'Preparing…',
        'carpeta': 'Choose a folder…',
        'invalido': 'Paste a valid link.',
        'pendiente': 'Not saved yet. Press the button to choose a folder.',
        'listo': 'Done. Saved as {d}',
        'error': 'Could not complete:\n{d}',
        'recargar': 'Reload the page.',
        'dialogo': 'Choose where to save the download',
    },
    'ca': {
        'nombre': 'Català',
        'titulo': 'Descarrega àudio o vídeo',
        'sub': 'Enganxa un enllaç de YouTube i tria el format.',
        'enlace': 'https://www.youtube.com/watch?v=...',
        'calidad': 'Qualitat del vídeo (només MP4)',
        'maxima': 'Màxima disponible',
        'audio': 'Àudio',
        'video': 'Vídeo',
        'cerrar': "Tanca l'aplicació",
        'cerrada': 'Aplicació tancada. Ja pots tancar la pestanya.',
        'caida': "L'aplicació està tancada. Torna-la a obrir.",
        'guardarBtn': 'Tria la carpeta i desa',
        'paso': 'Pas {n} de {total}',
        'completado': 'Completat',
        'p_analizar': "Analitzar l'enllaç",
        'p_video': 'Descarregar el vídeo',
        'p_audio': "Descarregar l'àudio",
        'p_convertir': 'Convertir a MP3',
        'p_unir': 'Unir vídeo i àudio',
        'p_guardar': 'Desar a la teva carpeta',
        'preparando': 'Preparant…',
        'carpeta': 'Tria una carpeta…',
        'invalido': 'Enganxa un enllaç vàlid.',
        'pendiente': "Encara no s'ha desat. Prem el botó per triar la carpeta.",
        'listo': 'Fet. Desat com a {d}',
        'error': "No s'ha pogut completar:\n{d}",
        'recargar': 'Recarrega la pàgina.',
        'dialogo': 'Tria on desar la descàrrega',
    },
    'fr': {
        'nombre': 'Français',
        'titulo': "Télécharger de l'audio ou de la vidéo",
        'sub': 'Collez un lien YouTube et choisissez le format.',
        'enlace': 'https://www.youtube.com/watch?v=...',
        'calidad': 'Qualité vidéo (MP4 uniquement)',
        'maxima': 'Meilleure disponible',
        'audio': 'Audio',
        'video': 'Vidéo',
        'cerrar': "Quitter l'application",
        'cerrada': "Application fermée. Vous pouvez fermer l'onglet.",
        'caida': "L'application est fermée. Rouvrez-la.",
        'guardarBtn': 'Choisir le dossier et enregistrer',
        'paso': 'Étape {n} sur {total}',
        'completado': 'Terminé',
        'p_analizar': 'Analyser le lien',
        'p_video': 'Télécharger la vidéo',
        'p_audio': "Télécharger l'audio",
        'p_convertir': 'Convertir en MP3',
        'p_unir': 'Fusionner vidéo et audio',
        'p_guardar': 'Enregistrer dans votre dossier',
        'preparando': 'Préparation…',
        'carpeta': 'Choisissez un dossier…',
        'invalido': 'Collez un lien valide.',
        'pendiente': 'Pas encore enregistré. Appuyez sur le bouton pour choisir un dossier.',
        'listo': 'Terminé. Enregistré sous {d}',
        'error': 'Impossible de terminer :\n{d}',
        'recargar': 'Rechargez la page.',
        'dialogo': 'Choisissez où enregistrer le fichier',
    },
    'it': {
        'nombre': 'Italiano',
        'titulo': 'Scarica audio o video',
        'sub': 'Incolla un link di YouTube e scegli il formato.',
        'enlace': 'https://www.youtube.com/watch?v=...',
        'calidad': 'Qualità video (solo MP4)',
        'maxima': 'Massima disponibile',
        'audio': 'Audio',
        'video': 'Video',
        'cerrar': 'Chiudi applicazione',
        'cerrada': 'Applicazione chiusa. Puoi chiudere la scheda.',
        'caida': "L'applicazione è chiusa. Riaprila.",
        'guardarBtn': 'Scegli cartella e salva',
        'paso': 'Passaggio {n} di {total}',
        'completado': 'Completato',
        'p_analizar': 'Analizzare il link',
        'p_video': 'Scaricare il video',
        'p_audio': "Scaricare l'audio",
        'p_convertir': 'Convertire in MP3',
        'p_unir': 'Unire video e audio',
        'p_guardar': 'Salvare nella tua cartella',
        'preparando': 'Preparazione…',
        'carpeta': 'Scegli una cartella…',
        'invalido': 'Incolla un link valido.',
        'pendiente': 'Non ancora salvato. Premi il pulsante per scegliere la cartella.',
        'listo': 'Fatto. Salvato come {d}',
        'error': 'Impossibile completare:\n{d}',
        'recargar': 'Ricarica la pagina.',
        'dialogo': 'Scegli dove salvare il file',
    },
    'pt': {
        'nombre': 'Português',
        'titulo': 'Transferir áudio ou vídeo',
        'sub': 'Cole uma ligação do YouTube e escolha o formato.',
        'enlace': 'https://www.youtube.com/watch?v=...',
        'calidad': 'Qualidade do vídeo (apenas MP4)',
        'maxima': 'Máxima disponível',
        'audio': 'Áudio',
        'video': 'Vídeo',
        'cerrar': 'Fechar aplicação',
        'cerrada': 'Aplicação fechada. Já pode fechar o separador.',
        'caida': 'A aplicação está fechada. Abra-a novamente.',
        'guardarBtn': 'Escolher pasta e guardar',
        'paso': 'Passo {n} de {total}',
        'completado': 'Concluído',
        'p_analizar': 'Analisar a ligação',
        'p_video': 'Transferir o vídeo',
        'p_audio': 'Transferir o áudio',
        'p_convertir': 'Converter para MP3',
        'p_unir': 'Unir vídeo e áudio',
        'p_guardar': 'Guardar na sua pasta',
        'preparando': 'A preparar…',
        'carpeta': 'Escolha uma pasta…',
        'invalido': 'Cole uma ligação válida.',
        'pendiente': 'Ainda não foi guardado. Prima o botão para escolher a pasta.',
        'listo': 'Pronto. Guardado como {d}',
        'error': 'Não foi possível concluir:\n{d}',
        'recargar': 'Recarregue a página.',
        'dialogo': 'Escolha onde guardar o ficheiro',
    },
    'de': {
        'nombre': 'Deutsch',
        'titulo': 'Audio oder Video herunterladen',
        'sub': 'Füge einen YouTube-Link ein und wähle das Format.',
        'enlace': 'https://www.youtube.com/watch?v=...',
        'calidad': 'Videoqualität (nur MP4)',
        'maxima': 'Beste verfügbare',
        'audio': 'Audio',
        'video': 'Video',
        'cerrar': 'App beenden',
        'cerrada': 'App beendet. Du kannst den Tab schließen.',
        'caida': 'Die App ist geschlossen. Öffne sie erneut.',
        'guardarBtn': 'Ordner wählen und speichern',
        'paso': 'Schritt {n} von {total}',
        'completado': 'Abgeschlossen',
        'p_analizar': 'Link analysieren',
        'p_video': 'Video herunterladen',
        'p_audio': 'Audio herunterladen',
        'p_convertir': 'In MP3 umwandeln',
        'p_unir': 'Video und Audio zusammenfügen',
        'p_guardar': 'In deinem Ordner speichern',
        'preparando': 'Vorbereitung…',
        'carpeta': 'Wähle einen Ordner…',
        'invalido': 'Füge einen gültigen Link ein.',
        'pendiente': 'Noch nicht gespeichert. Drücke den Button, um einen Ordner zu wählen.',
        'listo': 'Fertig. Gespeichert als {d}',
        'error': 'Konnte nicht abgeschlossen werden:\n{d}',
        'recargar': 'Lade die Seite neu.',
        'dialogo': 'Wähle den Speicherort',
    },
}
AJUSTES = Path.home() / ".descargador.json"  # recuerda el idioma elegido
idioma = ""  # vacío: el del dispositivo
CALIDADES = ("max", "2160", "1440", "1080", "720", "480", "360", "240")
estado = {"ocupado": False, "mensaje": "", "detalle": "", "porcentaje": None, "resultado": "",
          "pasos": [], "paso": 0, "segundos": 0}
inicio_paso = time.time()
ultimo_contacto = time.time()

PAGINA = """<!doctype html>
<html><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Youtube Downloader</title>
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='%23e5383b'/><stop offset='1' stop-color='%237b2ff7'/></linearGradient></defs><rect x='4' y='4' width='56' height='56' rx='13' fill='url(%23g)'/><path d='M32 17v12' stroke='white' stroke-width='6' stroke-linecap='round'/><path d='M22 29h20L32 41Z' fill='white' stroke='white' stroke-width='3' stroke-linejoin='round'/><path d='M20 49h24' stroke='white' stroke-width='4' stroke-linecap='round'/></svg>">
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
 header select,header button{height:2.4rem;white-space:nowrap}
 header select{cursor:pointer;margin:0;padding:.5rem 2.2rem .5rem .8rem!important;border:0;
        background-color:rgba(255,255,255,.18);color:#fff;border-radius:8px}
 header select{--suave:#fff} header option{color:#111}
 .acciones{display:flex;gap:.6rem;align-items:center}
 header strong{display:flex;align-items:center;gap:.5rem}
 header img{width:2.2rem;height:2.2rem;filter:drop-shadow(0 0 1px #fff)}
 header{flex-wrap:wrap;gap:.6rem}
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
<header><strong><img src="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='%23e5383b'/><stop offset='1' stop-color='%237b2ff7'/></linearGradient></defs><rect x='4' y='4' width='56' height='56' rx='13' fill='url(%23g)'/><path d='M32 17v12' stroke='white' stroke-width='6' stroke-linecap='round'/><path d='M22 29h20L32 41Z' fill='white' stroke='white' stroke-width='3' stroke-linejoin='round'/><path d='M20 49h24' stroke='white' stroke-width='4' stroke-linecap='round'/></svg>" alt="">Youtube Downloader</strong><div class="acciones"><select id="idioma" aria-label="Language" onchange="cambiarIdioma()"></select>
 <button data-t="cerrar" onclick="salir()"></button></div></header>
<main><section class="tarjeta">
 <h1 data-t="titulo"></h1>
 <p class="sub" data-t="sub"></p>
 <input id="url" placeholder="https://www.youtube.com/watch?v=..." autofocus>
 <label><span data-t="calidad"></span>
  <select id="calidad">
   <option value="max" data-t="maxima" selected></option>
   <option value="2160">2160p (4K)</option>
   <option value="1440">1440p</option>
   <option value="1080">1080p</option>
   <option value="720">720p</option>
   <option value="480">480p</option>
   <option value="360">360p</option>
   <option value="240">240p</option>
  </select>
 </label>
 <div class="botones">
  <button id="mp3" onclick="bajar('mp3')">&#9835; MP3 · <span data-t="audio"></span></button>
  <button id="mp4" onclick="bajar('mp4')">&#9654; MP4 · <span data-t="video"></span></button>
 </div>
 <div id="progreso" hidden>
  <ol id="pasos"></ol>
  <div class="pista"><div id="barra"></div></div>
  <div class="linea"><span id="fase"></span><span id="pct"></span></div>
 </div>
 <p id="estado"></p>
 <button id="guardar" onclick="guardar()" data-t="guardarBtn" hidden></button>
</section></main>
<footer><a href="__REPO__" target="_blank" rel="noopener">GitHub · jordiet01/Youtube_downloader</a></footer>
<script>
const T="__TOKEN__", $=id=>document.getElementById(id);
const TEXTOS=__TEXTOS__;
const delDispositivo=navigator.languages.map(l=>l.slice(0,2).toLowerCase()).find(l=>TEXTOS[l]);
let idioma="__IDIOMA__"||delDispositivo||"en", ultimo=null;
const t=(clave,v={})=>(TEXTOS[idioma][clave]||"").replace(/\\{(\\w+)\\}/g,(_,k)=>v[k]);
// un <select> mide lo que su opción más larga: lo ajustamos a la elegida
function ajustarSelector(){
  const s=$("idioma"), medida=document.createElement("span"), estilo=getComputedStyle(s);
  medida.textContent=s.options[s.selectedIndex].text;
  medida.style.cssText="position:absolute;visibility:hidden;white-space:nowrap";
  medida.style.font=estilo.font;
  document.body.append(medida);
  s.style.width=Math.ceil(medida.getBoundingClientRect().width+parseFloat(estilo.paddingLeft)+
    parseFloat(estilo.paddingRight)+2)+"px";
  medida.remove();
}
function traducir(){
  ajustarSelector();
  document.documentElement.lang=idioma;
  document.querySelectorAll("[data-t]").forEach(e=>e.textContent=t(e.dataset.t));
  if(ultimo)pintar(ultimo);
}
function cambiarIdioma(){idioma=$("idioma").value; traducir(); api("/idioma",{idioma})}
for(const c in TEXTOS)$("idioma").add(new Option(TEXTOS[c].nombre,c));
$("idioma").value=idioma;
const api=(ruta,datos)=>fetch(ruta,{method:"POST",headers:{"X-Token":T},
  body:JSON.stringify({idioma,...datos})}).then(r=>r.json());
function pintar(r){
  ultimo=r;
  const mensaje=r.mensaje?t(r.mensaje,{d:r.detalle}):"";
  const p=r.porcentaje, ok=r.resultado==="ok";
  $("mp3").disabled=$("mp4").disabled=$("calidad").disabled=r.ocupado;
  $("progreso").hidden=!r.ocupado && !ok;
  $("pasos").replaceChildren(...r.pasos.map((texto,i)=>{
    const li=document.createElement("li");
    li.textContent=t("p_"+texto);
    li.className=ok||i<r.paso?"hecho":i===r.paso?"actual":"";
    return li;
  }));
  $("barra").className=r.ocupado&&p===null?"indefinida":"";
  $("barra").style.width=(p||0)+"%";
  $("fase").textContent=!r.ocupado?(ok?t("completado"):""):
    r.pasos.length?t("paso",{n:r.paso+1,total:r.pasos.length})+` · ${r.segundos} s`:mensaje;
  $("pct").textContent=p===null?"":p+" %";
  $("estado").textContent=r.ocupado?"":mensaje;
  $("estado").className=r.resultado;
  $("guardar").hidden=r.ocupado||r.resultado!=="pendiente";
}
async function guardar(){pintar(await api("/guardar"))}
async function bajar(formato){
  pintar(await api("/descargar",{url:$("url").value.trim(),formato,calidad:$("calidad").value}));
}
async function salir(){
  clearInterval(reloj); await api("/salir");
  document.body.innerHTML="<main><p></p></main>";
  document.querySelector("p").textContent=t("cerrada");
}
const reloj=setInterval(async()=>{
  try{pintar(await api("/estado"))}
  catch{$("estado").textContent=t("caida")}
},700);
traducir();
</script></html>"""


def elegir_carpeta():
    """Abre el selector de carpetas del sistema. Devuelve None si se cancela."""
    titulo = TEXTOS[idioma or "en"]["dialogo"]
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
            f"""$d.Description='{titulo.replace("'", "''")}';"""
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
    buscado = "audio" if solo_audio else "video"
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
    estado["pasos"] = (["analizar", "audio", "convertir"] if formato == "mp3" else
                       ["analizar", "video", "audio", "unir"]) + ["guardar"]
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
    estado["mensaje"] = "carpeta"
    carpeta = elegir_carpeta()
    if carpeta is None:
        estado.update(mensaje="pendiente",
                      resultado="pendiente")
        return
    salida = pendiente["salida"]
    destino = nombre_libre(carpeta, pendiente["titulo"], salida.suffix[1:])
    shutil.move(salida, destino)
    limpiar_pendiente()
    estado.update(mensaje="listo", detalle=str(destino), porcentaje=100, resultado="ok")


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
        estado.update(mensaje="error", detalle=texto,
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
        self.responder(PAGINA.replace("__TOKEN__", TOKEN).replace("__REPO__", REPO)
                       .replace("__IDIOMA__", idioma)
                       .replace("__TEXTOS__", json.dumps(TEXTOS)), "text/html")

    def do_POST(self):
        global ultimo_contacto, idioma
        if not self.host_valido() or self.headers.get("X-Token") != TOKEN:
            return self.responder('{"mensaje":"recargar","ocupado":false,"pasos":[],"porcentaje":null,"resultado":"error"}', codigo=403)
        ultimo_contacto = time.time()
        largo = int(self.headers.get("Content-Length", 0))
        datos = json.loads(self.rfile.read(largo) or "{}")

        if datos.get("idioma") in TEXTOS:
            idioma = datos["idioma"]
        if self.path == "/idioma":
            try:
                AJUSTES.write_text(json.dumps({"idioma": idioma}))
            except OSError:
                pass  # no es grave: solo no se recordará
        if self.path == "/descargar":
            url, formato = datos.get("url", ""), datos.get("formato")
            calidad = datos.get("calidad")
            if calidad not in CALIDADES:
                calidad = "max"
            if not url.startswith(("http://", "https://")) or formato not in ("mp3", "mp4"):
                estado.update(mensaje="invalido", resultado="error")
            elif not estado["ocupado"]:
                estado.update(ocupado=True, mensaje="preparando",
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
    global idioma
    try:
        guardado = json.loads(AJUSTES.read_text())["idioma"]
        idioma = guardado if guardado in TEXTOS else ""
    except (OSError, ValueError, KeyError, TypeError):
        pass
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
