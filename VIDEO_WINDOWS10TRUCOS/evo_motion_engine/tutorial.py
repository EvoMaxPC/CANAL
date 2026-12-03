# -*- coding: utf-8 -*-
"""EVO MOTION ENGINE · Tutorial System
Composiciones de captura real: encuadre, oscurecimiento de zonas secundarias,
resaltados, flechas animadas, indicadores de paso y callouts.
"""
from PIL import Image, ImageDraw, ImageFilter

from .brand import (BLACK, CYAN, GRAY, INK, WHITE, YELLOW, cover, dim, font,
    panel, GREEN, RED)


def screen_composition(shot, size=(1920, 1080), bezel=True, darken=0.45,
                       highlights=(), arrow=None, step=None, caption_text=None):
    """Compone una captura REAL de Windows sobre fondo técnico.
    shot: PIL.Image (captura). highlights: [(box_rel, color)] en coords 0..1.
    arrow: (from_rel, to_rel, color) en coords 0..1 de la captura.
    step: (n, label) → píldora PASO n. Devuelve RGBA 1920x1080."""
    W, H = size
    img = Image.new("RGBA", (W, H), BLACK + (255,))
    d = ImageDraw.Draw(img)
    # fondo técnico: rejilla sutil
    for gx in range(0, W, 80):
        d.line((gx, 0, gx, H), fill=(18, 22, 32, 255), width=1)
    for gy in range(0, H, 80):
        d.line((0, gy, W, gy), fill=(18, 22, 32, 255), width=1)

    # área de captura centrada con margen para UI de video
    mx, my = 150, 170
    box = (mx, my, W - mx, H - my - 60)
    bw, bh = box[2] - box[0], box[3] - box[1]
    sc = min(bw / shot.width, bh / shot.height)
    sw, sh = int(shot.width * sc), int(shot.height * sc)
    sx = box[0] + (bw - sw) // 2
    sy = box[1] + (bh - sh) // 2
    shot_r = shot.convert("RGBA").resize((sw, sh), Image.LANCZOS)

    # oscurecer zonas secundarias = la captura misma baja luminosidad si darken>0
    if darken > 0:
        shot_r = Image.blend(shot_r, Image.new("RGBA", (sw, sh), BLACK + (255,)), darken)

    if bezel:
        d.rounded_rectangle((sx - 14, sy - 14, sx + sw + 14, sy + sh + 14),
                            radius=14, fill=(10, 12, 18, 255),
                            outline=(48, 58, 78, 255), width=3)
    img.alpha_composite(shot_r, (sx, sy))

    # resaltados relativos a la captura
    for hr in highlights:
        if len(hr) == 3:
            rel, color, lw = hr
        else:
            rel, color = hr
            lw = 5
        x0 = sx + int(rel[0] * sw); y0 = sy + int(rel[1] * sh)
        x1 = sx + int(rel[2] * sw); y1 = sy + int(rel[3] * sh)
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle((x0, y0, x1, y1), radius=10,
                             outline=color + (255,), width=lw)
        # halo suave
        glow_l = lay.filter(ImageFilter.GaussianBlur(6))
        img = Image.alpha_composite(img, glow_l)
        img.alpha_composite(lay)

    # flecha animable por frame (progress): aquí estado final
    if arrow:
        (fx, fy), (tx, ty), color = arrow
        p1 = (sx + int(fx * sw), sy + int(fy * sh))
        p2 = (sx + int(tx * sw), sy + int(ty * sh))
        _draw_arrow(img, p1, p2, color)

    if step:
        n, label = step
        _step_pill(img, (mx + 6, my - 78), n, label)

    if caption_text:
        _bottom_caption(img, caption_text)

    return img


def _draw_arrow(img, p1, p2, color=YELLOW, width=9, head=26):
    d = ImageDraw.Draw(img)
    d.line((*p1, *p2), fill=color + (255,), width=width)
    import math
    ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
    for da in (math.pi * 0.85, -math.pi * 0.85):
        d.line((p2[0], p2[1],
                p2[0] + head * math.cos(ang + da),
                p2[1] + head * math.sin(ang + da)),
               fill=color + (255,), width=width)


def _step_pill(img, xy, n, label):
    x, y = xy
    fnt = font(34, "bold"); fl = font(30, "semi")
    d = ImageDraw.Draw(img)
    tw = d.textlength(f"PASO {n}", font=fnt)
    lw = d.textlength(label, font=fl)
    w = int(tw + lw + 76)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle((x, y, x + w, y + 56), radius=28,
                         fill=INK + (235,), outline=YELLOW + (255,), width=3)
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img)
    d.ellipse((x + 14, y + 12, x + 44, y + 44), fill=YELLOW + (255,))
    d.text((x + 29, y + 28), str(n), font=font(24, "bold"), fill=BLACK + (255,),
           anchor="mm")
    d.text((x + 58, y + 10), f"PASO {n}", font=fnt, fill=YELLOW + (255,))
    d.text((x + 62 + tw, y + 13), label, font=fl, fill=WHITE + (255,))


def _bottom_caption(img, text):
    d = ImageDraw.Draw(img)
    fnt = font(30, "mono")
    tw = d.textlength(text, font=fnt)
    x = (img.width - tw) // 2
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle((x - 22, img.height - 66, x + tw + 22, img.height - 18),
                         radius=12, fill=INK + (220,))
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img)
    d.text((x, img.height - 60), text, font=fnt, fill=CYAN + (255,))


def callout(img, xy, text, color=YELLOW, size=30, tail=None):
    """Etiqueta con cola hacia un punto (callout de edición)."""
    fnt = font(size, "semi")
    d = ImageDraw.Draw(img)
    tw = d.textlength(text, font=fnt)
    x, y = xy
    w, h = int(tw) + 36, size + 26
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle((x, y, x + w, y + h), radius=10,
                         fill=INK + (240,), outline=color + (255,), width=3)
    if tail:
        ld.polygon([(x + 24, y + h), (x + 54, y + h), (x + 30, y + h + 24)],
                   fill=INK + (240,))
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img)
    d.text((x + 18, y + 11), text, font=fnt, fill=WHITE + (255,))
    return img


def limitation_strip(text, width=1920):
    """Barra inferior: limitación honesta del truco (identidad EVO)."""
    fnt = font(30, "semi")
    img = Image.new("RGBA", (width, 74), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, width, 74), fill=(10, 12, 18, 235))
    d.rectangle((0, 0, 10, 74), fill=YELLOW + (255,))
    d.text((34, 20), "LÍMITE", font=font(28, "bold"), fill=YELLOW + (255,))
    d.text((150, 21), text, font=fnt, fill=GRAY + (255,))
    return img


if __name__ == "__main__":
    import os
    from .brand import _PREVIEW
    shot = Image.new("RGB", (1280, 720), (240, 240, 245))  # placeholder de prueba
    dd = ImageDraw.Draw(shot)
    dd.rectangle((40, 40, 1240, 120), fill=(230, 230, 235))
    dd.text((70, 60), "Windows 11 — Configuración", font=font(40), fill=(20, 20, 30))
    comp = screen_composition(
        shot,
        highlights=[((0.05, 0.35, 0.55, 0.55), YELLOW)],
        arrow=((0.85, 0.30), (0.40, 0.45), YELLOW),
        step=(2, "Abre Notificaciones"),
        caption_text="Configuración › Sistema › Notificaciones")
    comp.convert("RGB").save(os.path.join(_PREVIEW, "preview_tutorial.png"))
    print("tutorial OK")
