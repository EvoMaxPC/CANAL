#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genera diapositivas 1920x1080 estilo tutorial YouTube para '10 trucos de Windows'."""
from PIL import Image, ImageDraw, ImageFont
import os, textwrap

W, H = 1920, 1080
OUT = os.path.join(os.path.dirname(__file__), "slides")
os.makedirs(OUT, exist_ok=True)

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

BG = (11, 18, 32)
PANEL = (19, 30, 51)
PANEL2 = (27, 42, 69)
ACCENT = (0, 164, 239)      # Windows blue
ACCENT2 = (0, 120, 212)
GREEN = (16, 185, 129)
RED = (239, 68, 68)
AMBER = (245, 158, 11)
WHITE = (255, 255, 255)
GRAY = (176, 190, 197)
DARKTXT = (15, 23, 42)

def font(size, bold=True):
    return ImageFont.truetype(FB if bold else FR, size)

def rr(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)

def txt(d, xy, s, f, fill=WHITE, anchor="la"):
    d.text(xy, s, font=f, fill=fill, anchor=anchor)

def wrap_text(d, s, f, max_w):
    words = s.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= max_w:
            cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def draw_wrapped(d, x, y, s, f, max_w, fill=WHITE, lh=1.25):
    lines = wrap_text(d, s, f, max_w)
    yy = y
    for ln in lines:
        d.text((x, yy), ln, font=f, fill=fill)
        yy += int(f.size * lh)
    return yy

def pill(d, x, y, s, f, fill, tfill=WHITE, pad_x=18, pad_y=10):
    w = int(d.textlength(s, font=f)) + pad_x*2
    h = f.size + pad_y*2
    rr(d, (x, y, x+w, y+h), h//2, fill=fill)
    d.text((x+w//2, y+h//2), s, font=f, fill=tfill, anchor="mm")
    return w, h

def toggle(d, x, y, on=True, w=72, h=36):
    fill = ACCENT if on else (100, 116, 139)
    rr(d, (x, y, x+w, y+h), h//2, fill=fill)
    cx = x + w - h//2 - 4 if on else x + h//2 + 4
    d.ellipse((cx-13, y+h//2-13, cx+13, y+h//2+13), fill=WHITE)

def checkbox(d, x, y, checked=True, s=28):
    fill = ACCENT if checked else PANEL2
    rr(d, (x, y, x+s, y+s), 6, fill=fill, outline=(120,140,170), width=2)
    if checked:
        d.text((x+s//2, y+s//2-2), "✓", font=font(20), fill=WHITE, anchor="mm")
    else:
        d.text((x+s//2, y+s//2-2), "✕", font=font(16), fill=RED, anchor="mm")

def base_slide(progress, chapter):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    # subtle grid dots
    for gx in range(0, W, 80):
        for gy in range(0, H, 80):
            d.ellipse((gx+2, gy+2, gx+4, gy+4), fill=(30, 45, 75))
    # top bar
    d.rectangle((0, 0, W, 72), fill=(8, 13, 24))
    txt(d, (60, 36), "10 TRUCOS DE WINDOWS", font(26), ACCENT, anchor="lm")
    txt(d, (W-60, 36), chapter, font(24), GRAY, anchor="rm")
    # progress bar
    d.rectangle((0, 72, W, 80), fill=(30, 45, 75))
    d.rectangle((0, 72, int(W*progress), 80), fill=ACCENT)
    # footer
    txt(d, (60, H-36), "Más rápido  |  Más privado  |  Más útil", font(22), GRAY, anchor="lm")
    txt(d, (W-60, H-36), "Windows 10 y 11", font(22), GRAY, anchor="rm")
    return img, d

def mock_window(d, x, y, w, h, title):
    rr(d, (x, y, x+w, y+h), 18, fill=(248, 250, 252), outline=(203, 213, 225), width=2)
    # title bar
    d.rounded_rectangle((x, y, x+w, y+56), radius=18, fill=(241, 245, 249))
    d.rectangle((x, y+28, x+w, y+56), fill=(241, 245, 249))
    for i, c in enumerate([(239,68,68),(245,158,11),(16,185,129)]):
        d.ellipse((x+20+i*28, y+18, x+36+i*28, y+34), fill=c)
    txt(d, (x+w//2, y+28), title, font(22), DARKTXT, anchor="mm")
    return y+56

def keycap(d, cx, cy, s, fsize=30, w=None):
    f = font(fsize)
    tw = d.textlength(s, font=f)
    kw = w or int(tw + 44)
    kh = 64
    rr(d, (cx-kw//2, cy-kh//2, cx+kw//2, cy+kh//2), 12, fill=(30, 41, 59), outline=(100, 150, 200), width=2)
    d.text((cx, cy), s, font=f, fill=WHITE, anchor="mm")
    return kw

# ---------- datos ----------
tricks = [
 dict(n="01", title="Desactivar las animaciones pesadas", kick="Fluidez instantánea", desc="Windows gasta procesador en cada ventana solo para hacer transiciones bonitas. Las eliminamos sin perder estética.",
      steps=["Windows + R  →  escribe  sysdm.cpl  →  Enter", "Opciones avanzadas  →  Rendimiento  →  Configuración", "Marca: Ajustar para obtener el mejor rendimiento", "Reactiva solo: miniaturas  +  suavizar fuentes"],
      shortcut="Windows + R  →  sysdm.cpl", result="Ventanas al instante, sin tirones", mock="perf"),
 dict(n="02", title="Apagar los programas fantasma de inicio", kick="Arranque ultrarrápido", desc="Cada programa quiere encenderse con tu PC. Apágalos y tu arranque dejará de tardar el doble.",
      steps=["Ctrl + Shift + Esc  →  Administrador de tareas", "Más detalles  →  Aplicaciones de arranque", "Revisa la columna Impacto de inicio", "Desactiva Spotify, Steam, Discord, navegadores…"],
      shortcut="Ctrl + Shift + Esc", result="Arranque mucho más rápido", mock="startup"),
 dict(n="03", title="Matar la publicidad y sugerencias", kick="Cero anuncios del sistema", desc="Windows trae anuncios en Inicio, bloqueo y notificaciones. Vamos a callarlo por completo.",
      steps=["Windows + I  →  Sistema  →  Notificaciones", "Baja al final  →  Configuración adicional", "Desmarca: experiencia de bienvenida", "Desmarca: sugerencias y trucos de Windows"],
      shortcut="Configuración → Sistema → Notificaciones", result="Sin promociones de Microsoft", mock="ads"),
 dict(n="04", title="Activar el súper portapapeles", kick="La mejor productividad que nadie usa", desc="Copia 25 cosas y elige cualquiera después. Ya no pierdes lo primero que copiaste.",
      steps=["Presiona Windows + V en tu teclado", "Haz clic en Activar en Historial del portapapeles", "Copia textos, imágenes y enlaces: todo se guarda", "Ancla tu correo, cuenta o texto favorito"],
      shortcut="Windows + V", result="Historial de 25 elementos + anclados", mock="clip"),
 dict(n="05", title="Modo de juego + GPU acelerada (HAGS)", kick="Máximo rendimiento gráfico", desc="Dile a Windows que priorice tu tarjeta gráfica real y reduzca la latencia al jugar o editar.",
      steps=["Windows + I  →  Juegos  →  Modo de juego: ACTIVADO", "Gráficos  →  Configuración predeterminada", "Activa: Programación de GPU acelerada por hardware", "Reinicia el equipo para aplicar"],
      shortcut="Juegos → Modo de juego (ON) → HAGS (ON)", result="Menos latencia, más FPS", mock="gpu"),
 dict(n="06", title="Eliminar bloatware y juegos basura", kick="Recupera espacio y RAM", desc="Candy Crush, TikTok y pruebas de antivirus que nunca pediste. Fuera de tu PC.",
      steps=["Configuración → Aplicaciones → Instaladas", "Ordena por Tamaño (mayor a menor)", "Desinstala juegos y apps preinstaladas", "Apps en 2.º plano: permiso en Nunca"],
      shortcut="Aplicaciones → Desinstalar bloatware", result="Más disco y más RAM libre", mock="bloat"),
 dict(n="07", title="Limpieza automática: Sensor de almacenamiento", kick="Windows limpia solo", desc="Actualizaciones viejas y temporales pueden pesar más de 20 GB. Deja que Windows los borre solo.",
      steps=["Configuración → Sistema → Almacenamiento", "Enciende: Sensor de almacenamiento", "Configúralo: limpieza semanal o mensual", "Archivos temporales → Quitar archivos"],
      shortcut="Almacenamiento → Sensor (Activar)", result="Gigas recuperados al instante", mock="storage"),
 dict(n="08", title="El atajo secreto si se congela la pantalla", kick="Te salvará la vida", desc="¿Pantalla en negro o juego congelado? No apagues la PC del botón. Reinicia el driver en caliente.",
      steps=["Presiona las 4 teclas a la vez", "La pantalla parpadea 1 segundo + pitido corto", "El controlador gráfico se reinicia solo", "Tus ventanas y programas NO se cierran"],
      shortcut="Windows + Ctrl + Shift + B", result="Driver reiniciado sin apagar la PC", mock="freeze"),
 dict(n="09", title="Navegar más rápido y privado con DoH", kick="DNS 1.1.1.1 cifrado", desc="Tu proveedor registra cada web que visitas. Cifra tus búsquedas DNS con Cloudflare 1.1.1.1.",
      steps=["Configuración → Red e Internet → tu conexión", "Asignación de servidor DNS → Editar", "Automático → Manual  →  activa IPv4", "DNS: 1.1.1.1  +  Solo cifrado (DoH)"],
      shortcut="Red → DNS Manual → 1.1.1.1 + DoH", result="Más veloz y nadie te espíe en tu red", mock="dns"),
 dict(n="10", title="Frenar la telemetría agresiva", kick="Privacidad real", desc="Evita que Microsoft registre cómo escribes, qué buscas y tus hábitos de uso.",
      steps=["Configuración → Privacidad y seguridad", "Diagnóstico y comentarios", "Desactiva: datos de diagnóstico opcionales", "Desactiva: escritura mejorada y experiencias"],
      shortcut="Privacidad → Diagnóstico → OFF", result="Menos rastreo, mismo sistema", mock="privacy"),
]

def draw_mock(d, kind, x, y, w, h):
    if kind == "perf":
        cy = mock_window(d, x, y, w, h, "Propiedades del sistema — Rendimiento")
        txt(d, (x+28, cy+28), "Ajustar para obtener el mejor rendimiento", font(24), DARKTXT)
        d.ellipse((x+w-90, cy+18, x+w-66, cy+42), fill=ACCENT)
        d.ellipse((x+w-84, cy+22, x+w-72, cy+38), fill=WHITE)
        items = [("Mostrar vistas en miniatura en lugar de iconos", True),
                 ("Suavizar bordes para las fuentes de pantalla", True),
                 ("Animar ventanas al minimizar / maximizar", False),
                 ("Desvanecer elementos de menú", False)]
        yy = cy + 70
        for label, on in items:
            checkbox(d, x+28, yy, on)
            txt(d, (x+68, yy+14), label, font(22, bold=False), DARKTXT, anchor="lm")
            yy += 52
        # graph
        txt(d, (x+28, yy+10), "CPU antes  87%  →  después  23%", font(22), (16,185,129))
        if h > 500:
            for i, v in enumerate([87, 70, 55, 40, 23]):
                bx = x+28+i*52
                d.rectangle((bx, yy+150-v, bx+36, yy+150), fill=RED if i<2 else GREEN)
    elif kind == "startup":
        cy = mock_window(d, x, y, w, h, "Administrador de tareas — Inicio")
        rows = [("Spotify", "Alto", False), ("Steam", "Alto", False), ("Discord", "Medio", False),
                ("Navegador", "Medio", False), ("Audio Intel", "—", True), ("Antivirus", "—", True)]
        yy = cy + 20
        txt(d, (x+28, yy), "Aplicación", font(20), (100,116,139)); txt(d, (x+w-260, yy), "Impacto", font(20), (100,116,139)); txt(d, (x+w-120, yy), "Estado", font(20), (100,116,139))
        yy += 36
        for name, imp, on in rows:
            d.line((x+20, yy, x+w-20, yy), fill=(226,232,240), width=2)
            txt(d, (x+28, yy+18), name, font(22, bold=False), DARKTXT, anchor="lm")
            txt(d, (x+w-260, yy+18), imp, font(22, bold=False), RED if imp=="Alto" else DARKTXT, anchor="lm")
            toggle(d, x+w-150, yy+4, on, w=60, h=30)
            yy += 44
    elif kind == "ads":
        cy = mock_window(d, x, y, w, h, "Configuración — Notificaciones")
        items = ["Mostrar la experiencia de bienvenida de Windows",
                 "Sugerir formas de aprovechar Windows",
                 "Obtener trucos y sugerencias al usar Windows"]
        yy = cy + 24
        for label in items:
            checkbox(d, x+28, yy, False)
            draw_wrapped(d, x+68, yy+2, label, font(22, bold=False), w-110, DARKTXT)
            yy += 78
        rr(d, (x+28, yy+6, x+w-28, yy+66), 12, fill=(254, 242, 242))
        txt(d, (x+w//2, yy+36), "✕  Publicidad desactivada", font(24), RED, anchor="mm")
    elif kind == "clip":
        cy = mock_window(d, x, y, w, h, "Historial del portapapeles  (Windows + V)")
        items = [("tucorreo@gmail.com", "Anclado"), ("https://youtube.com", ""), ("Texto copiado hace 2 min", ""), ("Imagen copiada", "")]
        yy = cy + 20
        for t, pin in items:
            rr(d, (x+24, yy, x+w-24, yy+58), 10, fill=(241,245,249))
            txt(d, (x+44, yy+29), t, font(22, bold=False), DARKTXT, anchor="lm")
            if pin: txt(d, (x+w-44, yy+29), pin, font(20), ACCENT, anchor="rm")
            yy += 70
        txt(d, (x+w//2, yy+8), "25 elementos guardados", font(22), (100,116,139), anchor="mm")
    elif kind == "gpu":
        cy = mock_window(d, x, y, w, h, "Juegos — Modo de juego y Gráficos")
        txt(d, (x+28, cy+30), "Modo de juego", font(26), DARKTXT); toggle(d, x+w-130, cy+12, True)
        txt(d, (x+28, cy+86), "GPU acelerada por hardware (HAGS)", font(24, bold=False), DARKTXT); toggle(d, x+w-130, cy+68, True)
        txt(d, (x+28, cy+140), "Latencia  42 ms  →  11 ms", font(24), GREEN)
        # fps bars (debajo del texto, sin solapar)
        for i, v in enumerate([60, 85, 110, 144, 180]):
            bx = x+28+i*90
            d.rectangle((bx, cy+360-v, bx+60, cy+360), fill=ACCENT)
            txt(d, (bx+30, cy+376), str(v), font(18, bold=False), DARKTXT, anchor="mm")
        txt(d, (x+28, cy+392), "FPS", font(20), (100,116,139))
    elif kind == "bloat":
        cy = mock_window(d, x, y, w, h, "Aplicaciones instaladas — por tamaño")
        rows = [("Candy Crush Saga", "1,2 GB"), ("TikTok", "890 MB"), ("Prueba antivirus", "640 MB"), ("Tu app favorita", "120 MB")]
        yy = cy + 20
        for name, size in rows:
            rr(d, (x+24, yy, x+w-24, yy+54), 10, fill=(241,245,249))
            txt(d, (x+44, yy+27), name, font(22, bold=False), DARKTXT, anchor="lm")
            txt(d, (x+w-190, yy+27), size, font(20, bold=False), (100,116,139), anchor="lm")
            rr(d, (x+w-150, yy+10, x+w-40, yy+44), 8, fill=RED)
            txt(d, (x+w-95, yy+27), "Desinstalar", font(18), WHITE, anchor="mm")
            yy += 66
        txt(d, (x+28, yy+6), "Apps en 2.º plano:  Nunca", font(22), ACCENT)
    elif kind == "storage":
        cy = mock_window(d, x, y, w, h, "Almacenamiento — Sensor")
        txt(d, (x+28, cy+30), "Sensor de almacenamiento", font(26), DARKTXT); toggle(d, x+w-130, cy+12, True)
        txt(d, (x+28, cy+86), "Borrar temporales automáticamente", font(22, bold=False), DARKTXT)
        txt(d, (x+28, cy+118), "Cada semana  •  Archivos temporales: 24,6 GB", font(22, bold=False), (100,116,139))
        rr(d, (x+28, cy+160, x+w-28, cy+230), 12, fill=(236,253,245))
        txt(d, (x+w//2, cy+195), "✓  24,6 GB listos para liberar", font(26), GREEN, anchor="mm")
        # disk bar
        d.rectangle((x+28, cy+260, x+w-28, cy+286), fill=(226,232,240))
        d.rectangle((x+28, cy+260, x+28+int((w-56)*0.62), cy+286), fill=AMBER)
        txt(d, (x+28, cy+300), "Disco: 62% usado  →  38% tras limpiar", font(22, bold=False), DARKTXT)
    elif kind == "freeze":
        # dark screen mock
        rr(d, (x, y, x+w, y+h), 18, fill=(2, 6, 23), outline=(100,150,200), width=2)
        txt(d, (x+w//2, y+60), "PANTALLA CONGELADA", font(30), RED, anchor="mm")
        txt(d, (x+w//2, y+100), "No apagues la PC del botón", font(24, bold=False), GRAY, anchor="mm")
        cy = y + 150
        keycap(d, x+w//2-330, cy, "Windows", 26)
        keycap(d, x+w//2-150, cy, "Ctrl", 26)
        keycap(d, x+w//2+30, cy, "Shift", 26)
        keycap(d, x+w//2+210, cy, "B", 30)
        txt(d, (x+w//2, cy+70), "Parpadeo 1 s  •  Pitido corto  •  Driver reiniciado", font(24), GREEN, anchor="mm")
        rr(d, (x+60, cy+120, x+w-60, cy+190), 12, fill=(19,30,51))
        txt(d, (x+w//2, cy+155), "✓  Tus ventanas siguen abiertas", font(26), WHITE, anchor="mm")
    elif kind == "dns":
        cy = mock_window(d, x, y, w, h, "Red e Internet — DNS")
        txt(d, (x+28, cy+28), "Asignación de servidor DNS:  Manual", font(24), DARKTXT)
        txt(d, (x+28, cy+76), "IPv4  ✓", font(24), GREEN)
        rr(d, (x+28, cy+110, x+w-28, cy+170), 10, fill=(241,245,249))
        txt(d, (x+44, cy+140), "DNS preferido:   1.1.1.1", font(28), DARKTXT, anchor="lm")
        txt(d, (x+28, cy+196), "Cifrado DNS (DoH):  Solo cifrado", font(24), DARKTXT)
        toggle(d, x+w-130, cy+178, True)
        rr(d, (x+28, cy+240, x+w-28, cy+300), 12, fill=(236,253,245))
        txt(d, (x+w//2, cy+270), "Rápido y privado", font(26), GREEN, anchor="mm")
    elif kind == "privacy":
        cy = mock_window(d, x, y, w, h, "Privacidad — Diagnóstico y comentarios")
        items = [("Enviar datos de diagnóstico opcionales", False),
                 ("Mejorar entradas manuscritas y escritura", False),
                 ("Experiencias personalizadas", False),
                 ("Datos de diagnóstico obligatorios", True)]
        yy = cy + 24
        for label, on in items:
            txt(d, (x+28, yy+14), label, font(22, bold=False), DARKTXT, anchor="lm")
            toggle(d, x+w-130, yy, on, w=60, h=30)
            yy += 56
        rr(d, (x+28, yy+10, x+w-28, yy+70), 12, fill=(236,253,245))
        txt(d, (x+w//2, yy+40), "✓  Solo lo obligatorio. Nada más.", font(24), GREEN, anchor="mm")

def trick_slide(t, idx):
    progress = (idx + 1) / 12
    img, d = base_slide(progress, f"TRUCO {t['n']} / 10")
    # left
    txt(d, (60, 130), t["n"], font(120), ACCENT)
    pill(d, 60, 270, t["kick"].upper(), font(22), ACCENT)
    y = draw_wrapped(d, 60, 330, t["title"], font(52), 820, WHITE, lh=1.1)
    y = draw_wrapped(d, 60, y+14, t["desc"], font(28, bold=False), 820, GRAY, lh=1.3)
    y += 18
    for i, s in enumerate(t["steps"], 1):
        d.ellipse((60, y, 60+38, y+38), fill=ACCENT)
        d.text((79, y+19), str(i), font=font(22), fill=WHITE, anchor="mm")
        y = draw_wrapped(d, 116, y+4, s, font(26, bold=False), 760, WHITE, lh=1.25) + 14
    # shortcut + result
    pill(d, 60, 900, t["shortcut"], font(24), (30, 41, 59))
    pill(d, 60, 950, "✓  " + t["result"], font(24), GREEN)
    # right mock
    draw_mock(d, t["mock"], 960, 130, 880, 760)
    img.save(os.path.join(OUT, f"{idx+1:02d}_truco{t['n']}.png"))
    print(f"slide truco {t['n']} ok")

# Hook
img, d = base_slide(1/12, "INTRODUCCIÓN")
txt(d, (W//2, 210), "10 TRUCOS DE WINDOWS", font(96), WHITE, anchor="mm")
txt(d, (W//2, 300), "que transformarán tu PC", font(64), ACCENT, anchor="mm")
txt(d, (W//2, 370), "Windows 10 y 11  •  Más rápido  |  Más privado  |  Más útil", font(32, bold=False), GRAY, anchor="mm")
# three pills centered
labels = ["Más rápido", "Más privado", "Más útil"]
cols = [ACCENT, GREEN, (124, 58, 237)]
total = sum(int(d.textlength(s, font=font(30)))+56 for s in labels) + 40
x = (W-total)//2
for s, c in zip(labels, cols):
    w, h = pill(d, x, 420, s, font(30), c)
    x += w + 20
# dashboard mock
draw_mock(d, "perf", 460, 520, 1000, 380)
txt(d, (W//2, 950), "El truco 8 te salvará la vida  •  El truco 4 casi nadie lo usa", font(30), AMBER, anchor="mm")
img.save(os.path.join(OUT, "00_hook.png")); print("hook ok")

for i, t in enumerate(tricks):
    trick_slide(t, i)

# Outro
img, d = base_slide(1.0, "CONCLUSIÓN")
txt(d, (W//2, 170), "¿Cuál truco no conocías?", font(72), WHITE, anchor="mm")
txt(d, (W//2, 250), "El atajo de pantalla congelada  o  el portapapeles con historial", font(34, bold=False), GRAY, anchor="mm")
# checklist left
rr(d, (120, 320, 920, 860), 20, fill=PANEL, outline=(40,60,100), width=2)
txt(d, (160, 360), "TU CHECKLIST — 10 CAMBIOS", font(28), ACCENT)
yy = 410
for t in tricks:
    checkbox(d, 160, yy, True, s=26)
    txt(d, (200, yy+13), f"{t['n']}  {t['title']}", font(24, bold=False), WHITE, anchor="lm")
    yy += 44
# right CTA
rr(d, (1000, 320, 1800, 860), 20, fill=PANEL, outline=(40,60,100), width=2)
txt(d, (1400, 380), "SI TE SIRVIÓ", font(28), GRAY, anchor="mm")
rr(d, (1150, 420, 1650, 500), 40, fill=ACCENT)
txt(d, (1400, 460), "LIKE", font(36), WHITE, anchor="mm")
rr(d, (1150, 530, 1650, 610), 40, fill=RED)
txt(d, (1400, 570), "SUSCRÍBETE", font(36), WHITE, anchor="mm")
txt(d, (1400, 660), "Próximo video:", font(26, bold=False), GRAY, anchor="mm")
txt(d, (1400, 700), "5 apps open-source", font(34), WHITE, anchor="mm")
txt(d, (1400, 745), "que necesitas en Windows", font(34), WHITE, anchor="mm")
txt(d, (W//2, 950), "Comenta cuál no conocías  •  ¡Nos vemos en el próximo video!", font(30), AMBER, anchor="mm")
img.save(os.path.join(OUT, "11_outro.png")); print("outro ok")

# Thumbnail 1280x720
TW, TH = 1280, 720
timg = Image.new("RGB", (TW, TH), BG)
td = ImageDraw.Draw(timg)
for gx in range(0, TW, 60):
    for gy in range(0, TH, 60):
        td.ellipse((gx+2, gy+2, gx+4, gy+4), fill=(30,45,75))
td.rectangle((0, 0, TW, 10), fill=ACCENT)
txt(td, (60, 90), "10 TRUCOS DE", font(84), WHITE)
txt(td, (60, 180), "WINDOWS", font(110), ACCENT)
txt(td, (60, 300), "que transformarán tu PC", font(44, bold=False), WHITE)
pill(td, 60, 380, "Más rápido", font(28), ACCENT)
pill(td, 330, 380, "Más privado", font(28), GREEN)
pill(td, 620, 380, "Más útil", font(28), (124,58,237))
txt(td, (60, 480), "El truco 8 te salvará la vida", font(36), AMBER)
# big 10 badge
td.ellipse((880, 80, 1220, 420), fill=ACCENT)
txt(td, (1050, 220), "10", font(170), WHITE, anchor="mm")
txt(td, (1050, 330), "TRUCOS", font(40), WHITE, anchor="mm")
txt(td, (60, 660), "Windows 10 y 11  •  Tutorial completo", font(26, bold=False), GRAY)
timg.save(os.path.join(os.path.dirname(__file__), "thumbnail_youtube.png"))
print("thumbnail ok")
print("DONE")
