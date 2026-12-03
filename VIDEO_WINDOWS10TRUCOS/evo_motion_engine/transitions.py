# -*- coding: utf-8 -*-
"""EVO MOTION ENGINE · Transitions
Barridos geométricos y máscaras animadas como secuencias RGBA (overlay en el corte).
Breves (10–18 frames), con motivo tecnológico: barras de datos, iris de lente,
cuadrícula de circuito, wipe diagonal de marca.
"""
import math

from PIL import Image, ImageDraw

from .brand import BLACK, CYAN, ELECTRIC, YELLOW


def _base(size):
    return Image.new("RGBA", size, (0, 0, 0, 0))


def bars_frames(size=(1920, 1080), n=14, color=YELLOW, direction=1, columns=7):
    """Barras verticales que barren el corte (estilo datos/laboratorio)."""
    W, H = size
    frames = []
    cw = W // columns
    for k in range(n):
        p = k / (n - 1)
        img = _base(size)
        d = ImageDraw.Draw(img)
        for c in range(columns):
            local = p * 1.6 - (c / columns) * 0.6
            if 0 < local < 1:
                h = int(H * min(1.0, local * 1.4))
                x = c * cw
                if direction > 0:
                    d.rectangle((x, 0, x + cw - 6, h), fill=color + (255,))
                else:
                    d.rectangle((x, H - h, x + cw - 6, H), fill=color + (255,))
            elif local >= 1:
                x = c * cw
                # salida: restos que se apagan
                a = max(0, 1 - (local - 1) * 2.2)
                if a > 0:
                    col = tuple(int(v * a) for v in color) + (int(255 * a),)
                    if direction > 0:
                        d.rectangle((x, 0, x + cw - 6, H), fill=col)
                    else:
                        d.rectangle((x, 0, x + cw - 6, H), fill=col)
        frames.append(img)
    return frames


def iris_frames(size=(1920, 1080), n=14, color=CYAN):
    """Iris de lente: apertura/cierre circular con anillo de marca."""
    W, H = size
    cx, cy = W // 2, H // 2
    R = int(math.hypot(cx, cy))
    frames = []
    for k in range(n):
        p = k / (n - 1)
        img = _base(size)
        d = ImageDraw.Draw(img)
        if p < 0.5:  # barrido: círculo crece tapando
            r = int(R * (p / 0.5))
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=BLACK + (255,))
            d.ellipse((cx - r, cy - r, cx + r, cy + r),
                      outline=color + (255,), width=8)
        else:        # apertura: el círculo se abre
            q = (p - 0.5) / 0.5
            r0 = int(R * (1 - q * 0.98))
            # máscara: tapa todo menos el interior del círculo
            d.rectangle((0, 0, W, H), fill=BLACK + (255,))
            d.ellipse((cx - r0, cy - r0, cx + r0, cy + r0), fill=(0, 0, 0, 0))
            if r0 > 12:
                d.ellipse((cx - r0, cy - r0, cx + r0, cy + r0),
                          outline=color + (255,), width=max(2, int(10 * (1 - q))))
        frames.append(img)
    return frames


def grid_frames(size=(1920, 1080), n=14, color=ELECTRIC):
    """Cuadrícula de circuito: celdas que se encienden en cascada."""
    W, H = size
    cols, rows = 12, 7
    cw, ch = W // cols, H // rows
    order = [(c, r) for r in range(rows) for c in range(cols)]
    frames = []
    for k in range(n):
        p = k / (n - 1)
        img = _base(size)
        d = ImageDraw.Draw(img)
        lit = int(len(order) * min(1.0, p * 1.35))
        for i, (c, r) in enumerate(order[:lit]):
            age = p - i / len(order)
            a = 255 if age < 0.25 else max(0, int(255 * (1 - (age - 0.25) * 3)))
            if a > 8:
                d.rectangle((c * cw + 3, r * ch + 3, (c + 1) * cw - 3, (r + 1) * ch - 3),
                            fill=color + (a,))
        frames.append(img)
    return frames


def diagonal_frames(size=(1920, 1080), n=12, color=YELLOW):
    """Wipe diagonal de marca (dos franjas)."""
    W, H = size
    frames = []
    span = W + H
    for k in range(n):
        p = k / (n - 1)
        img = _base(size)
        d = ImageDraw.Draw(img)
        off = int(span * (p * 1.5 - 0.25))
        for shift, wdt in ((0, 260), (340, 130)):
            x0 = off - shift - wdt
            d.polygon([(x0, 0), (x0 + wdt, 0), (x0 + wdt + H, H), (x0 + H, H)],
                      fill=color + (255,))
        frames.append(img)
    return frames


TRANSITIONS = {
    "bars": bars_frames,
    "iris": iris_frames,
    "grid": grid_frames,
    "diagonal": diagonal_frames,
}


def cut_overlay(kind, size=(1920, 1080), n=14, **kw):
    """Secuencia de transición para un corte: se pega sobre el xfade
    (los primeros n/2 frames entran, los salen; aquí va completa)."""
    fn = TRANSITIONS.get(kind, bars_frames)
    return fn(size=size, n=n, **kw)


if __name__ == "__main__":
    import os
    from .brand import _PREVIEW
    imgs = []
    for kind in ("bars", "iris", "grid", "diagonal"):
        fr = cut_overlay(kind, n=8)
        imgs.append(fr[4].convert("RGB").resize((480, 270)))
    sheet = Image.new("RGB", (960, 540))
    for i, im in enumerate(imgs):
        sheet.paste(im, ((i % 2) * 480, (i // 2) * 270))
    sheet.save(os.path.join(_PREVIEW, "preview_transitions.jpg"), quality=88)
    print("transitions OK")
