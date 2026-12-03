# AUDITORÍA V4 — «10 TRUCOS DE WINDOWS» · EVO LABS PC
_Fase 1 completada · 2026-12-03_

## 1. ESTADO DEL PROYECTO

| Elemento | Estado | Detalle |
|---|---|---|
| Render base (avanzado) | ✅ COMPLETO | `10_TRUCOS_DE_WINDOWS_AAA_v3.mp4` — 8:35.93, 92.1 MB, H.264 High 1080p30, AAC 131 kb/s, mean −16.6 dB / max −0.7 dB |
| Ensamblado avanzado previo | ✅ Terminó correctamente | `final-avanzado-517191c7` → "DONE FINAL V3" (no asumido: verificado por proceso + specs) |
| Cortes de audio T1/T2, T9/T10 | ✅ Corregidos | `_split1=36.39`, `_split9=51.86` (estructura acústica + duración ponderada TTS). El V3 anterior tenía T2 empezando con la cola de T1 |
| Subtítulos | ✅ Anclados a pausas reales | ASS 1172 diálogos + SRT 243 cues; A/B en segmentos estables: 88.6% → 89.7% cues con voz activa |
| Audio de intro | ✅ Hueco cerrado | RMS 0.8–1.4 s: 0.015 → 0.052–0.065; fade de música + boost + whoosh de entrada |
| Timeline nuevo | ⚠️ Descriptión desfasada | t02 01:19 (dicho 01:17), t07 05:02 (dicho 05:01), t10 07:24 (dicho 07:23) |
| Git | ⚠️ Sin commit del estado avanzado + sin .gitignore | rama `arena/deafff68-canal`; push POSTERGADO hasta QC de V4 (conservar V3 publicado) |
| Números en gráficos | ❌ Inválidos | "CPU 87%→23%" (t01) y chart FPS 60→180 (t05) son inventados — sin medición real |
| Afirmaciones de narración | ⚠️ Mayores sanas, 2 a matizar | "páginas carguen más rápido" (DoH) y "veloz" — dependen del DNS previo; sin re-narrar: se corrigen con paneles de LIMITACIONES en pantalla |
| Ken Burns | ✅ Eliminado | Planos fijos verificados (diff de frames = 0) — NO restaurar |
| Fuentes | ⚠️ Solo DejaVu | Descargado `v4/fonts/Rajdhani-{Bold,SemiBold,Medium}.ttf` (google/fonts, OFL) para títulos técnicos |
| Screenshots reales Win11 | ❌ No hay | V1–V3 usan mocks Pillow; V4 debe incorporar capturas reales (búsqueda de imágenes) para las demos |

## 2. DIAGNÓSTICO BREVE
1. **El audio y el timing están sanos** (voz, cortes, subs, SFX, mix) — se reutilizan tal cual.
2. **La capa visual es "slides con efectos"**, no lenguaje cinematográfico: sin estructura problema→explicación→demo→resultado, sin indicadores de paso, sin sistema de títulos propio.
3. **Identidad incompleta**: la intro usa la marca, pero el resto del video es cian genérico; faltan separadores, progreso, badge de truco, filosofía de marca.
4. **Honestidad técnica**: dos gráficos con cifras inventadas; faltan limitaciones explícitas por truco.
5. **Sin sistema reutilizable**: todo acoplado en scripts V3.

## 3. PLAN DE INTERVENCIÓN
- **FASE 2 (Dirección)**: lenguaje visual EVO (negro/amarillo/electrico/cian, Rajdhani), estructura de 5 tiempos por truco (Problema → Explicación → Demo real → Resultado+Limitaciones → Transición), ritmo alternando narración/motion/captura.
- **FASE 3 (Desarrollo)**: `evo_motion_engine/` — Brand System, Typography, Technical Graphics, Tutorial System (highlights/flechas/step indicators), Transitions (barridos geométricos por máscara), Audio System (presets). Componentes = funciones PIL→frames/FFmpeg, integrados al flujo existente (sin arquitectura paralela).
- **FASE 4 (Rediseño)**: slides V4 por truco con los 5 tiempos; capturas reales de Windows 11 para demos (encuadre + oscurecido + resaltado); paneles honestos (sin % inventados); gráficos cualitativos antes/después; badge TRUCO NN/10 + barra de progreso; transiciones por continuidad (máscaras geométricas) en cortes clave.
- **FASE 5 (Post)**: mezcla con variación de intensidad, SFX de UI en pasos de demo (sincronizados), subs amarillo/cian con anclaje por pausas (ya en el pipeline), render 2 pasadas a `10_TRUCOS_DE_WINDOWS_EVOLABS_v4.mp4` (sin tocar el V3).
- **FASE 6 (QC)**: muestreo distribuido + reproducción de críticos con audio; checklist video/audio/subs/visual.
- **FASE 7 (Entrega)**: MP4, miniatura, SRT, descripción+capítulos, este informe, lista de cambios, engine + README de reutilización.

## 4. REGLAS FIJAS
- NO restaurar Ken Burns. NO sobrescribir V3. NO push hasta pasar QC de V4.
- Sin benchmarks/porcentajes inventados; limitaciones en pantalla; porcentajes solo con medición real.
- Efectos solo en momentos con motivo conceptual; respetar pausas naturales.
