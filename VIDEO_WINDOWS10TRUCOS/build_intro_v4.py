#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Keywords de retención para TODO el video V4 + flash en la intro.
Renderiza los 46 segs (duraciones idénticas), reaplica los 11 cortos
(cut_overlay) y NO toca audio/SRT. Uso:
  python3 build_intro_v4.py          # renderiza todo + cortes
  python3 build_intro_v4.py --check  # imprime plan
"""
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageChops, ImageDraw

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
import build_video_v4 as V4
from evo_motion_engine import brand as B
from evo_motion_engine import transitions as TR

FPS = V4.FPS
W, H = V4.W, V4.H
FFMPEG = V4.FFMPEG
SEGDIR = V4.SEGDIR
CUTS = V4.CUTS
GOLD = (255, 210, 30)

# Slots: default (960,900) = tercio inferior libre (sin subtítulos);
# b4 (resultado, franja inferior) = (960,852); intro conserva sus slots.
SLOT = (960, 900)
SLOT_B4 = (960, 852)

# (t0, t1, texto, size|0=auto, (cx, cy)) — tiempos LOCALES al segmento.
# Palabras tomadas de la narración real (D.BLOCKS) y cues del SRT.
KEYWORDS = {
    # --- intro (ya existente: slots propios + flashes) ---
    0: [(4.10, 6.55, "NO PEDISTE", 170, (960, 770)),
        (6.75, 9.45, "CONSUMIR RECURSOS", 148, (960, 770))],
    1: [(0.55, 3.05, "GAMER POTENTE", 158, (960, 205)),
        (9.90, 12.40, "TU PC VUELE", 170, (960, 205))],
    2: [(2.35, 5.60, "TRUCO 8", 140, (960, 672)),
        (8.50, 11.35, "TRUCO 4", 140, (960, 672))],
    # --- truco 01 ---
    3: [(1.0, 3.2, "ANIMACIONES PESADAS", 0, SLOT)],
    4: [(5.6, 8.2, "WINDOWS + R", 0, SLOT)],
    5: [(0.6, 3.1, "MEJOR RENDIMIENTO", 0, SLOT),
        (5.9, 8.0, "VISTAS EN MINIATURA", 0, SLOT)],
    6: [(1.0, 2.7, "AL INSTANTE", 0, SLOT_B4)],
    # --- truco 02 ---
    7: [(0.8, 3.1, "PROGRAMAS FANTASMA", 0, SLOT)],
    8: [(4.5, 6.2, "EL DOBLE DE LENTO", 0, SLOT),
        (6.5, 9.1, "CTRL + SHIFT + ESC", 0, SLOT)],
    9: [(3.2, 5.9, "IMPACTO DE INICIO", 0, SLOT),
        (13.5, 16.3, "NO DESACTIVES", 0, SLOT)],
    10: [(0.9, 2.7, "TODO DESACTIVADO", 0, SLOT_B4)],
    # --- truco 03 ---
    11: [(1.3, 3.9, "PUBLICIDAD", 0, SLOT)],
    12: [(0.9, 3.9, "ANUNCIOS INTEGRADOS", 0, SLOT),
         (6.7, 9.3, "PANTALLA DE BLOQUEO", 0, SLOT)],
    13: [(7.8, 10.7, "TRES CASILLAS", 0, SLOT),
         (13.9, 16.4, "SUGERENCIAS", 0, SLOT)],
    14: [(0.5, 2.7, "PROMOCIONES", 0, SLOT_B4)],
    # --- truco 04 ---
    15: [(1.3, 3.9, "SÚPER PORTAPAPELES", 0, SLOT)],
    16: [(0.6, 3.0, "PRODUCTIVIDAD", 0, SLOT),
         (11.4, 14.2, "WINDOWS + V", 0, SLOT)],
    17: [(1.4, 4.0, "HISTORIAL DEL PORTAPAPELES", 0, SLOT),
         (14.9, 18.3, "25 ELEMENTOS", 0, SLOT)],
    18: [],
    # --- truco 05 ---
    19: [(1.3, 3.4, "MODO DE JUEGO", 0, SLOT)],
    20: [(4.5, 7.1, "TARJETA GRÁFICA REAL", 0, SLOT)],
    21: [(4.5, 6.9, "GRÁFICOS", 0, SLOT),
         (13.2, 16.7, "GPU ACELERADA", 0, SLOT)],
    22: [(1.5, 2.8, "SURTA EFECTO", 0, SLOT_B4)],
    # --- truco 06 ---
    23: [(1.3, 3.4, "BLOATWARE", 0, SLOT)],
    24: [(2.6, 5.0, "CANDY CRUSH", 0, SLOT),
         (12.2, 14.3, "POR TAMAÑO", 0, SLOT)],
    25: [(4.1, 7.0, "DESINSTALA SIN MIEDO", 0, SLOT),
         (18.4, 21.5, "EN SEGUNDO PLANO", 0, SLOT)],
    26: [(0.7, 2.6, "MEMORIA RAM", 0, SLOT_B4)],
    # --- truco 07 ---
    27: [(1.3, 4.0, "LIMPIEZA AUTOMÁTICA", 0, SLOT)],
    28: [(0.6, 2.6, "GIGAS ENTEROS", 0, SLOT),
         (6.7, 8.7, "ARCHIVOS TEMPORALES", 0, SLOT)],
    29: [(1.7, 4.3, "SENSOR DE ALMACENAMIENTO", 0, SLOT),
         (17.7, 19.9, "+20 GIGAS", 0, SLOT)],
    30: [(0.9, 2.8, "MÁS DESAHOGADO", 0, SLOT_B4)],
    # --- truco 08 ---
    31: [(1.3, 3.5, "ATAJO SECRETO", 0, SLOT)],
    32: [(2.8, 6.4, "PANTALLA EN NEGRO", 0, SLOT),
         (10.9, 13.0, "NUNCA MÁS", 0, SLOT)],
    33: [(3.4, 6.7, "WIN + CTRL + SHIFT + B", 0, SLOT),
         (15.0, 17.4, "REINICIO EN CALIENTE", 0, SLOT)],
    34: [(1.2, 2.8, "ORO PURO", 0, SLOT_B4)],
    # --- truco 09 ---
    35: [(1.2, 4.4, "DNS SOBRE HTTPS", 0, SLOT)],
    36: [(0.8, 4.0, "PROVEEDOR REGISTRA", 0, SLOT),
         (10.2, 12.6, "CIFRAR BÚSQUEDAS", 0, SLOT)],
    37: [(3.0, 5.6, "WI-FI O ETHERNET", 0, SLOT),
         (12.9, 16.8, "DNS 1.1.1.1", 0, SLOT),
         (19.7, 22.5, "SOLO CIFRADO", 0, SLOT)],
    38: [],
    # --- truco 10 ---
    39: [(1.5, 3.3, "TELEMETRÍA", 0, SLOT)],
    40: [(1.7, 4.4, "CÓMO ESCRIBES", 0, SLOT),
         (7.2, 10.2, "PRIVACIDAD", 0, SLOT)],
    41: [(3.1, 6.9, "SOLO OBLIGATORIOS", 0, SLOT),
         (9.7, 12.4, "PERSONALIZADAS", 0, SLOT)],
    42: [(0.7, 2.7, "DATOS DE RASTREO", 0, SLOT_B4)],
    # --- cierre ---
    43: [(4.7, 6.8, "MÁS RÁPIDA", 0, SLOT)],
    44: [(1.7, 4.0, "¿CUÁL NO CONOCÍAS?", 0, SLOT),
         (5.5, 7.5, "PORTAPAPELES", 0, SLOT),
         (8.0, 9.6, "SUSCRÍBETE", 0, SLOT)],
    45: [(2.3, 5.3, "5 PROGRAMAS", 0, (960, 930)),
         (5.7, 7.6, "CÓDIGO ABIERTO", 0, (960, 930))],
}
# flash dorado por frame al inicio de la intro (seg0 sincroniza con el whoosh)
FLASH = {0: [180, 120, 65, 25, 10], 1: [120, 70, 30], 2: [120, 70, 30]}


def auto_size(text):
    n = len(text)
    return (170 if n <= 11 else 150 if n <= 15 else 135
            if n <= 19 else 120 if n <= 24 else 108)


def badge_for(slug):
    if slug.startswith("t") and "_b" in slug:
        n = int(slug[1:3])
        return (n, len(V4.SC.TRICKS))
    return None


def keyword_layer(text, size, alpha, rise, shine_p, max_w=1740):
    """Placa INK + borde dorado + texto dorado (stroke negro)."""
    while size >= 90:
        fnt = B.font(size, "bold")
        tmp = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
        bb = tmp.textbbox((0, 0), text, font=fnt, stroke_width=7)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        if tw + 92 <= max_w:
            break
        size -= 10
    px, py = 46, 26
    lw, lh = tw + px * 2, th + py * 2
    lay = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 0, lw - 1, lh - 1), radius=18,
                        fill=B.INK + (205,), outline=GOLD + (255,), width=3)
    d.text((px - bb[0], py - bb[1]), text, font=fnt, fill=GOLD + (255,),
           stroke_width=7, stroke_fill=(0, 0, 0, 255))
    if shine_p is not None:
        band = Image.new("L", (lw, lh), 0)
        bx = int(-140 + shine_p * (lw + 140))
        ImageDraw.Draw(band).rectangle((bx, 0, bx + 130, lh), fill=110)
        white = Image.new("RGBA", (lw, lh), (255, 255, 255, 0))
        white.putalpha(ImageChops.multiply(band, lay.getchannel("A")))
        lay.alpha_composite(white)
    if alpha < 255:
        lay.putalpha(lay.getchannel("A").point(
            lambda v, a=alpha: int(v * a / 255)))
    if rise:
        canvas = Image.new("RGBA", (lw, lh + rise), (0, 0, 0, 0))
        canvas.alpha_composite(lay, (0, rise))
        lay = canvas
    return lay


def frame_at(i, j):
    t = j / FPS
    slug = V4.SEGMENTS[i][1]
    base = Image.open(os.path.join(BASE, "v4", "slides_v4", slug + ".png"))
    if base.size != (W, H):
        base = base.resize((W, H))
    img = base.convert("RGBA")
    for (t0, t1, text, size, (cx, cy)) in KEYWORDS.get(i, []):
        if t < t0 or t > t1 + 0.25:
            continue
        if t < t0 + 0.20:
            p = (t - t0) / 0.20
            alpha, rise, shine = int(255 * p), int(26 * (1 - p)), None
        elif t > t1:
            p = (t - t1) / 0.25
            alpha, rise, shine = int(255 * (1 - p)), 0, None
        else:
            alpha, rise = 255, 0
            hp = (t - (t0 + 0.20)) / 0.45
            shine = hp if 0.0 <= hp <= 1.0 else None
        sz = size or auto_size(text)
        lay = keyword_layer(text, sz, alpha, rise, shine)
        img.alpha_composite(lay, (cx - lay.width // 2,
                                  cy - lay.height // 2))
    fl = FLASH.get(i, [])
    if j < len(fl) and fl[j] > 0:
        img.alpha_composite(Image.new("RGBA", (W, H), GOLD + (fl[j],)))
    # badge de capítulo (igual que build_video: entrada suave 8 frames)
    bd = badge_for(slug)
    if bd is not None:
        badge = B.chapter_badge(*bd)
        if j < 8:
            k = (j + 1) / 8.0
            badge = badge.copy()
            badge.putalpha(badge.getchannel("A").point(
                lambda v, k=k: int(v * k)))
        img.alpha_composite(badge, (W - badge.size[0] - 40, 30))
    return img


def render_seg(i):
    sub_dur = V4.SEG_DURS[i]
    n = max(1, int(round(sub_dur * FPS)))
    out = os.path.join(SEGDIR, f"seg_{i:02d}.mp4")
    tmp = os.path.join(SEGDIR, f"_tmp_kw_{i:02d}.avi")
    vw = cv2.VideoWriter(tmp, cv2.VideoWriter_fourcc(*"MJPG"), FPS, (W, H))
    for j in range(n):
        f = frame_at(i, j)
        vw.write(cv2.cvtColor(np.asarray(f.convert("RGB"), dtype=np.uint8),
                              cv2.COLOR_RGB2BGR))
    vw.release()
    enc = out + ".tmp.mp4"
    subprocess.run([FFMPEG, "-y", "-i", tmp,
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
                    "-pix_fmt", "yuv420p", enc],
                   check=True, capture_output=True)
    os.replace(enc, out)
    os.remove(tmp)
    if i % 10 == 0:
        print(f"SEG {i:02d} ({n} frames)", flush=True)


def apply_cuts():
    for i, kind in CUTS.items():
        frames = TR.cut_overlay(kind, size=(W, H), n=6)
        tmp = os.path.join(SEGDIR, f"_cut_{i:02d}.avi")
        vw = cv2.VideoWriter(tmp, cv2.VideoWriter_fourcc(*"MJPG"), FPS, (W, H))
        for f in frames:
            rgb = f.convert("RGB") if hasattr(f, "convert") else f
            vw.write(cv2.cvtColor(np.asarray(rgb), cv2.COLOR_RGB2BGR))
        vw.release()
        seg = os.path.join(SEGDIR, f"seg_{i:02d}.mp4")
        overlaid = seg + ".c.mp4"
        subprocess.run([FFMPEG, "-y", "-i", seg, "-i", tmp,
                        "-filter_complex",
                        "[1:v]format=rgba[ov];"
                        "[0:v][ov]overlay=0:0:enable='between(t,0,0.2)'[v]",
                        "-map", "[v]", "-c:v", "libx264", "-preset",
                        "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
                        overlaid],
                       check=True, capture_output=True)
        os.replace(overlaid, seg)
        os.remove(tmp)
        print(f"corte {i:02d} ({kind}) reaplicado", flush=True)


def main():
    if "--check" in sys.argv:
        total = 0
        for i in range(46):
            kws = KEYWORDS.get(i, [])
            total += len(kws)
            for k in kws:
                print(f"seg{i:02d} {k[0]:5.2f}-{k[1]:5.2f}  {k[2]}")
        print(f"TOTAL keywords: {total}")
        return
    if "--cuts-only" in sys.argv:
        apply_cuts()
        print("DONE CUTS ONLY")
        return
    for i in range(46):
        render_seg(i)
    apply_cuts()
    print("DONE KW VIDEO")


if __name__ == "__main__":
    main()
