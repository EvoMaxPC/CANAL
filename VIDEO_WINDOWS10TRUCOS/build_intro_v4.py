#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Intro V4 — retención: keywords grandes sincronizadas con la narración
real + flash dorado en los cortes de beat. Renderiza SOLO los segs 0-2
(hook) con duraciones idénticas (audio/SRT intactos). Uso:
  python3 build_intro_v4.py          # renderiza segs 0-2
  python3 build_intro_v4.py --check  # solo imprime el plan
"""
import os
import subprocess
import sys

from PIL import Image, ImageChops, ImageDraw

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
import build_video_v4 as V4
from evo_motion_engine import brand as B

FPS = V4.FPS
W, H = V4.W, V4.H
FFMPEG = V4.FFMPEG
SEGDIR = V4.SEGDIR
GOLD = (255, 210, 30)

# (t0, t1, texto, tamaño, (cx, cy)) — tiempos LOCALES al segmento.
# Todas las palabras salen de la narración real (D.BLOCKS[0]).
KEYWORDS = {
    0: [(4.10, 6.55, "NO PEDISTE", 170, (960, 770)),
        (6.75, 9.45, "CONSUMIR RECURSOS", 148, (960, 770))],
    1: [(0.55, 3.05, "GAMER POTENTE", 158, (960, 205)),
        (9.90, 12.40, "TU PC VUELE", 170, (960, 205))],
    2: [(2.35, 5.60, "TRUCO 8", 140, (960, 672)),
        (8.50, 11.35, "TRUCO 4", 140, (960, 672))],
}
# flash dorado por frame al inicio de cada beat (seg0 sincroniza con el whoosh)
FLASH = {0: [180, 120, 65, 25, 10], 1: [120, 70, 30], 2: [120, 70, 30]}


def keyword_layer(text, size, alpha, rise, shine_p):
    """Capa RGBA: placa INK + borde dorado + texto dorado con stroke.
    shine_p: barrido de brillo 0..1 o None."""
    fnt = B.font(size, "bold")
    tmp = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    bb = tmp.textbbox((0, 0), text, font=fnt, stroke_width=7)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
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
        if t < t0 + 0.20:                       # entrada: fundido + subida
            p = (t - t0) / 0.20
            alpha, rise, shine = int(255 * p), int(26 * (1 - p)), None
        elif t > t1:                            # salida
            p = (t - t1) / 0.25
            alpha, rise, shine = int(255 * (1 - p)), 0, None
        else:                                   # sostén + barrido de brillo
            alpha, rise = 255, 0
            hp = (t - (t0 + 0.20)) / 0.45
            shine = hp if 0.0 <= hp <= 1.0 else None
        lay = keyword_layer(text, size, alpha, rise, shine)
        img.alpha_composite(lay, (cx - lay.width // 2,
                                  cy - lay.height // 2))
    fl = FLASH.get(i, [])
    if j < len(fl) and fl[j] > 0:
        img.alpha_composite(Image.new("RGBA", (W, H), GOLD + (fl[j],)))
    return img


def render_seg(i):
    sub_dur = V4.SEG_DURS[i]
    n = max(1, int(round(sub_dur * FPS)))
    out = os.path.join(SEGDIR, f"seg_{i:02d}.mp4")
    tmp = os.path.join(SEGDIR, f"_tmp_intro_{i:02d}.avi")
    import cv2
    import numpy as np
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
    print(f"seg {i:02d} ({V4.SEGMENTS[i][1]}) -> {n} frames, "
          f"{os.path.getsize(out)} B", flush=True)


def main():
    if "--check" in sys.argv:
        for i in range(3):
            print(f"seg{i} {V4.SEGMENTS[i][1]} dur={V4.SEG_DURS[i]} "
                  f"kws={KEYWORDS[i]}")
        return
    for i in range(3):
        render_seg(i)
    print("DONE INTRO V4")


if __name__ == "__main__":
    main()
