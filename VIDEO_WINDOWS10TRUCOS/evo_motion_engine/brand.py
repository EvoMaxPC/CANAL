# -*- coding: utf-8 -*-
"""EVO MOTION ENGINE · Brand System
Paleta, tipografía Rajdhani, helpers de composición, intro del canal,
chapas de capítulo (TRUCO NN/10) y paneles base.
Todo es función pura PIL → reutilizable en futuros videos.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

# ---------------------------------------------------------------- PALETA
BLACK = (6, 8, 10)
INK = (12, 15, 22)
PANEL = (16, 20, 30)
PANEL_EDGE = (36, 44, 60)
YELLOW = (255, 204, 0)
YELLOW_DIM = (170, 136, 10)
ELECTRIC = (46, 120, 255)
CYAN = (0, 204, 255)
WHITE = (245, 248, 252)
GRAY = (148, 160, 178)
GRAY_DK = (90, 100, 118)
GREEN = (52, 214, 130)
RED = (255, 84, 84)

BRAND_NAME = "EVO LABS PC"
BRAND_TAG = "TU LABORATORIO DE PC"
BRAND_PHIL = "Windows works for us, not us for Windows"

_ENGINE_DIR = os.path.dirname(os.path.abspath(__file__))
_FONTS = os.path.join(_ENGINE_DIR, "..", "v4", "fonts")
_PREVIEW = os.path.join(_ENGINE_DIR, "..", "v4")
_FALLBACK_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
_FALLBACK_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
_FALLBACK_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def font(size, weight="bold"):
    """weight: 'bold' | 'semi' | 'regular' | 'mono' (Rajdhani con fallback DejaVu)."""
    paths = {
        "bold": os.path.join(_FONTS, "Rajdhani-Bold.ttf"),
        "semi": os.path.join(_FONTS, "Rajdhani-SemiBold.ttf"),
        "regular": os.path.join(_FONTS, "Rajdhani-Medium.ttf"),
        "mono": _FALLBACK_MONO,
    }
    p = paths.get(weight, paths["bold"])
    if not os.path.exists(p):
        p = _FALLBACK_BOLD if weight in ("bold", "semi", "mono") else _FALLBACK_REG
    return ImageFont.truetype(p, size)


# ---------------------------------------------------------------- HELPERS
def cover(img, w, h):
    """Escala para cubrir (sin deformar) y centra recorte."""
    scale = max(w / img.width, h / img.height)
    img = img.resize((int(img.width * scale) + 1, int(img.height * scale) + 1), Image.LANCZOS)
    x = (img.width - w) // 2
    y = (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))


def vignette(img, strength=0.55):
    """Oscurece bordes (viñeta radial suave)."""
    w, h = img.size
    g = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(g)
    m = int(min(w, h) * 0.18)
    d.rectangle((m, m, w - m, h - m), fill=255)
    g = g.filter(ImageFilter.GaussianBlur(min(w, h) * 0.12))
    dark = Image.new("RGB", (w, h), BLACK)
    return Image.composite(img, Image.blend(img, dark, strength), g)


def dim(img, factor=0.45):
    """Oscurece toda la imagen (para que el texto respire)."""
    return Image.blend(img, Image.new("RGB", img.size, BLACK), 1 - factor)


def glow(img, xy, text, fnt, fill=WHITE, glow_color=YELLOW, passes=4, anchor="mm"):
    """Texto con halo. Dibuja pasos desplazados del color de glow detrás del texto."""
    d = ImageDraw.Draw(img)
    x, y = xy
    for r in range(passes, 0, -1):
        a = int(60 * (1 - r / (passes + 1)) + 30)
        col = tuple(list(glow_color)[:3]) if len(glow_color) >= 3 else glow_color
        for dx, dy in ((-r, 0), (r, 0), (0, -r), (0, r), (-r, -r), (r, r), (-r, r), (r, -r)):
            d.text((x + dx, y + dy), text, font=fnt, fill=col, anchor=anchor)
    d.text((x, y), text, font=fnt, fill=fill, anchor=anchor)
    return img


def panel(img, box, fill=PANEL, alpha=210, radius=16, outline=PANEL_EDGE, ow=2):
    """Panel translúcido redondeado sobre RGBA."""
    x0, y0, x1, y1 = box
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x0, y0, x1, y1), radius=radius,
                        fill=fill + (alpha,), outline=outline + (255,), width=ow)
    img.alpha_composite(lay)
    return img


def accent_bar(d, x, y, h, color=YELLOW, w=6):
    """Barra vertical de acento (marca de sección)."""
    d.rectangle((x, y, x + w, y + h), fill=color)


def ticks(d, x, y, w, n=10, active=0, color=YELLOW, done=GRAY_DK, h=6, gap=8):
    """Barra de progreso segmentada (10 trucos)."""
    seg = (w - gap * (n - 1)) / n
    for i in range(n):
        c = color if i == active else (color if i < active else done)
        d.rectangle((x + i * (seg + gap), y, x + i * (seg + gap) + seg, y + h), fill=c)


# ---------------------------------------------------------------- CHAPA DE CAPÍTULO
def chapter_badge(trick, total=10, active_ticks=True, width=560):
    """RGBA superior-izquierdo: 'TRUCO 03/10' + ticks de progreso.
    Se superpone en cada truco (elemento independiente, plano fijo)."""
    h = 96
    img = Image.new("RGBA", (width, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 8, h), fill=YELLOW + (255,))
    d.text((24, 14), f"TRUCO {trick:02d}", font=font(40, "bold"), fill=WHITE + (255,))
    tw = d.textlength(f"TRUCO {trick:02d}", font=font(40, "bold"))
    d.text((28 + tw, 18), f"/{total}", font=font(30, "semi"), fill=GRAY + (255,))
    if active_ticks:
        ticks(d, 26, 72, width - 60, n=total, active=trick - 1)
    return img


# ---------------------------------------------------------------- INTRO CANAL (2 s)
def logo_frame(t, dur=2.0, size=(1920, 1080), bg=None):
    """Frame de intro EVO LABS PC sobre foto de marca.
    t en segundos. Elementos: BIENVENIDO A → EVO LABS PC (glow) → subrayado
    → tagline → filosofía (aparece al final)."""
    w, h = size
    if bg is None:
        bg_path = os.path.join(_ENGINE_DIR, "..", "v3", "bg_brand.png")
        bg = Image.open(bg_path).convert("RGB") if os.path.exists(bg_path) \
            else Image.new("RGB", size, BLACK)
    base = cover(bg, w, h).filter(ImageFilter.GaussianBlur(1.0))
    base = Image.blend(Image.new("RGB", (w, h), BLACK), base, 0.45)
    # viñeta vertical
    grad = Image.new("L", (1, h))
    for yy in range(h):
        grad.putpixel((0, yy), int(70 * (yy / h)))
    base = Image.composite(Image.new("RGB", (w, h), (2, 4, 8)), base,
                           grad.resize((w, h)))
    img = base.convert("RGBA")
    d = ImageDraw.Draw(img)
    p = t / dur
    cx = w // 2

    a1 = int(255 * clamp01((t - 0.10) / 0.35))
    if a1:
        d.text((cx, int(h * 0.368)), "B I E V E N I D O   A", font=font(40),
               fill=(210, 224, 240, a1), anchor="mm")

    pin = clamp01((t - 0.27) / 0.55)
    if pin > 0:
        ease = 1 - (1 - pin) ** 3
        size_f = int(92 + 26 * ease)
        alpha = int(255 * min(1.0, pin * 1.4))
        fnt = font(size_f, "bold")
        for dx, dy in ((-5, 0), (5, 0), (0, -5), (0, 5), (-3, -3), (3, 3)):
            d.text((cx + dx, int(h * 0.45) + dy), BRAND_NAME, font=fnt,
                   fill=YELLOW + (alpha,), anchor="mm")
        d.text((cx, int(h * 0.45)), BRAND_NAME, font=fnt, fill=WHITE + (alpha,),
               anchor="mm")

    uw = int(560 * clamp01((t - 0.53) / 0.60))
    if uw > 4:
        y = int(h * 0.512)
        d.rectangle((cx - uw // 2, y, cx + uw // 2, y + 8), fill=YELLOW + (255,))

    a2 = int(255 * clamp01((t - 0.87) / 0.34))
    if a2:
        d.text((cx, int(h * 0.562)), BRAND_TAG, font=font(32),
               fill=(200, 215, 235, a2), anchor="mm")

    a3 = int(210 * clamp01((t - 1.35) / 0.40))
    if a3:
        d.text((cx, int(h * 0.640)), BRAND_PHIL, font=font(26, "regular"),
               fill=GRAY + (a3,), anchor="mm")

    if p > 0.92:  # salida: leve fundido a negro
        k = (p - 0.92) / 0.08
        img = Image.blend(img, Image.new("RGBA", img.size, BLACK + (255,)), k * 0.35)
    return img


def clamp01(x):
    return 0.0 if x < 0 else (1.0 if x > 1 else x)


# ---------------------------------------------------------------- SMOKE TEST
if __name__ == "__main__":
    out = os.path.join(_PREVIEW, "preview_brand.png")
    fr = logo_frame(1.5)
    fr.convert("RGB").save(out, quality=90)
    badge = chapter_badge(3)
    canvas = Image.new("RGBA", (1920, 1080), BLACK + (255,))
    canvas.alpha_composite(badge, (40, 36))
    canvas.convert("RGB").save(os.path.join(_PREVIEW, "preview_badge.png"))
    # verificación de que Rajdhani y la foto SÍ cargan
    assert font(40).getname()[0] == "Rajdhani", "fallback silencioso de fuente"
    px = fr.convert("RGB").getpixel((80, 80))
    assert sum(px) > 12, "bg de marca no cargó (fondo negro puro)"
    print("brand OK (Rajdhani + bg marca) →", out)
