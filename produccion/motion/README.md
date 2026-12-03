# Edición Motion Premium

La edición corresponde a la narración y al audio de `produccion/final/Modo_Juego_Tipografia.mp4`. `escenas.py` contiene los puntos de entrada y textos; `preparar.py` crea los subtítulos ASS, contadores, gráficos vectoriales y efectos sonoros; `render.py` compone cada escena y ensambla el MP4 4K/30 fps. El encuadre es fijo; los elementos gráficos son los que se animan.

## Reproducción

Requisitos: Python 3, Pillow, NumPy, imageio-ffmpeg y un FFmpeg de imageio con libx264 y libass. Desde la raíz del repositorio:

```sh
python produccion/motion/preparar.py
python produccion/motion/render.py
```

Las carpetas `frames` y `segments`, el WAV de efectos y el ASS intermedio son temporales y no se versionan. Hay que disponer del archivo anterior en `produccion/final/Modo_Juego_Tipografia.mp4` y del SRT `Subtitulos_Tipografia.srt`. La salida es `produccion/final/Modo_Juego_Motion_Premium.mp4`.

## Fuentes y derechos

- La familia Inter se distribuye bajo la SIL Open Font License, incluida en `fonts/OFL.txt`.
- Las imágenes de `produccion/ultra/assets` y `produccion/renovacion/assets` son ilustraciones conceptuales generadas; no son capturas de juegos o de equipos reales. Cada imagen de fondo se usa solo en una escena del video.
- `capturas/modo_juego_windows11.png`: TheWindowsClub, <https://www.thewindowsclub.com/windows-11-gaming-settings>.
- `capturas/graficos_windows11.png`: gHacks, <https://www.ghacks.net/2021/10/29/how-to-assign-graphics-performance-preferences-to-windows-11-programs/>.
- Son capturas de terceros; la atribución no concede derechos de reutilización. Verificar licencias o sustituirlas por capturas propias antes de publicar comercialmente.
- El contexto y las fuentes de las cifras están en `produccion/final/Guia_de_pruebas.md`. Los contadores son interpolaciones animadas, no datos intermedios medidos. Los gráficos de frametime son conceptuales.
