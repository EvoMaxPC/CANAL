# CAMBIOS V4 — Lista de mejoras respecto a V3

> V4 = **misma narración/audio aprobados** + nueva capa visual, motion y pulido.
> Nada de V1/V2/V3 se borra ni se pisa hasta que V4 pase QC.

## 1. Motor reutilizable — `evo_motion_engine/`
| Módulo | Qué aporta (reutilizable en futuros videos) |
|---|---|
| `brand.py` | Paleta EVO, fuentes Rajdhani, fondo técnico, vignette, paneles, badge de capítulo, logo animado |
| `typography.py` | Títulos con revelado por máscara, kickers, frases kinetic |
| `tutorial.py` | Composición de pantalla (bezel + dims + resaltados + flechas + pill de paso), callouts, franja de límites |
| `transitions.py` | Cortos brief (bars/grid/diagonal/iris) de 6 frames |
| `tech_graphics.py` | Paneles métricos, antes/después, diagramas de flujo, checklist |
| `audio.py` | Sintetizadores UI (click/ok/tick), cadena de mezcla, planificador de SFX |

## 2. Estructura narrativa por truco (5 tiempos)
- **V3**: 4 subclips de duración igual.
- **V4**: `PROBLEMA → EXPLICACIÓN → DEMOSTRACIÓN → RESULTADO+LÍMITES`
  con los cortes **derivados del audio real** (marcador "Ajustes:" inicia la
  demostración; último "Listo" abre el resultado) — sincronía exacta voz→gráfica.

## 3. Motion graphics (sin Ken Burns, sin zoom de cámara)
- Planos fijos; el movimiento lo traen elementos independientes (badge,
  reveals, barridos, flechas, pills).
- **Badge de capítulo** `TRUCO NN/10` con ticks de progreso (entrada suave,
  esquina superior derecha).
- **Cortos de transición** de 0.2 s solo en cambios de truco (12 cortes,
  4 tipos rotativos) — nunca entre beats del mismo truco (corte duro seco).
- Títulos con revelado por máscara + subrayado animado (hook, kinetic).

## 4. Contenido honesto (auditoría V3 aplicada)
- Eliminado el "gráfico" con porcentajes inventados (`CPU 87%→23%`) →
  paneles **cualitativos** (ANTES/DESPUÉS ON·OFF, columnas de Impacto reales).
- Todo truco lleva **franja de límites** visible (p. ej. DoH: "la velocidad
  depende de tu DNS actual"; HAGS: "no inventa FPS").
- Lenguaje suavizado sin perder tono ("puede notarse", "depende del equipo").

## 5. Capturas reales como protagonistas
- 10 capturas reales de Windows 11 (Settings, Task Manager, Notificaciones,
  Portapapeles, HAGS, Apps instaladas, Storage Sense, DNS, Diagnóstico) con
  marco bezel, atenuación del exterior, pill de paso y caption de ruta.
- T8 (pantalla congelada): composición de teclas `Win+Ctrl+Shift+B` animada
  (no hay "captura" de un driver reiniciándose — se explica con teclas+beep).
- Nunca se falsifica la interfaz de Windows.

## 6. Audio
- **Narración y splits congelados**: cero regeneración de voz.
- SFX: misma síntesis V3 (whoosh por corte + boom por truco) re-ubicada en la
  línea RAW; música `v3/music.wav` con duck por sidechain (idéntico a V3).
- Cadena final: `loudnorm I=-14 / TP=-1.5` + alimiter (mismo perfil V3).

## 7. Subtítulos
- ASS con snap a pausas reales (mismo algoritmo V3) + SRT standalone
  `subtitulos_v4.srt` en **línea RAW** (sin drift de xfade: más preciso).
- Resaltado `{\kf}` palabra a palabra; amarillo de marca en SecondaryColour.

## 8. Miniatura
- `thumbnail_youtube_v4.png` rediseñada: foto de marca + "10 TRUCOS DE
  WINDOWS" + "QUE TRANSFORMARÁN TU PC" (cian) + franja amarilla lateral.

## 9. Transcripción de tiempos (línea RAW, sin xfade)
| # | Capítulo | t |
|---|---|---|
| 00 | Intro | 00:00 |
| 01 | Desactivar animaciones | 00:43 |
| 02 | Programas de inicio | 01:20 |
| 03 | Publicidad y sugerencias | 01:55 |
| 04 | Súper portapapeles | 02:47 |
| 05 | Modo de juego + HAGS | 03:31 |
| 06 | Eliminar bloatware | 04:18 |
| 07 | Limpieza automática | 05:03 |
| 08 | Pantalla congelada | 05:50 |
| 09 | DNS cifrado | 06:33 |
| 10 | Frenar telemetría | 07:25 |
| — | Cierre | 08:01 |

## 10. Preservación
- V3 publicado intacto: `10_TRUCOS_DE_WINDOWS_AAA_v3.mp4` (92.1 MB).
- V4 es un archivo nuevo; solo se crea `.bak-v4prev` si se re-renderiza V4.
- V1/V2 y todos los scripts originales siguen en su lugar.

## 11. Bumper Gemini (inicio + final)
- `gemini_generated_video_45a47ec7.mp4` (10.10 s) normalizado a 1920×1080/30fps
  con la misma curva loudnorm (I=-14) y colocado **al inicio** y **al final**.
- SRT re-timado +10.10 s (primer cue: 00:00:12.100) y capítulos de la
  descripción desplazados en consecuencia.
- Duración final: **8:56.00** · el V4 base sin bumper queda en el commit `317ae84`.

## 12. Reemplazo de capturas por imágenes del usuario (ronda 1 + 2)

- **13 imágenes** entregadas por el usuario (11 + 2 faltantes) integradas sin forzar
  las que chocaban con la narración:
  - `thumbnail_youtube_v4.png` ← "10 TRUCOS OCULTOS DE PC / CERO MITOS" (4.jpg).
  - Truco 01: demo ← *Opciones de rendimiento* (Sin título); foto de contexto del
    problema/resultados ← *Propiedades del sistema* (image-3).
  - Trucos 02/04/05/06/07: demos ← startup, portapapeles, modo de juego, apps
    instaladas, almacenamiento (2/4/5/10/7.webp).
  - Truco 08: foto de fondo (problema + teclas WIN+CTRL+SHIFT+B) ← escritorio (8.webp).
  - Truco 10: foto problema/resultados ← *Diagnósticos* superior (3.webp); demo ←
    *Enviar datos de diagnóstico necesarios* (image-2), acción exacta de la narración.
  - `6.webp` (Game Bar) y `9.webp` (Protección del sistema): sin slot compatible con
    la narración → guardados en `v4/shots/extra_6.png` / `extra_9.png`.
- Trucos 03 y 09 conservan sus capturas originales (ya coincidían con el audio).
- Proceso: slides reconstruidos, 25 segmentos re-renderizados, `build_video_v4` +
  `build_final_v4` + concat de bumper re-ejecutados. QC: 536.00 s (8:56),
  41,695,574 B, 17 fotogramas verificados (sheet `v4/qc_img_sheet.png`), RMS
  coherente en bumper/cuerpo/final, SRT primer cue 00:00:12,100.

## 13. Ilustraciones del usuario (Gemini) reemplazan slides generados

- **11 ilustraciones** del usuario integradas (mezcla elegida por él: estilo HUD
  limpio A para 01/02/03/04/06/08/09 + cierre; estilo grunge B para 05/07 +
  índice en el intro):
  - `t01_b2…t07_b2`, `t09_b2` = slides de EXPLICACIÓN de los trucos 01–07 y 09.
  - `t08_b3` = demostración WIN+CTRL+SHIFT+B (teclas ilustradas).
  - `hook_b3` = índice "DE A AJUSTES" (foto de marca).
  - `outro_b3` = cierre "¿QUÉ AJUSTE FUE EL TUYO? / SUSCRÍBETE".
- **No se tocaron** las capturas Windows (demos b3 de 01–07/09/10, fotos de
  b1/b4, trucos 03/08/10 donde ya coincidían) ni los beats sin ilustración
  (t08_b2, t10_b2, hook_b1/b2, outro_b1/b2).
- Proceso: recorte a 16:9, **franja de subtítulo embebido en negro** (el SRT
  real se quema encima) salvo en t03/t04 que no traían subtítulo; auditoría
  visual hoja `v4/qc_ill_video_sheet.png` (10/11) + verificación por píxeles
  del panel de t03 en el frame final (fix determinista).
- Builder: `ILL{}` + `_maybe_ill()` en `build_slides_v4.py` (override por beat).
- Rebuild: 11 slides + 11 segmentos → `build_video_v4` + `build_final_v4` +
  concat bumper. QC: 536.00 s (8:56), 43,708,612 B, 13 frames no-negros,
  RMS −17.4/−14.4 dB, SRT primer cue 00:00:12,100.
- Las 9 ilustraciones no usadas (variantes B sobrantes y capturas con
  barra de tareas/VLC) quedaron fuera por decisión del usuario.

## 14. Pulido completo (unificación HUD-A + franjas invisibles)

- **t05/t07 → capturas A limpias**: `l1wy0(3)` sin taskbar (corte en fila 1476)
  y `l1wy0(4)` sin chrome VLC (filas 0..57 y ≥1488; sin pillarbox — verificado
  por columnas). Subtítulo horneado eliminado por interpolación enmascarada;
  pie de página de t05 conservado y el de t07 redibujado. Las versiones B
  (`u2vm(2/3)`) quedan retiradas del mapeo `ILL`.
- **Franjas negras → relleno invisible**: en las 7 ilustraciones restantes
  (t01, t02, t06, t08demo, t09, outro3 + t05/t07 recién limpiadas) la banda del
  subtítulo se reconstruye con interpolación vertical entre filas vecinas
  (máscara de brillo >160, MaxFilter 15) en lugar de negro; residuo brillante
  ≤254 px. `t09` conserva su badge ELPC.
- **Índice vuelve al diseño de la intro**: `hook_b3` se regenera con
  `slide_hook(2)` (foto de marca + categorías), coherente con hook_b1/b2; la
  variante B (`u2vm(1)`) queda fuera del mapeo.
- **Beats huérfanos con lenguaje HUD-A**: nuevo `hud_decor()` en
  `build_slides_v4.py` — degradado púrpura, cuñas doradas (esquina superior
  derecha + inferior izquierda) y número fantasma — aplicado a `slide_explain`
  (t08_b2 con "08", t10_b2 con "10"), `slide_outro` (recaps) y `slide_hook`
  (intro).
- **Rebuild**: 17 slides regenerados (15 objetivo + t05_b1/t05_b4 ≤50KB
  reescritos con bytes idénticos); 25 segs borrados (15 cambiantes + 11 con
  cortes, con 43 en ambos) y rehechos con duraciones idénticas (513.84 s);
  `build_final_v4` → 515.80 s; bumper concat inicio+final → **536.00 s /
  43,249,542 B**.
- **QC**: 18 frames (bumper, costura, los 15 beats modificados, cierre)
  verificados visual y numéricamente — sin chrome OS, sin franjas negras,
  cortes reaplicados (flash 81.8 en 53.55 s, fade 2.2 en 491.55 s). SRT
  byte-idéntico (md5 `f8985eb471b785e0564430956fcb89d5`); RMS −16.5 dB media /
  0.0 dB pico. Hoja: `v4/qc_polish_sheet.png`.

## 15. Intro con efectos de retención (keywords grandes + flashes)

- **`build_intro_v4.py`**: re-renderiza SOLO los segs 0-2 (hook) con duraciones
  idénticas (14.08 / 13.67 / 13.67 s) — audio, SRT y bumpers intactos.
- **6 keywords grandes** sincronizadas con la narración real (`D.BLOCKS[0]` +
  cues del SRT), estilo placa INK + borde dorado + texto dorado 140-170 px, con
  entrada (fundido + subida), barrido de brillo y salida:
  - seg0: **NO PEDISTE** (local 4.10-6.55) y **CONSUMIR RECURSOS** (6.75-9.45)
  - seg1: **GAMER POTENTE** (0.55-3.05) y **TU PC VUELE** (9.90-12.40)
  - seg2: **TRUCO 8** (2.35-5.60) y **TRUCO 4** (8.50-11.35)
- **Flash dorado** al arrancar cada beat (seg0 sincronizado con el whoosh de
  SFX en RAW[0]=2.0; alphas 180→10 / 120→30).
- Reconstrucción: seg_av 0-2 → `build_final_v4` (515.80 s) → concat bumper →
  **536.00 s / 44,124,174 B**; SRT md5 idéntico (`f8985eb4…`); RMS −16.5 dB
  idéntico; capítulos/Descripción sin cambios (timeline idéntico).
- QC (11 frames): flashes detectados (media 119 / 60.6 / 58.2 vs ~21 base);
  keywords en sus bandas (gold 23-70k px vs **control en 0**); geometría sin
  solapes — placas en y682-857 (seg0), y117-289 (seg1), y600-744 (seg2),
  libres de título, frase cinética, botones y subtítulos. Hoja:
  `v4/qc_intro_sheet.png`.

## 16. Sin subtítulos quemados + keywords en todo el video

- **Subtítulos retirados del encode**: `build_final_v4.py` ya no aplica el
  filtro `subtitles=`. El archivo `subtitulos_v4.srt` se conserva intacto
  (md5 `f8985eb4…`) para cargarlo como subtítulos/captions en YouTube.
  ASS, SFX, música y bumpers intactos.
- **69 keywords grandes en 44 de 46 segmentos** (`build_intro_v4.py`
  ampliado a todo el video): placa INK + borde dorado + texto dorado
  auto-ajustado (108-170 px), entrada con fundido+subida, barrido de brillo
  y salida — todas tomadas del guión y cues reales (p. ej. WINDOWS + R,
  CTRL + SHIFT + ESC, SÚPER PORTAPAPELES, GPU ACELERADA, BLOATWARE,
  WIN + CTRL + SHIFT + B, DNS 1.1.1.1, TELEMETRÍA, 5 PROGRAMAS).
  Slots: tercio inferior (960,900) donde el subtítulo ya no está; resultados
  con franja (960,852); la intro conserva sus 6 keywords y flashes.
  Sin keywords: seg18 y seg38 (beats de 3 s sin frase punchy en su cue).
- **Rebuild total**: 46 segs rehechos + 11 cortes reaplicados → seg_av →
  `build_final_v4` (515.80 s) → concat bumper → **536.00 s / 40,713,025 B**.
- QC: 12 frames con keyword verificados (gold 34k-69k px) + 5 cues antiguos
  de subtítulo verificados SIN texto (blanco≈0, oro=0 en la zona) + frame
  visual "DNS 1.1.1.1" sin sub. RMS −16.5 dB idéntico; SRT md5 idéntico.
  Hoja: `v4/qc_nosub_sheet.png`.
