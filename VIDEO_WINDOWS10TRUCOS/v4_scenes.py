# -*- coding: utf-8 -*-
"""Escenas V4 — contenido por truco (5 tiempos adaptados): PROBLEMA → EXPLICACIÓN
→ DEMOSTRACIÓN → RESULTADO+LÍMITES. Textos cortos: la narración lleva el detalle.
Honestidad: sin porcentajes inventados; los `changes` son cualitativos.
"""

TRICKS = [
    dict(
        n=1, slug="t01", shot="t01_sysdm", photo="v4/shots/t01_prop.png",
        title="DESACTIVAR ANIMACIONES",
        sub="Menos efectos, más respuesta",
        problem=dict(
            head="Windows anima cada ventana",
            body="Transparencias, minimizados y bordes suaves consumen "
                 "procesador en equipos modestos.",
            callout="Costo visual en cada acción"),
        explain=dict(
            kind="before_after",
            title="Efectos visuales",
            rows=[("Animaciones de ventanas", "ON", "OFF"),
                  ("Transparencias", "ON", "OFF"),
                  ("Sombras de menú", "ON", "OFF")],
            body="Ajustar para obtener el mejor rendimiento desactiva "
                 "los efectos que no aportan trabajo real."),
        demo=dict(
            step=(1, "Rendimiento"),
            caption="sysdm.cpl › Opciones avanzadas › Rendimiento",
            hl=None, arrow=None),
        result=dict(
            changes=["Ventanas que aparecen al instante",
                     "Menos carga gráfica al cambiar de tarea",
                     "Interfaz más simple, sin brillos"],
            limits="Es comodidad, no FPS: el hardware no cambia.")),
    dict(
        n=2, slug="t02", shot="t02_startup", photo="bg_t02.jpg",
        title="APAGAR PROGRAMAS DE INICIO",
        sub="Arranca sin lastre",
        problem=dict(
            head="Apps que se cuelgan del arranque",
            body="Spotify, lanzadores y navegadores se abren solos y "
                 "alargan cada encendido.",
            callout="Se abren sin pedirlo"),
        explain=dict(
            kind="metric",
            title="Impacto de inicio",
            value="Según la columna Impacto",
            note="Alto / Medio / Bajo — lo decides tú",
            body="El Administrador de tareas ordena cada app por el "
                 "costo real de su arranque."),
        demo=dict(
            step=(1, "Aplicaciones de arranque"),
            caption="Ctrl+Shift+Esc › Más detalles › Inicio",
            hl=None, arrow=None),
        result=dict(
            changes=["Arranque más despejado",
                     "Menos programas en segundo plano",
                     "Tú decides quién arranca"],
            limits="No desactives audio, antivirus ni controladores.")),
    dict(
        n=3, slug="t03", shot="t03_notif", photo="bg_t03.jpg",
        title="MATAR PUBLICIDAD Y SUGERENCIAS",
        sub="Windows sin anuncios integrados",
        problem=dict(
            head="Anuncios disfrazados de sistema",
            body="Apps sugeridas en el menú inicio, la pantalla de "
                 "bloqueo y hasta en notificaciones.",
            callout="Parecen del sistema"),
        explain=dict(
            kind="checklist",
            title="Dónde aparecen",
            items=["Menú inicio", "Pantalla de bloqueo",
                   "Notificaciones y 'consejos'"],
            body="Tres interruptores en Notificaciones los apagan "
                 "por completo."),
        demo=dict(
            step=(2, "Notificaciones"),
            caption="Configuración › Sistema › Notificaciones",
            hl=None, arrow=None),
        result=dict(
            changes=["Sin 'apps recomendadas'",
                     "Sin trucos sugeridos",
                     "Menú inicio limpio"],
            limits="Las apps preinstaladas siguen ahí — ve al truco 6.")),
    dict(
        n=4, slug="t04", shot="t04_clip", photo="bg_t04.jpg",
        title="SÚPER PORTAPAPELES",
        sub="Historial con Windows + V",
        problem=dict(
            head="Un copiado cada vez",
            body="Copias, pegas, vuelves a copiar: perder textos y "
                 "enlaces a mitad de trabajo.",
            callout="¿Dónde quedó lo anterior?"),
        explain=dict(
            kind="flow",
            label="Flujo de trabajo",
            nodes=["COPIAR", "HISTORIAL", "PEGAR"],
            encrypt_at=None,
            body="Windows guarda tu historial: activa el historial "
                 "y recupera cualquier elemento con Win+V."),
        demo=dict(
            step=(1, "Historial activado"),
            caption="Ajustes › Sistema › Portapapeles › Historial",
            hl=None, arrow=None),
        result=dict(
            changes=["Historial con Win+V",
                     "Texto e imágenes a mano",
                     "Borrado cuando quieras"],
            limits="Solo funciona con el historial activado.")),
    dict(
        n=5, slug="t05", shot="t05_hags", photo="bg_t05.jpg",
        title="MODO DE JUEGO + HAGS",
        sub="Prioridad para tu partida",
        problem=dict(
            head="El juego compite por la GPU",
            body="Procesos en segundo plano y el escritorio pelean "
                 "por recursos durante la partida.",
            callout="Prioridad dividida"),
        explain=dict(
            kind="before_after",
            title="Windows en la partida",
            rows=[("Prioridad de CPU", "MIXTA", "JUEGO"),
                  ("Tareas de fondo", "COMPITEN", "PAUSADAS*"),
                  ("GPU programada por", "CPU", "GPU (HAGS)")],
            body="Modo de juego prioriza la partida; HAGS delega "
                 "trabajos gráficos a la GPU cuando la soporta."),
        demo=dict(
            step=(1, "HAGS activo"),
            caption="Configuración › Sistema › Pantalla › Gráficos",
            hl=None, arrow=None),
        result=dict(
            changes=["Menos interrupciones durante el juego",
                     "Menús con menos latencia percibida",
                     "HAGS reduce carga de la CPU en gráficos"],
            limits="No inventa FPS: la mejora depende de tu equipo.")),
    dict(
        n=6, slug="t06", shot="t06_apps", photo="bg_t06.jpg",
        title="ELIMINAR BLOATWARE",
        sub="Desinstala lo que no usas",
        problem=dict(
            head="Apps basura de fábrica",
            body="Juegos y utilidades preinstalados ocupan espacio "
                 "y ensucian el menú.",
            callout="Espacio y ruido"),
        explain=dict(
            kind="checklist",
            title="Antes de desinstalar",
            items=["Revisa el tamaño de cada app",
                   "No quites componentes de sistema",
                   "Desinstala desde la lista oficial"],
            body="Configuración › Apps › Apps instaladas ordena "
                 "todo por tamaño."),
        demo=dict(
            step=(1, "Apps instaladas"),
            caption="Configuración › Apps › Instaladas",
            hl=None, arrow=None),
        result=dict(
            changes=["Menos apps fantasma",
                     "Menú inicio ordenado",
                     "Espacio recuperado"],
            limits="No elimines apps del sistema ni controladores.")),
    dict(
        n=7, slug="t07", shot="t07_stor", photo="bg_t07.jpg",
        title="LIMPIEZA AUTOMÁTICA",
        sub="Sensor de almacenamiento",
        problem=dict(
            head="El disco se llena solo",
            body="Temporales, papelería y descargas viejas crecen "
                 "cada semana.",
            callout="Crecimiento silencioso"),
        explain=dict(
            kind="flow",
            label="Limpieza programada",
            nodes=["TEMPORALES", "SENSOR", "ESPACIO"],
            encrypt_at=None,
            body="El Sensor de almacenamiento borra temporales y "
                 "papelera en la frecuencia que elijas."),
        demo=dict(
            step=(1, "Sensor activo"),
            caption="Configuración › Sistema › Almacenamiento",
            hl=None, arrow=None),
        result=dict(
            changes=["Temporales fuera sin recordatorios",
                     "Papelera revisada periódicamente",
                     "Descargas con antigüedad controlada"],
            limits="Revisa qué borra antes de la primera limpieza.")),
    dict(
        n=8, slug="t08", shot=None, photo="v4/shots/t08_screen.png",
        title="PANTALLA CONGELADA",
        sub="Win + Ctrl + Shift + B",
        problem=dict(
            head="La pantalla deja de responder",
            body="Video congelado o negro tras un juego o un cambio "
                 "de driver.",
            callout="No apagues todavía"),
        explain=dict(
            kind="keys",
            title="Atajo de recuperación",
            keys=["WIN", "CTRL", "SHIFT", "B"],
            body="Windows reinicia el driver de gráficos al instante: "
                 "parpadeo, pitido corto y la imagen vuelve."),
        demo=dict(
            step=(2, "Mantén pulsado 1 s"),
            caption="Win + Ctrl + Shift + B — beep de confirmación",
            hl=None, arrow=None, keys=True),
        result=dict(
            changes=["Driver de vídeo reiniciado",
                     "Imagen recuperada sin reiniciar",
                     "Audio y sesión intactos"],
            limits="Si vuelve a congelarse, actualiza el driver.")),
    dict(
        n=9, slug="t09", shot="t09_dns", photo="bg_t09.jpg",
        title="NAVEGAR CON DNS CIFRADO",
        sub="1.1.1.1 · DNS sobre HTTPS",
        problem=dict(
            head="Tu DNS registra cada visita",
            body="El proveedor ve a qué dominios entras, incluso "
                 "con HTTPS en la web.",
            callout="Metadatos visibles"),
        explain=dict(
            kind="flow",
            label="Ruta cifrada",
            nodes=["TU PC", "DNS 1.1.1.1", "WEB"],
            encrypt_at=0,
            body="DNS over HTTPS cifra la consulta: solo tú y el "
                 "resolutor saben qué buscas."),
        demo=dict(
            step=(2, "DNS manual cifrado"),
            caption="Red e Internet › DNS › 1.1.1.1 · Solo cifrado",
            hl=None, arrow=None),
        result=dict(
            changes=["Consultas cifradas de extremo a extremo",
                     "Resolutor rápido (Cloudflare)",
                     "Menos metadatos para tu ISP"],
            limits="La velocidad depende de tu DNS actual.")),
    dict(
        n=10, slug="t10", shot="t10_opt", photo="v4/shots/t10_diag.png",
        title="FRENAR LA TELEMETRÍA",
        sub="Privacidad → Diagnóstico",
        problem=dict(
            head="Windows envía datos de uso",
            body="Escribes, buscas y hábitos viajan como datos "
                 "de diagnóstico opcionales.",
            callout="Envío constante"),
        explain=dict(
            kind="before_after",
            title="Diagnóstico",
            rows=[("Datos opcionales", "SÍ", "NO"),
                  ("Mejora de escritura", "SÍ", "NO"),
                  ("Experiencias", "SÍ", "NO")],
            body="Mantén solo lo obligatorio y corta el resto: "
                 "no rompe nada del sistema."),
        demo=dict(
            step=(1, "Datos opcionales en Off"),
            caption="Privacidad › Diagnóstico y comentarios",
            hl=None, arrow=None),
        result=dict(
            changes=["Solo datos obligatorios",
                     "Sin personalización de escritura",
                     "Sin experiencias sugeridas"],
            limits="Los datos básicos de seguridad siguen activos.")),
]

HOOK = dict(
    photo="bg_hook.jpg" if False else None,
    slides=[
        dict(beat="PROBLEMA", title="TU PC, A MÁXIMA",
             body="Windows viene configurado para lucirse, no para "
                  "rendir. Diez ajustes lo demuestran."),
        dict(beat="PROMESA", title="10 TRUCOS. CERO MITOS.",
             body="Solo cambios que puedes verificar en tu equipo — "
                  "con su límite explicado."),
        dict(beat="ÍNDICE", title="DE A AJUSTES",
             body="Rendimiento · Arranque · Privacidad · Juegos · "
                  "Almacenamiento · Recuperación"),
    ],
)

OUTRO = dict(
    slides=[
        dict(beat="RECAP", title="LO QUE YA CAMBIÓ",
             body="Animaciones fuera, inicio limpio, anuncios "
                  "callados, historial activo, disco ordenado."),
        dict(beat="RECAP 2", title="PRIVACIDAD Y JUEGOS",
             body="DNS cifrado, telemetría frenada, modo de juego "
                  "priorizado y pantalla siempre recuperable."),
        dict(beat="CIERRE", title="¿QUÉ AJUSTE FUE EL TUYO?",
             body="Comenta el truco que no conocías — y suscríbete: "
                  "el próximo video es de apps open-source."),
    ],
)


def by_slug(slug):
    for t in TRICKS:
        if t["slug"] == slug:
            return t
    raise KeyError(slug)
