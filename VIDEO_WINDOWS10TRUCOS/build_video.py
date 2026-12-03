#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Arma el video final 1920x1080 a partir de diapositivas + narración."""
import subprocess, os, re, sys

BASE = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.join(BASE, "audio")
SLIDES = os.path.join(BASE, "slides")
SEG = os.path.join(BASE, "segments")
os.makedirs(SEG, exist_ok=True)

FF = subprocess.check_output([sys.executable, "-c", "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"], text=True).strip()
print("ffmpeg:", FF)

def duration(path):
    out = subprocess.run([FF, "-hide_banner", "-i", path], capture_output=True, text=True).stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", out)
    if not m: raise RuntimeError(f"sin duración: {path}\n{out}")
    h, mnt, s = m.groups()
    return int(h)*3600 + int(mnt)*60 + float(s)

# Textos exactos usados en la narración (para dividir los audios combinados)
T1 = "Truco uno: desactivar las animaciones pesadas. Windows gasta procesador cada vez que abres una ventana solo para hacer transiciones bonitas. Presiona Windows más R, escribe sysdm punto cpl y presiona Enter. Ve a Opciones avanzadas, en Rendimiento pulsa Configuración y marca Ajustar para obtener el mejor rendimiento. Ahora activa manualmente solo dos casillas: Mostrar vistas en miniatura en lugar de iconos, y Suavizar bordes para las fuentes de pantalla. Listo: las ventanas se abren al instante, sin tirones."
T2 = "Truco dos: apagar los programas fantasma de inicio. Cada programa que instalas quiere encenderse junto con tu PC y hace que arranque el doble de lento. Presiona Control más Shift más Escape para abrir el Administrador de tareas, pulsa Más detalles y ve a Aplicaciones de arranque. Revisa la columna Impacto de inicio y desactiva todo lo que no sea indispensable: Spotify, navegadores, Steam, Discord y lanzadores de juegos. Ojo: no desactives controladores de audio, antivirus ni nada de Intel, AMD o Nvidia. Todo lo demás, desactivado."
T9 = "Truco nueve: navegar más rápido y privado con DNS sobre HTTPS. Por defecto, tu proveedor de internet registra cada página a la que entras a través de su servidor DNS. Puedes hacer que tus páginas carguen más rápido y cifrar esas búsquedas directamente desde Windows once. Ve a Configuración, Red e Internet, haz clic en las propiedades de tu conexión, Wi-Fi o Ethernet, busca Asignación de servidor DNS y dale a Editar. Cámbialo de Automático a Manual y activa IPv4. En DNS preferido escribe uno punto uno punto uno punto uno, el DNS ultrarrápido de Cloudflare, y en cifrado de DNS selecciona Solo cifrado, DNS sobre HTTPS. Listo: tu conexión ahora es más veloz y nadie en tu red local sabrá qué webs visitas."
T10 = "Truco diez: frenar la telemetría agresiva de Windows. El último ajuste: evitar que Microsoft registre cómo escribes, qué buscas y tus hábitos de uso. Ve a Configuración, Privacidad y seguridad, entra en Diagnóstico y comentarios. Desactiva la opción Enviar datos de diagnóstico opcionales, deja solo los obligatorios. Desactiva Mejorar las entradas manuscritas y la escritura, y desactiva Experiencias personalizadas. No vas a romper nada del sistema, simplemente estás cerrando el grifo del envío constante de datos de rastreo."

d02 = duration(os.path.join(AUDIO, "02_t01_t02.mp3"))
d09 = duration(os.path.join(AUDIO, "09_t09_t10.mp3"))
split1 = d02 * len(T1) / (len(T1) + len(T2))
split9 = d09 * len(T9) / (len(T9) + len(T10))
print(f"d02={d02:.2f} split1={split1:.2f} | d09={d09:.2f} split9={split9:.2f}")

# (slide, audio, audio_start, audio_dur or None=full, nombre)
segments = [
 ("00_hook.png", "01_hook.mp3", 0, None, "seg00_hook"),
 ("01_truco01.png", "02_t01_t02.mp3", 0, split1, "seg01_t01"),
 ("02_truco02.png", "02_t01_t02.mp3", split1, d02-split1, "seg02_t02"),
 ("03_truco03.png", "03_t03.mp3", 0, None, "seg03_t03"),
 ("04_truco04.png", "04_t04.mp3", 0, None, "seg04_t04"),
 ("05_truco05.png", "05_t05.mp3", 0, None, "seg05_t05"),
 ("06_truco06.png", "06_t06.mp3", 0, None, "seg06_t06"),
 ("07_truco07.png", "07_t07.mp3", 0, None, "seg07_t07"),
 ("08_truco08.png", "08_t08.mp3", 0, None, "seg08_t08"),
 ("09_truco09.png", "09_t09_t10.mp3", 0, split9, "seg09_t09"),
 ("10_truco10.png", "09_t09_t10.mp3", split9, d09-split9, "seg10_t10"),
 ("11_outro.png", "10_outro.mp3", 0, None, "seg11_outro"),
]

PAD = 0.6
timeline = []  # (start, end, label)
t_cursor = 0.0
seg_files = []

for slide, audio, astart, adur, name in segments:
    full = duration(os.path.join(AUDIO, audio))
    if adur is None:
        adur = full - astart
    seg_dur = adur + PAD
    timeline.append((t_cursor, t_cursor + seg_dur, name))
    t_cursor += seg_dur
    out = os.path.join(SEG, name + ".mp4")
    seg_files.append(out)
    if os.path.exists(out) and os.path.getsize(out) > 10000:
        print(f"[skip] {name} ya existe")
        continue
    fade_out_start = max(0, seg_dur - 0.35)
    vf = f"scale=1920:1080,format=yuv420p,fade=t=in:st=0:d=0.3,fade=t=out:st={fade_out_start:.2f}:d=0.35"
    cmd = [FF, "-y",
           "-loop", "1", "-framerate", "30", "-i", os.path.join(SLIDES, slide),
           "-ss", f"{astart:.3f}", "-i", os.path.join(AUDIO, audio),
           "-filter_complex", f"[0:v]{vf}[v];[1:a]apad=pad_dur={PAD:.2f},aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo[a]",
           "-map", "[v]", "-map", "[a]",
           "-t", f"{seg_dur:.3f}",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", "30",
           "-c:a", "aac", "-b:a", "128k",
           out]
    print(f"[render] {name} dur={seg_dur:.2f}s")
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-3000:])
        raise SystemExit(f"falló {name}")

# Concat
listfile = os.path.join(SEG, "concat.txt")
with open(listfile, "w", encoding="utf-8") as f:
    for sf in seg_files:
        f.write(f"file '{sf}'\n")
final = os.path.join(BASE, "10_TRUCOS_DE_WINDOWS_que_transformaran_tu_PC.mp4")
cmd = [FF, "-y", "-f", "concat", "-safe", "0", "-i", listfile,
       "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
       "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", final]
print("[concat] armando video final...")
r = subprocess.run(cmd, capture_output=True, text=True)
if r.returncode != 0:
    print(r.stderr[-3000:])
    raise SystemExit("falló concat")

fdur = duration(final)
print(f"FINAL: {final} duracion={fdur:.1f}s ({int(fdur//60)}:{int(fdur%60):02d}) tam={os.path.getsize(final)/1e6:.1f} MB")
for s, e, n in timeline:
    print(f"  {int(s//60):02d}:{int(s%60):02d} - {int(e//60):02d}:{int(e%60):02d}  {n}")

# Guardar timeline para subtítulos/descripción
with open(os.path.join(BASE, "timeline.txt"), "w", encoding="utf-8") as f:
    for s, e, n in timeline:
        f.write(f"{s:.2f}\t{e:.2f}\t{n}\n")
print("DONE")
