# -*- coding: utf-8 -*-
"""EVO MOTION ENGINE · Typography System
Títulos con revelado por máscara, kickers, frases kinetic y subtítulos de sección.
Los títulos animados se generan como secuencias RGBA para overlay en FFmpeg.
"""
from PIL import Image, ImageDraw

from .brand import (CYAN, GRAY, WHITE, YELLOW, YELLOW_DIM, BLACK, font)


def title_static(text, sub=None, size=88, color=WHITE, accent=YELLOW,
                 kicker=None, width=1740):
    """Título compuesto estático (RGBA): kicker + título + subrayado + sub."""
    fnt = font(size, "bold")
    fsub = font(max(26, int(size * 0.36)), "regular")
    fk = font(30, "semi")
    w = width
    h = 64 + (44 if kicker else 0) + size + (16 if sub else 0) + int(size * 0.5)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    y = 10
    if kicker:
        d.text((4, y), kicker.upper(), font=fk, fill=YELLOW + (255,))
        y += 44
    d.text((4, y), text, font=fnt, fill=color + (255,))
    y += int(size * 1.06)
    d.rectangle((4, y, 4 + 180, y + 7), fill=accent + (255,))
    y += 23
    if sub:
        d.text((4, y), sub, font=fsub, fill=GRAY + (255,))
    return img


def title_frames(text, sub=None, size=88, n=22, kicker=None, width=1740,
                 color=WHITE, accent=YELLOW):
    """Revelado por máscara (barrido izquierda→derecha) + subrayado que crece.
    Devuelve n frames RGBA del mismo tamaño (overlay tipográfico)."""
    base = title_static(text, sub=sub, size=size, kicker=kicker, width=width,
                        color=color, accent=accent)
    w, h = base.size
    frames = []
    for k in range(n):
        p = k / max(1, n - 1)
        ease = 1 - (1 - p) ** 2
        mask = Image.new("L", (w, h), 0)
        md = ImageDraw.Draw(mask)
        reveal = int(w * ease * 0.92) + 2
        md.rectangle((0, 0, reveal, h), fill=255)
        # el subrayado crece con retardo
        under = Image.new("L", (w, h), 0)
        ud = ImageDraw.Draw(under)
        up = max(0.0, (p - 0.35) / 0.65)
        ud.rectangle((0, int(h * 0.72), int(190 * up), h), fill=255)
        frame = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        frame.paste(base, (0, 0), mask)
        if up > 0:
            acc = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            ad = ImageDraw.Draw(acc)
            ad.rectangle((4, int(h * 0.72), 4 + int(180 * up), int(h * 0.72) + 7),
                         fill=accent + (255,))
            frame = Image.alpha_composite(frame, acc)
        frames.append(frame)
    return frames


def kinetic_phrase(text, size=120, color=WHITE, glow_color=YELLOW, max_w=1500):
    """Frase kinetic de énfasis (estilo V3 pero con tipografía y color de marca)."""
    fnt = font(size, "bold")
    tmp = Image.new("RGBA", (10, 10))
    d = ImageDraw.Draw(tmp)
    while size > 40 and d.textlength(text, font=fnt) > max_w:
        size -= 6
        fnt = font(size, "bold")
    w = int(d.textlength(text, font=fnt)) + 80
    h = size + 70
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dd = ImageDraw.Draw(img)
    x, y = w // 2, h // 2
    for dx, dy in ((-4, 0), (4, 0), (0, -4), (0, 4), (-3, -3), (3, 3)):
        dd.text((x + dx, y + dy), text, font=fnt, fill=glow_color + (255,), anchor="mm")
    dd.text((x, y), text, font=fnt, fill=color + (255,), anchor="mm")
    # línea de marca bajo la frase
    tw = dd.textlength(text, font=fnt)
    dd.rectangle((x - tw // 2, y + size // 2 + 16, x + tw // 2, y + size // 2 + 24),
                 fill=YELLOW + (255,))
    return img


def caption(text, size=34, color=GRAY):
    """Pie técnico breve (monoespaciado)."""
    fnt = font(size, "mono")
    tmp = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    w = int(tmp.textlength(text, font=fnt)) + 8
    img = Image.new("RGBA", (w, size + 14), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.text((4, 4), text, font=fnt, fill=color + (255,))
    return img


if __name__ == "__main__":
    import os
    from .brand import _PREVIEW
    t = title_frames("DESACTIVAR ANIMACIONES", sub="Menos efectos, más respuesta",
                     kicker="truco 01 · problema", n=12)
    t[-1].convert("RGB").save(os.path.join(_PREVIEW, "preview_typo.png"))
    k = kinetic_phrase("VENTANAS AL INSTANTE")
    k.convert("RGB").save(os.path.join(_PREVIEW, "preview_kinetic.png"))
    print("typography OK")
