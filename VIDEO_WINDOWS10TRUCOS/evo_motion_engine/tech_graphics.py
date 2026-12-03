# -*- coding: utf-8 -*-
"""EVO MOTION ENGINE · Technical Graphics
Paneles de diagnóstico, comparaciones antes/después CUALITATIVAS,
diagramas de flujo y checklists. Regla: sin porcentajes inventados —
los valores los aporta el dato real; este módulo solo compone.
"""
from PIL import Image, ImageDraw

from .brand import (BLACK, CYAN, GRAY, GRAY_DK, INK, PANEL, PANEL_EDGE, WHITE,
                    YELLOW, GREEN, RED, font, panel)


def metric_panel(title, value, note=None, state="info", w=520, h=190):
    """Panel de diagnóstico. state: info | good | warn. value = texto honesto
    (p.ej. '3 procesos', 'Sí', 'Manual') — NUNCA números inventados."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img = panel(img, (0, 0, w, h), fill=PANEL, alpha=225)
    d = ImageDraw.Draw(img)
    accent = {"good": GREEN, "warn": RED}.get(state, CYAN)
    d.rectangle((0, 22, 8, h - 22), fill=accent + (255,))
    d.text((28, 22), title.upper(), font=font(26, "semi"), fill=GRAY + (255,))
    d.text((28, 66), value, font=font(56, "bold"), fill=WHITE + (255,))
    if note:
        d.text((28, h - 52), note, font=font(24, "regular"), fill=GRAY_DK + (255,))
    return img


def before_after(rows, w=860, title=None):
    """Comparación cualitativa antes/después por filas.
    rows: [(etiqueta, antes, después)] con estados texto ('ON'/'OFF'...)."""
    row_h = 96
    h = 70 + row_h * len(rows) + 20
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img = panel(img, (0, 0, w, h), fill=PANEL, alpha=225)
    d = ImageDraw.Draw(img)
    if title:
        d.text((26, 18), title.upper(), font=font(26, "semi"), fill=YELLOW + (255,))
    y = 64 if title else 22
    d.text((w - 350, y), "ANTES", font=font(24, "bold"), fill=RED + (255,))
    d.text((w - 170, y), "DESPUÉS", font=font(24, "bold"), fill=GREEN + (255,))
    y += 42
    for label, a, b in rows:
        d.text((26, y + 22), label, font=font(30, "semi"), fill=WHITE + (255,))
        d.text((w - 350, y + 24), a, font=font(28, "bold"),
               fill=RED + (255,) if a.upper() in ("ON", "ACTIVO", "LLENO", "SÍ")
               else GRAY + (255,))
        d.text((w - 170, y + 24), b, font=font(28, "bold"),
               fill=GREEN + (255,) if b.upper() in ("OFF", "INACTIVO", "LIMPIO", "NO")
               else WHITE + (255,))
        d.line((26, y + row_h - 8, w - 26, y + row_h - 8),
               fill=PANEL_EDGE + (255,), width=1)
        y += row_h
    return img


def flow_diagram(nodes, w=860, h=330, encrypt_at=None, label=None):
    """Diagrama de flujo horizontal: nodes = ['TU PC', 'DNS', 'WEB'].
    encrypt_at = índice de arista cifrada (dibuja candado y trazo amarillo)."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img = panel(img, (0, 0, w, h), fill=PANEL, alpha=225)
    d = ImageDraw.Draw(img)
    if label:
        d.text((26, 16), label.upper(), font=font(24, "semi"),
               fill=YELLOW + (255,))
    n = len(nodes)
    bw, bh = int(w * 0.24), 96
    gap = (w - 60 - bw * n) / max(1, n - 1)
    y = h // 2 - 20
    centers = []
    for i, name in enumerate(nodes):
        x = 30 + i * (bw + gap)
        d.rounded_rectangle((x, y - bh // 2, x + bw, y + bh // 2), radius=14,
                            fill=INK + (255,), outline=PANEL_EDGE + (255,), width=2)
        d.text((x + bw // 2, y), name, font=font(26, "bold"), fill=WHITE + (255,),
               anchor="mm")
        centers.append((x + bw, x))
    for i in range(n - 1):
        x0 = centers[i][0]
        x1 = centers[i + 1][1]
        cy = y
        enc = (encrypt_at == i)
        col = YELLOW if enc else CYAN
        d.line((x0 + 6, cy, x1 - 6, cy), fill=col + (255,), width=5)
        # punta de flecha
        d.polygon([(x1 - 6, cy), (x1 - 22, cy - 10), (x1 - 22, cy + 10)],
                  fill=col + (255,))
        if enc:
            cx = (x0 + x1) // 2
            d.rounded_rectangle((cx - 16, cy - 34, cx + 16, cy - 2), radius=6,
                                fill=YELLOW + (255,))
            d.arc((cx - 11, cy - 48, cx + 11, cy - 26), 180, 360,
                  fill=YELLOW + (255,), width=5)
    return img


def checklist(items, w=860, title=None, checked=True):
    """Lista de cambios/resultados con checks de marca."""
    row_h = 66
    h = 56 + row_h * len(items) + 12
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img = panel(img, (0, 0, w, h), fill=PANEL, alpha=225)
    d = ImageDraw.Draw(img)
    if title:
        d.text((26, 16), title.upper(), font=font(26, "semi"),
               fill=YELLOW + (255,))
    y = 58 if title else 18
    for it in items:
        d.rounded_rectangle((26, y + 12, 54, y + 40), radius=8,
                            fill=(YELLOW + (255,)) if checked else
                            (PANEL_EDGE + (255,)))
        if checked:
            d.line((33, y + 27, 41, y + 35, 50, y + 20), fill=BLACK + (255,),
                   width=4)
        d.text((72, y + 14), it, font=font(28, "semi"), fill=WHITE + (255,))
        y += row_h
    return img


if __name__ == "__main__":
    import os
    from .brand import _PREVIEW
    from .tutorial import limitation_strip
    canvas = Image.new("RGBA", (1920, 1080), BLACK + (255,))
    canvas.alpha_composite(metric_panel("Procesos de inicio", "5 desactivados",
                                        state="good"), (60, 80))
    canvas.alpha_composite(before_after([
        ("Animaciones de ventanas", "ON", "OFF"),
        ("Transparencias", "ON", "OFF"),
    ], title="Efectos visuales"), (620, 80))
    canvas.alpha_composite(flow_diagram(["TU PC", "DNS 1.1.1.1", "WEB"],
                                        encrypt_at=0, label="DNS sobre HTTPS"),
                           (60, 340))
    canvas.alpha_composite(checklist(["Historial con Win+V", "Texto e imágenes",
                                      "Borrado manual"], title="Resultado"),
                           (980, 340))
    canvas.alpha_composite(limitation_strip(
        "No todos los ajustes aumentan FPS — este mejora comodidad de arranque"))
    canvas.convert("RGB").save(os.path.join(_PREVIEW, "preview_tech.jpg"),
                               quality=88)
    print("tech_graphics OK")
