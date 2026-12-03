#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Video V2 AAA: Ken Burns + pasos que se revelan + transiciones xfade + grade + loudnorm."""
import subprocess, os, re, sys

BASE = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.join(BASE, "audio")
SLIDES = os.path.join(BASE, "slides_v2")
SUB = os.path.join(BASE, "v2", "subclips")
SEG = os.path.join(BASE, "v2", "segments")
os.makedirs(SUB, exist_ok=True); os.makedirs(SEG, exist_ok=True)

FF = subprocess.check_output([sys.executable, "-c", "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"], text=True).strip()
print("ffmpeg:", FF, flush=True)

def duration(path):
    out = subprocess.run([FF, "-hide_banner", "-i", path], capture_output=True, text=True).stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", out)
    h, mnt, s = m.groups()
    return int(h)*3600 + int(mnt)*60 + float(s)

def run(cmd, tag):
    print(f"[{tag}] {' '.join(cmd[1:4])} ...", flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-4000:]); raise SystemExit(f"falló {tag}")

T1 = "Truco uno: desactivar las animaciones pesadas. Windows gasta procesador cada vez que abres una ventana solo para hacer transiciones bonitas. Presiona Windows más R, escribe sysdm punto cpl y presiona Enter. Ve a Opciones avanzadas, en Rendimiento pulsa Configuración y marca Ajustar para obtener el mejor rendimiento. Ahora activa manualmente solo dos casillas: Mostrar vistas en miniatura en lugar de iconos, y Suavizar bordes para las fuentes de pantalla. Listo: las ventanas se abren al instante, sin tirones."
T2 = "Truco dos: apagar los programas fantasma de inicio. Cada programa que instalas quiere encenderse junto con tu PC y hace que arranque el doble de lento. Presiona Control más Shift más Escape para abrir el Administrador de tareas, pulsa Más detalles y ve a Aplicaciones de arranque. Revisa la columna Impacto de inicio y desactiva todo lo que no sea indispensable: Spotify, navegadores, Steam, Discord y lanzadores de juegos. Ojo: no desactives controladores de audio, antivirus ni nada de Intel, AMD o Nvidia. Todo lo demás, desactivado."
T9 = "Truco nueve: navegar más rápido y privado con DNS sobre HTTPS. Por defecto, tu proveedor de internet registra cada página a la que entras a través de su servidor DNS. Puedes hacer que tus páginas carguen más rápido y cifrar esas búsquedas directamente desde Windows once. Ve a Configuración, Red e Internet, haz clic en las propiedades de tu conexión, Wi-Fi o Ethernet, busca Asignación de servidor DNS y dale a Editar. Cámbialo de Automático a Manual y activa IPv4. En DNS preferido escribe uno punto uno punto uno punto uno, el DNS ultrarrápido de Cloudflare, y en cifrado de DNS selecciona Solo cifrado, DNS sobre HTTPS. Listo: tu conexión ahora es más veloz y nadie en tu red local sabrá qué webs visitas."
T10 = "Truco diez: frenar la telemetría agresiva de Windows. El último ajuste: evitar que Microsoft registre cómo escribes, qué buscas y tus hábitos de uso. Ve a Configuración, Privacidad y seguridad, entra en Diagnóstico y comentarios. Desactiva la opción Enviar datos de diagnóstico opcionales, deja solo los obligatorios. Desactiva Mejorar las entradas manuscritas y la escritura, y desactiva Experiencias personalizadas. No vas a romper nada del sistema, simplemente estás cerrando el grifo del envío constante de datos de rastreo."

d02 = duration(os.path.join(AUDIO, "02_t01_t02.mp3"))
d09 = duration(os.path.join(AUDIO, "09_t09_t10.mp3"))
split1 = d02 * len(T1) / (len(T1) + len(T2))
split9 = d09 * len(T9) / (len(T9) + len(T10))
print(f"split1={split1:.2f} split9={split9:.2f}", flush=True)

# (slides, audio, astart, adur, nombre)
segments = [
 (["hook.png"], "01_hook.mp3", 0, None, "seg00_hook"),
 ([f"t01_s{i}.png" for i in range(1,5)], "02_t01_t02.mp3", 0, split1, "seg01_t01"),
 ([f"t02_s{i}.png" for i in range(1,5)], "02_t01_t02.mp3", split1, d02-split1, "seg02_t02"),
 ([f"t03_s{i}.png" for i in range(1,5)], "03_t03.mp3", 0, None, "seg03_t03"),
 ([f"t04_s{i}.png" for i in range(1,5)], "04_t04.mp3", 0, None, "seg04_t04"),
 ([f"t05_s{i}.png" for i in range(1,5)], "05_t05.mp3", 0, None, "seg05_t05"),
 ([f"t06_s{i}.png" for i in range(1,5)], "06_t06.mp3", 0, None, "seg06_t06"),
 ([f"t07_s{i}.png" for i in range(1,5)], "07_t07.mp3", 0, None, "seg07_t07"),
 ([f"t08_s{i}.png" for i in range(1,5)], "08_t08.mp3", 0, None, "seg08_t08"),
 ([f"t09_s{i}.png" for i in range(1,5)], "09_t09_t10.mp3", 0, split9, "seg09_t09"),
 ([f"t10_s{i}.png" for i in range(1,5)], "09_t09_t10.mp3", split9, d09-split9, "seg10_t10"),
 (["outro.png"], "10_outro.mp3", 0, None, "seg11_outro"),
]
PAD = 0.6
seg_durs, seg_av = [], []
motion_idx = 0

for slides, audio, astart, adur, name in segments:
    full = duration(os.path.join(AUDIO, audio))
    if adur is None: adur = full - astart
    seg_dur = adur + PAD
    seg_durs.append(seg_dur)
    sub_dur = seg_dur / len(slides)
    frames = max(30, int(round(sub_dur * 30)))
    sub_files = []
    for si, sl in enumerate(slides):
        out = os.path.join(SUB, f"{name}_s{si}.mp4")
        sub_files.append(out)
        if os.path.exists(out) and os.path.getsize(out) > 10000:
            continue
        # Ken Burns alternado: zoom-in centrado / zoom-out centrado
        if motion_idx % 2 == 0:
            z = f"1+0.10*on/{frames}"
        else:
            z = f"1.10-0.10*on/{frames}"
        motion_idx += 1
        vf = (f"scale=2560:1440,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
              f":d={frames}:s=1920x1080:fps=30,format=yuv420p")
        run([FF, "-y", "-i", os.path.join(SLIDES, sl), "-vf", vf, "-t", f"{sub_dur:.3f}",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-r", "30", out],
            f"sub {name} s{si}")
    # concat subclips (corte seco = punch-in entre pasos)
    seg_v = os.path.join(SEG, name + "_v.mp4")
    if not (os.path.exists(seg_v) and os.path.getsize(seg_v) > 10000):
        lst = os.path.join(SEG, name + "_list.txt")
        with open(lst, "w") as f:
            for sf in sub_files: f.write(f"file '{sf}'\n")
        run([FF, "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", seg_v], f"concat {name}")
    # mux con audio (slice + pad + estéreo)
    seg_av_path = os.path.join(SEG, name + "_av.mp4")
    seg_av.append(seg_av_path)
    if os.path.exists(seg_av_path) and os.path.getsize(seg_av_path) > 10000:
        print(f"[skip] {name}_av", flush=True); continue
    run([FF, "-y", "-i", seg_v, "-ss", f"{astart:.3f}", "-i", os.path.join(AUDIO, audio),
         "-filter_complex", f"[1:a]apad=pad_dur={PAD:.2f},aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo[a]",
         "-map", "0:v", "-map", "[a]", "-t", f"{seg_dur:.3f}",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", seg_av_path], f"mux {name}")

# ---- Ensamblado final con xfade + acrossfade ----
T = 0.6
transitions = ["fade", "slideleft", "fadeblack", "dissolve", "slideright", "slideup", "fade", "slideleft", "dissolve", "fadeblack", "slideup"]
inputs = []
for p in seg_av: inputs += ["-i", p]
# cadena video
fc = []
prev_v, prev_a = "[0:v]", "[0:a]"
offset = seg_durs[0] - T
fc.append(f"{prev_v}{'[1:v]'}xfade=transition={transitions[0]}:duration={T}:offset={offset:.3f}[vx1]")
fc.append(f"{prev_a}{'[1:a]'}acrossfade=d={T}:c1=tri:c2=tri[ax1]")
cum = seg_durs[0]
for k in range(1, 11):
    cum += seg_durs[k]
    offset = cum - T * (k + 1)
    fc.append(f"[vx{k}][{k+1}:v]xfade=transition={transitions[k]}:duration={T}:offset={offset:.3f}[vx{k+1}]")
    fc.append(f"[ax{k}][{k+1}:a]acrossfade=d={T}:c1=tri:c2=tri[ax{k+1}]")
fc.append("[vx11]eq=contrast=1.07:saturation=1.18:brightness=0.01,unsharp=5:5:0.6:5:5:0.0,vignette=PI/5,format=yuv420p[vout]")
fc.append("[ax11]loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.95[aout]")
final = os.path.join(BASE, "10_TRUCOS_DE_WINDOWS_AAA_v2.mp4")
cmd = [FF, "-y"] + inputs + ["-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]",
       "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-c:a", "aac", "-b:a", "160k",
       "-movflags", "+faststart", final]
print("[final] xfade assembly...", flush=True)
run(cmd, "final")

fdur = duration(final)
print(f"FINAL V2: {final} dur={fdur:.1f}s ({int(fdur//60)}:{int(fdur%60):02d}) {os.path.getsize(final)/1e6:.1f} MB", flush=True)
# timeline final (con solapes xfade)
starts, cur = [], 0.0
for i, d in enumerate(seg_durs):
    starts.append(cur)
    cur += d - (T if i < len(seg_durs)-1 else 0)
with open(os.path.join(BASE, "timeline_v2.txt"), "w") as f:
    for (s_, e_, n) in zip(starts, [s+d for s, d in zip(starts, seg_durs)], [s[4] for s in segments]):
        f.write(f"{s_:.2f}\t{e_:.2f}\t{n}\n")
        print(f"  {int(s_//60):02d}:{int(s_%60):02d} {n}", flush=True)
print("DONE V2", flush=True)
