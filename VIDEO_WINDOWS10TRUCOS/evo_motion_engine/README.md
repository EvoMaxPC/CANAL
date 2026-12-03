# EVO MOTION ENGINE
Sistema de producción audiovisual reutilizable de **EVO LABS PC** — «Tu laboratorio de PC».

## Arquitectura
```
EVO MOTION ENGINE/
├── brand.py          ✅ Paleta, Rajdhani, helpers (cover/vignette/glow/panel),
│                      intro de canal, chapter_badge (TRUCO NN/10 + ticks)
├── typography.py     ⏳ Títulos con máscara, subtítulos amarillo/cian, kinetic phrases
├── tech_graphics.py  ⏳ Paneles de diagnóstico, charts HONESTOS, comparaciones antes/después
├── tutorial.py       ⏳ Flechas, recuadros de selección, step indicators, composiciones de captura
├── transitions.py    ⏳ Barridos geométricos y máscaras animadas (secuencias PNG → FFmpeg)
└── audio.py          ⏳ Presets de mezcla, SFX de UI sincronizados, intensidades de música
```

## Principios
1. **Planos fijos** — sin Ken Burns; el movimiento lo aportan elementos independientes.
2. **Identidad** — negro base, amarillo marca, eléctrico/cian secundarios, blanco texto.
3. **Honestidad** — porcentajes solo con medición real; limitaciones siempre en pantalla.
4. **Funciones puras** — cada componente: `PIL.Image` de entrada/salida o generador de frames;
   nada depende de un video concreto.
5. **Integración** — se usa desde los `build_*_v4.py` con el mismo flujo FFmpeg de siempre.

## Reutilización en el próximo video
```python
import sys; sys.path.insert(0, "VIDEO_WINDOWS10TRUCOS")
from evo_motion_engine import brand

badge = brand.chapter_badge(trick=3)              # overlay PNG
frame = brand.logo_frame(t=1.5)                   # frame de intro
img   = brand.panel(img, (60, 900, 700, 1040))    # panel translúcido
```
1. Creás slides/frames con `brand.*` + `tutorial.*`.
2. Los exportás como PNG y los pega FFmpeg (`overlay` + `fade` de alpha) como en `build_video_v3.py`.
3. Audio: `audio.py` presets (voz −16 LUFS, music duck, SFX por evento).

## Fuentes
- `../fonts/Rajdhani-*.ttf` — SIL Open Font License (google/fonts).
- DejaVu (sistema) como fallback y para mono técnico.
