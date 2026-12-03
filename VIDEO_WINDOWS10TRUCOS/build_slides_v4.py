#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Slides V4 — producción EVO LABS PC (motor reutilizable + escenas v4_scenes).
Beats por truco: PROBLEMA → EXPLICACIÓN → DEMOSTRACIÓN → RESULTADO(+límite).
Planos fijos (sin Ken Burns). Capturas REALES en la demostración.
FORCE=1 regenera todo; por defecto salta existentes >50KB.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)

from evo_motion_engine import brand as B
from evo_motion_engine import tech_graphics as TG
from evo_motion_engine import tutorial as TU
from evo_motion_engine import typography as T
import v4_scenes as SC

W, H = 1920, 1080
OUT = os.path.join(BASE, "v4", "slides_v4")
SHOTS = os.path.join(BASE, "v4", "shots")
PHOTOS = os.path.join(BASE, "v3")
FORCE = os.environ.get("FORCE") == "1"
os.makedirs(OUT, exist_ok=True)

GRID = (16, 20, 30)


def _save(img, name):
    path = os.path.join(OUT, name + ".png")
    if not FORCE and os.path.exists(path) and os.path.getsize(path) > 50_000:
        return False
    img.convert("RGB").save(path)
    return True


def _photo_path(photo):
    """Ruta de foto: relativas a BASE (v4/shots/...) o por defecto en v3/."""
    if not photo:
        return None
    cand = os.path.join(BASE, photo)
    if os.path.exists(cand):
        return cand
    return os.path.join(PHOTOS, photo)


def tech_bg(photo=None, dimf=0.34, grid=True):
    img = Image.new("RGBA", (W, H), B.BLACK + (255,))
    if photo:
        p = _photo_path(photo)
        if p and os.path.exists(p):
            ph = B.cover(Image.open(p).convert("RGB"), W, H)
            ph = Image.blend(Image.new("RGB", (W, H), B.BLACK), ph, dimf)
            img.alpha_composite(ph.convert("RGBA"))
    d = ImageDraw.Draw(img)
    if grid:
        for gx in range(0, W, 80):
            d.line((gx, 0, gx, H), fill=GRID + (110,), width=1)
        for gy in range(0, H, 80):
            d.line((0, gy, W, gy), fill=GRID + (110,), width=1)
    img = B.vignette(img.convert("RGB"), strength=0.5).convert("RGBA")
    return img


def chrome(img, trick_n, beat, footer=True):
    """Kicker superior-izquierdo + pie de marca."""
    d = ImageDraw.Draw(img)
    if trick_n:
        label = f"TRUCO {trick_n:02d} · {beat}"
    else:
        label = beat
    d.rectangle((70, 54, 78, 106), fill=B.YELLOW + (255,))
    d.text((96, 56), label, font=B.font(30, "semi"), fill=B.WHITE + (255,))
    if footer:
        d.text((1850, 1030), "EVO LABS PC · TU LABORATORIO DE PC",
               font=B.font(22, "regular"), fill=B.GRAY_DK + (255,), anchor="ra")
    return img


def wrapped(d, text, xy, fnt, width, fill, gap=12):
    words = text.split()
    line, lines = "", []
    for w in words:
        t = (line + " " + w).strip()
        if d.textlength(t, font=fnt) > width and line:
            lines.append(line)
            line = w
        else:
            line = t
    if line:
        lines.append(line)
    x, y = xy
    lh = fnt.size + gap
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def hud_decor(img, num=None, num_xy=(36, 500)):
    """Acentos de estilo de las ilustraciones del usuario (Gemini A):
    degradado púrpura, geometría dorada en bordes y número fantasma."""
    W, H = img.size
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    grad = Image.new("RGBA", (W, H))
    gd = ImageDraw.Draw(grad)
    for yy in range(H):
        t = yy / H
        a = int(46 * (1 - t) + 12 * t)
        gd.line([(0, yy), (W, yy)], fill=(46, 30, 70, a))
    ov.alpha_composite(grad)
    d = ImageDraw.Draw(ov)
    # cuña dorada arriba-derecha (el badge del video se pinta encima)
    d.polygon([(W, 0), (W, 330), (W - 64, 262), (W - 64, 56)],
              fill=(255, 210, 30, 64))
    d.polygon([(W, 330), (W, 372), (W - 64, 304), (W - 64, 262)],
              fill=(255, 210, 30, 120))
    # cuña inferior-izquierda
    d.polygon([(0, H), (0, H - 150), (118, H - 118), (330, H)],
              fill=(255, 210, 30, 58))
    if num:
        d.text(num_xy, num, font=B.font(340, "bold"),
               fill=(255, 210, 30, 24), stroke_width=3,
               stroke_fill=(255, 210, 30, 44))
    img.alpha_composite(ov)
    return img


# ------------------------------------------------------------ BEATS
def slide_problem(t):
    img = tech_bg(t["photo"], dimf=0.30)
    d = ImageDraw.Draw(img)
    chrome(img, t["n"], "PROBLEMA")
    # título a la izquierda
    y = 170
    fnt = B.font(74, "bold")
    y = wrapped(d, t["title"], (70, y), fnt, 900, B.WHITE + (255,), gap=6)
    d.rectangle((72, y + 10, 252, y + 18), fill=B.YELLOW + (255,))
    d.text((72, y + 56), t["sub"], font=B.font(34, "regular"),
           fill=B.CYAN + (255,))
    # cuerpo
    p = t["problem"]
    y2 = wrapped(d, p["head"], (70, y + 150), B.font(44, "bold"), 880,
                 B.YELLOW + (255,))
    wrapped(d, p["body"], (70, y2 + 18), B.font(32, "regular"), 870,
            B.GRAY + (255,))
    # marco de foto a la derecha con callout
    fx0, fy0, fx1, fy1 = 1030, 150, 1850, 900
    d.rounded_rectangle((fx0, fy0, fx1, fy1), radius=18,
                        outline=B.PANEL_EDGE + (255,), width=3)
    TU.callout(img, (1150, 940), p["callout"], color=B.RED)
    return img


def slide_explain(t):
    img = tech_bg(None)
    hud_decor(img, num=f"{t['n']:02d}")
    d = ImageDraw.Draw(img)
    chrome(img, t["n"], "EXPLICACIÓN")
    e = t["explain"]
    fnt = B.font(60, "bold")
    y = wrapped(d, t["title"], (70, 150), fnt, 860, B.WHITE + (255,), gap=6)
    d.rectangle((72, y + 6, 232, y + 14), fill=B.YELLOW + (255,))
    y = wrapped(d, e["body"], (70, y + 50), B.font(32, "regular"), 840,
                B.GRAY + (255,))
    kind = e["kind"]
    if kind == "before_after":
        comp = TG.before_after(e["rows"], w=880, title=e.get("title"))
        img.alpha_composite(comp, (1000, 210))
    elif kind == "checklist":
        comp = TG.checklist(e["items"], w=860, title=e.get("title"))
        img.alpha_composite(comp, (1010, 230))
    elif kind == "flow":
        comp = TG.flow_diagram(e["nodes"], w=880, h=340,
                               encrypt_at=e.get("encrypt_at"),
                               label=e.get("label"))
        img.alpha_composite(comp, (1000, 300))
    elif kind == "metric":
        comp = TG.metric_panel(e.get("title", "DIAGNÓSTICO"), e["value"],
                               note=e.get("note"), w=620, h=210)
        img.alpha_composite(comp, (1010, 240))
        # celdas de impacto ilustrativas (cualitativas)
        d2 = ImageDraw.Draw(img)
        for i, lab in enumerate(("ALTO", "MEDIO", "BAJO")):
            col = [B.RED, B.YELLOW, B.GREEN][i]
            d2.rounded_rectangle((1010 + i * 220, 520, 1010 + i * 220 + 190, 610),
                                 radius=14, fill=B.INK + (255,),
                                 outline=col + (255,), width=3)
            d2.text((1010 + i * 220 + 95, 565), lab, font=B.font(30, "bold"),
                    fill=col + (255,), anchor="mm")
        d2.text((1010, 650), "Columna Impacto del Administrador de tareas",
                font=B.font(24, "regular"), fill=B.GRAY_DK + (255,))
    elif kind == "keys":
        _keycaps(img, e["keys"], center=(1430, 430))
    return img


def _keycaps(img, keys, center=(1430, 430), scale=1.0):
    d = ImageDraw.Draw(img)
    kw, kh = int(170 * scale), int(150 * scale)
    gap = int(56 * scale)
    n = len(keys)
    total = n * kw + (n - 1) * gap
    x = center[0] - total // 2
    y = center[1] - kh // 2
    for k in keys:
        # tecla con profundidad
        d.rounded_rectangle((x, y + 10, x + kw, y + kh + 10), radius=18,
                            fill=(8, 10, 14, 255), outline=B.PANEL_EDGE + (255,),
                            width=3)
        d.rounded_rectangle((x, y, x + kw, y + kh), radius=18,
                            fill=B.INK + (255,), outline=B.YELLOW + (255,),
                            width=4)
        fnt = B.font(int(44 * scale), "bold")
        if d.textlength(k, font=fnt) > kw - 24:
            fnt = B.font(int(30 * scale), "bold")
        d.text((x + kw // 2, y + kh // 2), k, font=fnt, fill=B.WHITE + (255,),
               anchor="mm")
        if k != keys[-1]:
            d.text((x + kw + gap // 2, y + kh // 2), "+", font=B.font(40, "bold"),
                   fill=B.YELLOW + (255,), anchor="mm")
        x += kw + gap
    return img


def slide_demo(t):
    demo = t["demo"]
    if t["shot"]:
        shot = Image.open(os.path.join(SHOTS, t["shot"] + ".png")).convert("RGB")
        img = TU.screen_composition(
            shot,
            highlights=demo.get("hl") or (),
            arrow=demo.get("arrow"),
            step=demo.get("step"),
            caption_text=demo.get("caption"))
        # kicker del beat encima
        d = ImageDraw.Draw(img)
        d.rectangle((70, 30, 78, 70), fill=B.YELLOW + (255,))
        d.text((96, 30), f"TRUCO {t['n']:02d} · DEMOSTRACIÓN",
               font=B.font(28, "semi"), fill=B.WHITE + (255,))
        return img
    # T8: demostración de teclas (sin captura)
    img = tech_bg(t["photo"], dimf=0.28)
    d = ImageDraw.Draw(img)
    chrome(img, t["n"], "DEMOSTRACIÓN")
    d.text((960, 200), "MANTÉN PULSADO 1 SEGUNDO", font=B.font(52, "bold"),
           fill=B.WHITE + (255,), anchor="mm")
    _keycaps(img, t["explain"].get("keys", ["WIN", "CTRL", "SHIFT", "B"]),
             center=(960, 460), scale=1.4)
    d.text((960, 640), demo["caption"], font=B.font(34, "mono"),
           fill=B.CYAN + (255,), anchor="mm")
    # onda de pitido (baja, sin tocar el pie)
    for i in range(5):
        r = 20 + i * 22
        d.arc((960 - r, 810 - r, 960 + r, 810 + r), -60, 60,
              fill=B.YELLOW + (255,), width=6)
    d.text((960, 950), "Parpadeo + beep = driver reiniciado",
           font=B.font(30, "regular"), fill=B.GRAY + (255,), anchor="mm")
    return img


def slide_result(t):
    img = tech_bg(None)
    d = ImageDraw.Draw(img)
    chrome(img, t["n"], "RESULTADO")
    d.text((70, 140), t["title"], font=B.font(56, "bold"),
           fill=B.WHITE + (255,))
    d.rectangle((72, 214, 232, 222), fill=B.YELLOW + (255,))
    r = t["result"]
    comp = TG.checklist(r["changes"], w=1100, title="QUÉ CAMBIA")
    img.alpha_composite(comp, (70, 270))
    # panel lateral: foto del truco atenuada como contexto
    if t["photo"]:
        p = _photo_path(t["photo"])
        if p and os.path.exists(p):
            ph = B.cover(Image.open(p).convert("RGB"), 640, 520)
            ph = Image.blend(Image.new("RGB", (640, 520), B.BLACK), ph, 0.30)
            img.alpha_composite(ph.convert("RGBA"), (1220, 270))
            d.rounded_rectangle((1220, 270, 1860, 790), radius=16,
                                outline=B.PANEL_EDGE + (255,), width=3)
    img.alpha_composite(TU.limitation_strip(r["limits"]), (0, H - 74))
    return img


# ------------------------------------------------------------ HOOK / OUTRO
def slide_hook(i):
    s = SC.HOOK["slides"][i]
    img = tech_bg(None)
    # foto de marca de fondo
    p = os.path.join(PHOTOS, "bg_brand.png")
    if os.path.exists(p):
        ph = B.cover(Image.open(p).convert("RGB"), W, H)
        ph = Image.blend(Image.new("RGB", (W, H), B.BLACK), ph, 0.22)
        img = ph.convert("RGBA")
        img = B.vignette(img.convert("RGB"), 0.55).convert("RGBA")
    hud_decor(img)
    d = ImageDraw.Draw(img)
    chrome(img, None, s["beat"])
    if i == 0:
        fnt = B.font(120, "bold")
    else:
        fnt = B.font(96, "bold")
    y = wrapped(d, s["title"], (70, 300), fnt, 1500, B.WHITE + (255,), gap=8)
    d.rectangle((72, y + 14, 342, y + 26), fill=B.YELLOW + (255,))
    wrapped(d, s["body"], (72, y + 70), B.font(40, "regular"), 1300,
            B.GRAY + (255,))
    if i == 1:
        img.alpha_composite(T.kinetic_phrase("10 TRUCOS · CERO MITOS",
                                             size=90), (410, 720))
    if i == 2:
        # índice en rejilla
        labels = ["RENDIMIENTO", "ARRANQUE", "PRIVACIDAD", "JUEGOS",
                  "ALMACENAMIENTO", "RECUPERACIÓN"]
        for k, lab in enumerate(labels):
            x = 70 + (k % 3) * 430
            y2 = 760 + (k // 3) * 110
            d.rounded_rectangle((x, y2, x + 400, y2 + 86), radius=14,
                                fill=B.INK + (230,),
                                outline=B.YELLOW + (255,), width=2)
            d.text((x + 200, y2 + 43), lab, font=B.font(30, "bold"),
                   fill=B.WHITE + (255,), anchor="mm")
    return img


def slide_outro(i):
    s = SC.OUTRO["slides"][i]
    img = tech_bg(None)
    hud_decor(img)
    d = ImageDraw.Draw(img)
    chrome(img, None, s["beat"])
    y = wrapped(d, s["title"], (70, 240), B.font(92, "bold"), 1500,
                B.WHITE + (255,), gap=8)
    d.rectangle((72, y + 14, 342, y + 26), fill=B.YELLOW + (255,))
    wrapped(d, s["body"], (72, y + 70), B.font(40, "regular"), 1400,
            B.GRAY + (255,))
    if i == 2:
        img.alpha_composite(T.kinetic_phrase("SUSCRÍBETE", size=96),
                            (560, 700))
        d.text((960, 900), "PRÓXIMO: 5 APPS OPEN-SOURCE",
               font=B.font(36, "bold"), fill=B.CYAN + (255,), anchor="mm")
    return img


# ------------------------------------------------------------ THUMBNAIL
def thumbnail():
    img = tech_bg(None)
    p = os.path.join(PHOTOS, "bg_brand.png")
    if os.path.exists(p):
        ph = B.cover(Image.open(p).convert("RGB"), W, H)
        ph = Image.blend(Image.new("RGB", (W, H), B.BLACK), ph, 0.42)
        img = B.vignette(ph, 0.45).convert("RGBA")
    d = ImageDraw.Draw(img)
    # franja amarilla lateral
    d.rectangle((0, 0, 36, H), fill=B.YELLOW + (255,))
    d.text((90, 170), "EVO LABS PC", font=B.font(56, "bold"),
           fill=B.YELLOW + (255,))
    d.text((90, 300), "10 TRUCOS", font=B.font(170, "bold"),
           fill=B.WHITE + (255,))
    d.text((90, 500), "DE WINDOWS", font=B.font(170, "bold"),
           fill=B.WHITE + (255,))
    d.rectangle((94, 720, 694, 736), fill=B.YELLOW + (255,))
    d.text((90, 770), "QUE TRANSFORMARÁN TU PC", font=B.font(64, "bold"),
           fill=B.CYAN + (255,))
    d.text((90, 950), "Windows 10 y 11 · sin mitos · con límites explicados",
           font=B.font(36, "regular"), fill=B.GRAY + (255,))
    return img


# ------------------------------------------------------------ MAIN
# Ilustraciones del usuario (Gemini) que reemplazan beats generados.
# Los beats no listados conservan su slide generado (capturas Windows intactas).
ILL = {
    "t01_b2": "ill_t01.png",
    "t02_b2": "ill_t02.png",
    "t03_b2": "ill_t03.png",
    "t04_b2": "ill_t04.png",
    "t05_b2": "ill_t05.png",
    "t06_b2": "ill_t06.png",
    "t07_b2": "ill_t07.png",
    "t08_b3": "ill_t08demo.png",
    "t09_b2": "ill_t09.png",
    "outro_b3": "ill_outro3.png",
}


def _maybe_ill(name):
    """Devuelve la ilustración del usuario si existe para este beat."""
    f = ILL.get(name)
    if f:
        p = os.path.join(SHOTS, f)
        if os.path.exists(p):
            return Image.open(p)
    return None


def main():
    n = 0
    for t in SC.TRICKS:
        n += _save(slide_problem(t), f"{t['slug']}_b1") or 0
        n += _save(_maybe_ill(f"{t['slug']}_b2") or slide_explain(t),
                   f"{t['slug']}_b2") or 0
        n += _save(_maybe_ill(f"{t['slug']}_b3") or slide_demo(t),
                   f"{t['slug']}_b3") or 0
        n += _save(slide_result(t), f"{t['slug']}_b4") or 0
    for i in range(len(SC.HOOK["slides"])):
        n += _save(_maybe_ill(f"hook_b{i+1}") or slide_hook(i),
                   f"hook_b{i+1}") or 0
    for i in range(len(SC.OUTRO["slides"])):
        n += _save(_maybe_ill(f"outro_b{i+1}") or slide_outro(i),
                   f"outro_b{i+1}") or 0
    th = thumbnail()
    th.convert("RGB").save(os.path.join(BASE, "thumbnail_youtube_v4.png"))
    total = len([f for f in os.listdir(OUT) if f.endswith(".png")])
    print(f"SLIDES V4: {n} nuevos | total en dir: {total} | thumbnail ok")


if __name__ == "__main__":
    main()
