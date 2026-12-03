#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Efectos V3: secuencias de gráficos animados, frases kinetic, end card, logo intro, música."""
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_slides as B
import build_slides_v3 as S
import v3_data as D
from PIL import Image, ImageDraw, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
FX = os.path.join(BASE, "v3")
os.makedirs(os.path.join(FX, "chartseq", "gpu"), exist_ok=True)
os.makedirs(os.path.join(FX, "chartseq", "storage"), exist_ok=True)
os.makedirs(os.path.join(FX, "phrases"), exist_ok=True)
os.makedirs(os.path.join(FX, "logo"), exist_ok=True)

ACCENT, WHITE, DARKTXT = B.ACCENT, B.WHITE, B.DARKTXT
GRAY_BG = (248, 250, 252)

# ---------------- 1) gráficos animados ----------------
def gpu_frames(n=90):
    ox, oy, _, _ = S.GPU_REGION
    Wp = S.GPU_REGION[2] - ox
    Hp = S.GPU_REGION[3] - oy
    for f in range(n):
        g = f / (n - 1)
        g = min(1.0, g / 0.88)          # termina antes y sostiene
        img = Image.new("RGB", (Wp, Hp), GRAY_BG)
        d = ImageDraw.Draw(img)
        for i, v in enumerate([60, 85, 110, 144, 180]):
            bx = 22 + i * 90
            # slot fantasma (idéntico al slide base)
            d.rectangle((bx, 188 - v, bx + 60, 188), fill=(234, 240, 248), outline=(198, 210, 224), width=2)
            pi = (g - i * 0.09) / 0.55
            pi = max(0.0, min(1.0, pi))
            pi = 1 - (1 - pi) ** 2       # ease-out
            hv = int(v * pi)
            if hv > 2:
                d.rectangle((bx, 188 - hv, bx + 60, 188), fill=ACCENT)
            B.txt(d, (bx + 30, 204), str(v), B.font(18, bold=False), DARKTXT, anchor="mm")
        B.txt(d, (22, 220), "FPS", B.font(20), (100, 116, 139))
        img.save(os.path.join(FX, "chartseq", "gpu", f"f{f:03d}.png"))
    print(f"gpu frames: {n}", flush=True)

def storage_frames(n=60):
    ox, oy, _, _ = S.STORAGE_REGION
    Wp = S.STORAGE_REGION[2] - ox
    Hp = S.STORAGE_REGION[3] - oy
    for f in range(n):
        g = f / (n - 1)
        g = min(1.0, g / 0.85)
        s = g * g * (3 - 2 * g)
        frac = 0.62 + (0.38 - 0.62) * s
        img = Image.new("RGB", (Wp, Hp), GRAY_BG)
        d = ImageDraw.Draw(img)
        d.rectangle((22, 8, 846, 34), fill=(226, 232, 240))
        d.rectangle((22, 8, 22 + int(824 * frac), 34), fill=B.AMBER)
        B.txt(d, (22, 48), "Disco: 62% usado  →  38% tras limpiar", B.font(22, bold=False), DARKTXT)
        img.save(os.path.join(FX, "chartseq", "storage", f"f{f:03d}.png"))
    print(f"storage frames: {n}", flush=True)

# ---------------- 2) frases kinetic ----------------
def render_phrase(text, path, max_w=850, fsize=78):
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        return
    f = B.font(fsize)
    probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    while fsize > 30 and probe.textlength(text, font=f) > max_w:
        fsize -= 4
        f = B.font(fsize)
    tw = probe.textlength(text, font=f)
    padx, pady = 44, 30
    Wp, Hp = int(tw + 2 * padx), int(fsize * 1.35 + 2 * pady)
    img = Image.new("RGBA", (Wp, Hp), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((2, 6, Wp - 2, Hp - 2), radius=22, fill=(0, 0, 0, 140))   # sombra
    d.rounded_rectangle((0, 0, Wp - 4, Hp - 8), radius=22, fill=(4, 9, 18, 232),
                        outline=(0, 164, 239, 255), width=3)
    d.rectangle((16, 10, 22, Hp - 18), fill=ACCENT + (255,))                     # barra accent
    cx, cy = padx + 4, Hp // 2 - 4
    for dx, dy in [(-3, 0), (3, 0), (0, -3), (0, 3)]:
        d.text((cx + dx, cy + dy), text, font=f, fill=(0, 164, 239, 255), anchor="lm")
    d.text((cx, cy), text, font=f, fill=WHITE + (255,), anchor="lm")
    img.save(path)

def render_all_phrases():
    for i, p in enumerate(D.PHRASES):
        render_phrase(p["text"], os.path.join(FX, "phrases", f"p{i:02d}.png"))
    print(f"frases: {len(D.PHRASES)}", flush=True)

# ---------------- 3) end card ----------------
def render_endcard():
    path = os.path.join(FX, "endcard.png")
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        return
    img = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # banda inferior translúcida con degradado
    for yy in range(560, 1080, 4):
        a = int(200 * min(1.0, (yy - 560) / 220))
        d.rectangle((0, yy, 1920, yy + 4), fill=(2, 5, 10, a))
    # círculo suscripción
    d.ellipse((250, 700, 470, 920), outline=ACCENT + (255,), width=6)
    B.txt(d, (360, 810), "▶", B.font(56), ACCENT, anchor="mm")
    B.txt(d, (360, 965), "SUSCRÍBETE", B.font(34), WHITE, anchor="mm")
    # tarjeta próximo video
    d.rounded_rectangle((620, 640, 1820, 990), radius=26, outline=ACCENT + (255,), width=5)
    d.rounded_rectangle((620, 640, 1820, 692), radius=26, fill=(0, 164, 239, 60))
    B.txt(d, (660, 666), "PRÓXIMO VIDEO", B.font(30), ACCENT, anchor="lm")
    B.txt(d, (1220, 810), "5 apps open-source", B.font(56), WHITE, anchor="mm")
    B.txt(d, (1220, 880), "que necesitas en Windows", B.font(44), WHITE, anchor="mm")
    B.txt(d, (1220, 945), "Suscríbete para no perdértelo", B.font(30), B.GRAY, anchor="mm")
    img.save(path)
    print("endcard ok", flush=True)

# ---------------- 4) logo intro (2 s) — marca EVO LABS PC ----------------
def _cover(im, w, h):
    scale = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * scale) + 1, int(im.height * scale) + 1), Image.LANCZOS)
    x = (im.width - w) // 2; y = (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))

def build_logo():
    out_mp4 = os.path.join(FX, "logo_av.mp4")
    if os.path.exists(out_mp4) and os.path.getsize(out_mp4) > 50_000:
        return
    YELLOW = (255, 210, 30)
    # foto del canal (EVO LABS PC) oscurecida
    photo = _cover(Image.open(os.path.join(FX, "bg_brand.png")).convert("RGB"), 1920, 1080)
    photo = photo.filter(ImageFilter.GaussianBlur(1.0))
    photo = Image.blend(Image.new("RGB", (1920, 1080), (4, 9, 18)), photo, 0.42)
    # viñeta
    grad = Image.new("L", (1, 1080))
    for yy in range(1080):
        grad.putpixel((0, yy), int(80 * (yy / 1080)))
    photo = Image.composite(Image.new("RGB", (1920, 1080), (2, 5, 10)), photo, grad.resize((1920, 1080)))
    bg = photo.convert("RGBA")
    n = 60
    for f in range(n):
        img = bg.copy()
        d = ImageDraw.Draw(img)
        cx = 960
        # "BIENVENIDO A"
        a1 = int(255 * min(1.0, max(0.0, (f - 2) / 10.0)))
        if a1 > 0:
            d.text((cx, 398), "B I E V E N I D O   A", font=B.font(40),
                   fill=(210, 224, 240, a1), anchor="mm")
        # "EVO LABS PC" con pop
        p_in = min(1.0, max(0.0, (f - 8) / 16.0))
        ease = 1 - (1 - p_in) ** 3
        if p_in > 0:
            size = int(92 + 26 * ease)
            alpha = int(255 * min(1.0, p_in * 1.4))
            fnt = B.font(size)
            for dx, dy in [(-5, 0), (5, 0), (0, -5), (0, 5), (-3, -3), (3, 3)]:
                d.text((cx + dx, 486 + dy), "EVO LABS PC", font=fnt, fill=YELLOW + (alpha,), anchor="mm")
            d.text((cx, 486), "EVO LABS PC", font=fnt, fill=(255, 255, 255, alpha), anchor="mm")
        # subrayado amarillo que crece
        uw = int(560 * min(1.0, max(0.0, (f - 16) / 20.0)))
        if uw > 4:
            d.rectangle((cx - uw // 2, 548, cx + uw // 2, 556), fill=YELLOW + (255,))
        # bajada
        a2 = int(255 * min(1.0, max(0.0, (f - 26) / 10.0)))
        if a2 > 0:
            d.text((cx, 606), "TU LABORATORIO DE PC", font=B.font(32),
                   fill=(200, 215, 235, a2), anchor="mm")
        img.convert("RGB").save(os.path.join(FX, "logo", f"f{f:03d}.png"))
    FF = D.ff_bin()
    cmd = [FF, "-y", "-loglevel", "error", "-framerate", "30",
           "-i", os.path.join(FX, "logo", "f%03d.png"),
           "-f", "lavfi", "-t", "2.0", "-i", "anullsrc=r=44100:cl=stereo",
           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", out_mp4]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-2000:]); raise SystemExit("logo encode falló")
    print("logo_av.mp4 ok", flush=True)

# ---------------- 5) música ----------------
def build_music():
    D.synth_music(os.path.join(FX, "music.wav"), dur=540.0)

if __name__ == "__main__":
    gpu_frames()
    storage_frames()
    render_all_phrases()
    render_endcard()
    build_logo()
    build_music()
    print("DONE V3 FX", flush=True)
