#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Diapositivas V3: foto ÚNICA por truco + gráficos ghost (para animar) + cristal Fluent."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_slides as B  # regenera v1 al importar, inofensivo
from PIL import Image, ImageDraw, ImageFilter

W, H = B.W, B.H
BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "slides_v3")
os.makedirs(OUT, exist_ok=True)

ACCENT, GREEN, RED, AMBER = B.ACCENT, B.GREEN, B.RED, B.AMBER
WHITE, GRAY, DARKTXT = B.WHITE, B.GRAY, B.DARKTXT

# foto única por truco
BG_MAP = {
    "hook":  os.path.join(BASE, "v2", "bg_hook.jpg"),
    "01":    os.path.join(BASE, "v3", "bg_t01.jpg"),
    "02":    os.path.join(BASE, "v3", "bg_t02.jpg"),
    "03":    os.path.join(BASE, "v3", "bg_t03.jpg"),
    "04":    os.path.join(BASE, "v3", "bg_t04.jpg"),
    "05":    os.path.join(BASE, "v2", "bg_gaming.jpg"),
    "06":    os.path.join(BASE, "v3", "bg_t06.jpg"),
    "07":    os.path.join(BASE, "v3", "bg_t07.jpg"),
    "08":    os.path.join(BASE, "v3", "bg_t08.jpg"),
    "09":    os.path.join(BASE, "v3", "bg_t09.jpg"),
    "10":    os.path.join(BASE, "v2", "bg_privacy.jpg"),
    "outro": os.path.join(BASE, "v2", "bg_outro.jpg"),
}

# regiones de gráficos animables (coordenadas finales en el lienzo 1920x1080)
GPU_REGION    = (966, 358, 1436, 612)    # barras FPS del mock gpu
STORAGE_REGION= (966, 438, 1834, 518)    # barra de disco del mock storage
MOCK_XYWH = (960, 130, 880, 760)         # draw_mock en slides de truco

def load_bg(key, darken=0.62):
    im = Image.open(BG_MAP[key]).convert("RGB")
    scale = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * scale) + 1, int(im.height * scale) + 1), Image.LANCZOS)
    x = (im.width - W) // 2; y = (im.height - H) // 2
    im = im.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(1.2))
    dark = Image.new("RGB", (W, H), (4, 9, 18))
    im = Image.blend(dark, im, 1 - darken)
    grad = Image.new("L", (1, H))
    for yy in range(H):
        grad.putpixel((0, yy), int(90 * (yy / H)))
    grad = grad.resize((W, H))
    black = Image.new("RGB", (W, H), (2, 5, 10))
    return Image.composite(black, im, grad)

def glass(d, box, r=22, fill=(13, 22, 40), outline=(0, 164, 239)):
    sh = (box[0] + 6, box[1] + 12, box[2] + 6, box[3] + 12)
    d.rounded_rectangle(sh, radius=r, fill=(0, 0, 0))
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=2)
    d.rounded_rectangle((box[0] + 8, box[1] + 6, box[2] - 8, box[1] + 34), radius=14, fill=(30, 48, 80))

def glow_text(d, xy, s, f, fill=WHITE, anchor="la", glow=(0, 164, 239)):
    for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
        d.text((xy[0] + dx, xy[1] + dy), s, font=f, fill=glow, anchor=anchor)
    d.text(xy, s, font=f, fill=fill, anchor=anchor)

def topbar(d, progress, chapter):
    d.rectangle((0, 0, W, 72), fill=(3, 7, 14))
    B.txt(d, (60, 36), "10 TRUCOS DE WINDOWS", B.font(26), ACCENT, anchor="lm")
    B.txt(d, (W - 60, 36), chapter, B.font(24), GRAY, anchor="rm")
    d.rectangle((0, 72, W, 80), fill=(25, 40, 65))
    d.rectangle((0, 72, int(W * progress), 80), fill=ACCENT)
    d.rectangle((0, 72, int(W * progress), 74), fill=(140, 220, 255))
    B.txt(d, (60, H - 36), "Más rápido  |  Más privado  |  Más útil", B.font(22), GRAY, anchor="lm")
    B.txt(d, (W - 60, H - 36), "Windows 10 y 11", B.font(22), GRAY, anchor="rm")

def gpu_mock(d, x, y, w, h, p=0.0):
    """Mock GPU con slots fantasma; p=0 sin barras, p=1 barras completas."""
    cy = B.mock_window(d, x, y, w, h, "Juegos — Modo de juego y Gráficos")
    B.txt(d, (x + 28, cy + 30), "Modo de juego", B.font(26), DARKTXT)
    B.toggle(d, x + w - 130, cy + 12, True)
    B.txt(d, (x + 28, cy + 86), "GPU acelerada por hardware (HAGS)", B.font(24, bold=False), DARKTXT)
    B.toggle(d, x + w - 130, cy + 68, True)
    B.txt(d, (x + 28, cy + 140), "Latencia  42 ms  →  11 ms", B.font(24), GREEN)
    p = max(0.0, min(1.0, p))
    for i, v in enumerate([60, 85, 110, 144, 180]):
        bx = x + 28 + i * 90
        d.rectangle((bx, cy + 360 - v, bx + 60, cy + 360), fill=(234, 240, 248), outline=(198, 210, 224), width=2)
        hv = int(v * p)
        if hv > 2:
            d.rectangle((bx, cy + 360 - hv, bx + 60, cy + 360), fill=ACCENT)
        B.txt(d, (bx + 30, cy + 376), str(v), B.font(18, bold=False), DARKTXT, anchor="mm")
    B.txt(d, (x + 28, cy + 392), "FPS", B.font(20), (100, 116, 139))

def draw_mock_v3(d, kind, x, y, w, h):
    if kind == "gpu":
        gpu_mock(d, x, y, w, h, p=0.0)
    else:
        B.draw_mock(d, kind, x, y, w, h)

def trick_slide_v3(t, idx, reveal):
    img = load_bg(t["n"], darken=0.60)
    d = ImageDraw.Draw(img)
    topbar(d, (idx + 1) / 12, f"TRUCO {t['n']} / 10")
    glow_text(d, (60, 120), t["n"], B.font(130), ACCENT)
    B.pill(d, 60, 262, t["kick"].upper(), B.font(22), ACCENT)
    y = B.draw_wrapped(d, 60, 322, t["title"], B.font(52), 820, WHITE, lh=1.1)
    y = B.draw_wrapped(d, 60, y + 14, t["desc"], B.font(28, bold=False), 820, (200, 215, 235), lh=1.3)
    y += 18
    for i, s in enumerate(t["steps"], 1):
        on = i <= reveal
        if on:
            d.ellipse((60, y, 98, y + 38), fill=ACCENT)
            d.text((79, y + 19), str(i), font=B.font(22), fill=WHITE, anchor="mm")
            d.rectangle((52, y + 4, 56, y + 34), fill=ACCENT)
            y = B.draw_wrapped(d, 116, y + 4, s, B.font(26, bold=False), 760, WHITE, lh=1.25) + 14
        else:
            d.ellipse((60, y, 98, y + 38), outline=(90, 110, 140), width=2)
            d.text((79, y + 19), str(i), font=B.font(22), fill=(90, 110, 140), anchor="mm")
            y = B.draw_wrapped(d, 116, y + 4, s, B.font(26, bold=False), 760, (110, 125, 150), lh=1.25) + 14
    B.pill(d, 60, 900, t["shortcut"], B.font(24), (18, 30, 52))
    B.pill(d, 60, 950, "✓  " + t["result"], B.font(24), GREEN)
    d.rounded_rectangle((966, 142, 1846, 902), radius=22, fill=(0, 0, 0))
    mx, my, mw, mh = MOCK_XYWH
    draw_mock_v3(d, t["mock"], mx, my, mw, mh)
    img.save(os.path.join(OUT, f"t{t['n']}_s{reveal}.png"))
    print(f"v3 truco {t['n']} paso {reveal} ok", flush=True)

# ---- Hook ----
img = load_bg("hook", darken=0.55)
d = ImageDraw.Draw(img)
topbar(d, 1 / 12, "INTRODUCCIÓN")
glow_text(d, (W // 2, 200), "10 TRUCOS DE WINDOWS", B.font(96), WHITE, anchor="mm")
glow_text(d, (W // 2, 292), "que transformarán tu PC", B.font(64), ACCENT, anchor="mm")
B.txt(d, (W // 2, 362), "Windows 10 y 11  •  Más rápido  |  Más privado  |  Más útil", B.font(32, bold=False), (200, 215, 235), anchor="mm")
labels = ["Más rápido", "Más privado", "Más útil"]
cols = [ACCENT, GREEN, (124, 58, 237)]
total = sum(int(d.textlength(s, font=B.font(30))) + 56 for s in labels) + 40
x = (W - total) // 2
for s, c in zip(labels, cols):
    wpx, _ = B.pill(d, x, 412, s, B.font(30), c)
    x += wpx + 20
d.rounded_rectangle((466, 532, 1466, 912), radius=22, fill=(0, 0, 0))
B.draw_mock(d, "perf", 460, 520, 1000, 380)
B.txt(d, (W // 2, 950), "El truco 8 te salvará la vida  •  El truco 4 casi nadie lo usa", B.font(30), AMBER, anchor="mm")
img.save(os.path.join(OUT, "hook.png")); print("v3 hook ok", flush=True)

for i, t in enumerate(B.tricks):
    for r in range(1, 5):
        trick_slide_v3(t, i, r)

# ---- Outro ----
img = load_bg("outro", darken=0.58)
d = ImageDraw.Draw(img)
topbar(d, 1.0, "CONCLUSIÓN")
glow_text(d, (W // 2, 162), "¿Cuál truco no conocías?", B.font(72), WHITE, anchor="mm")
B.txt(d, (W // 2, 242), "El atajo de pantalla congelada  o  el portapapeles con historial", B.font(34, bold=False), (200, 215, 235), anchor="mm")
glass(d, (120, 320, 920, 860))
B.txt(d, (160, 360), "TU CHECKLIST — 10 CAMBIOS", B.font(28), ACCENT)
yy = 410
for t in B.tricks:
    B.checkbox(d, 160, yy, True, s=26)
    B.txt(d, (200, yy + 13), f"{t['n']}  {t['title']}", B.font(24, bold=False), WHITE, anchor="lm")
    yy += 44
glass(d, (1000, 320, 1800, 860))
B.txt(d, (1400, 380), "SI TE SIRVIÓ", B.font(28), GRAY, anchor="mm")
d.rounded_rectangle((1150, 420, 1650, 500), radius=40, fill=ACCENT)
B.txt(d, (1400, 460), "LIKE", B.font(36), WHITE, anchor="mm")
d.rounded_rectangle((1150, 530, 1650, 610), radius=40, fill=RED)
B.txt(d, (1400, 570), "SUSCRÍBETE", B.font(36), WHITE, anchor="mm")
B.txt(d, (1400, 660), "Próximo video:", B.font(26, bold=False), GRAY, anchor="mm")
B.txt(d, (1400, 700), "5 apps open-source", B.font(34), WHITE, anchor="mm")
B.txt(d, (1400, 745), "que necesitas en Windows", B.font(34), WHITE, anchor="mm")
B.txt(d, (W // 2, 950), "Comenta cuál no conocías  •  ¡Nos vemos en el próximo video!", B.font(30), AMBER, anchor="mm")
img.save(os.path.join(OUT, "outro.png")); print("v3 outro ok", flush=True)

# ---- Miniatura V3 ----
TW, TH = 1280, 720
timg = Image.open(BG_MAP["hook"]).convert("RGB")
scale = max(TW / timg.width, TH / timg.height)
timg = timg.resize((int(timg.width * scale) + 1, int(timg.height * scale) + 1), Image.LANCZOS)
tx = (timg.width - TW) // 2; ty = (timg.height - TH) // 2
timg = timg.crop((tx, ty, tx + TW, ty + TH))
timg = Image.blend(Image.new("RGB", (TW, TH), (4, 9, 18)), timg, 0.45)
td = ImageDraw.Draw(timg)
td.rectangle((0, 0, TW, 10), fill=ACCENT)
glow_text(td, (60, 80), "10 TRUCOS DE", B.font(84), WHITE)
glow_text(td, (60, 170), "WINDOWS", B.font(110), ACCENT)
B.txt(td, (60, 292), "que transformarán tu PC", B.font(44, bold=False), WHITE)
B.pill(td, 60, 372, "Más rápido", B.font(28), ACCENT)
B.pill(td, 330, 372, "Más privado", B.font(28), GREEN)
B.pill(td, 620, 372, "Más útil", B.font(28), (124, 58, 237))
B.txt(td, (60, 472), "El truco 8 te salvará la vida", B.font(36), AMBER)
td.ellipse((880, 70, 1220, 410), fill=ACCENT)
B.txt(td, (1050, 210), "10", B.font(170), WHITE, anchor="mm")
B.txt(td, (1050, 320), "TRUCOS", B.font(40), WHITE, anchor="mm")
B.txt(td, (60, 652), "Windows 10 y 11  •  Tutorial completo", B.font(26, bold=False), GRAY)
timg.save(os.path.join(BASE, "thumbnail_youtube_v3.png"))
print("v3 thumbnail ok", flush=True)
print("DONE V3 SLIDES", flush=True)
