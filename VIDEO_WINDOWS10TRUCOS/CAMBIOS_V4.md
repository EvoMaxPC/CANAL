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
