# Edición AAA Motion

Edición completa de `produccion/final/Modo_Juego_AAA_Motion.mp4`: 3840 × 2160, 30 fps, 7:04,93. La banda sonora y la narración proceden de `Modo_Juego_Motion_Premium.mp4`. Los subtítulos están incrustados; la versión editable en SRT es `produccion/final/Subtitulos_Motion_Premium.srt` (mismos tiempos) y `subtitulos.ass` contiene únicamente los subtítulos con sus efectos.

## Diseño

Fotogramas fijos: se animan las entradas de texto, trazos, contadores, barras y puntos sobre las conexiones, sin mover ni ampliar la cámara. Los diagramas representan la planificación, la memoria compartida, la captura, la selección de GPU y el protocolo A/B; son esquemas, no mediciones. Cada imagen de fondo se utiliza una sola vez en la edición. Los fondos generados son ilustraciones conceptuales, no imágenes reales del juego o del hardware.

Las comparaciones de CS2 se basan en fuentes externas. Los valores visuales corresponden a las mediciones originales; los contadores interpolan hasta llegar a ellos y las barras se representan a la misma escala dentro de cada comparación. No miden el efecto del Modo Juego. Las curvas de frametime son formas conceptuales, etiquetadas como tales. El ≈10 % del caso ASUS es un testimonio no verificado, no un benchmark controlado ni una prueba de causalidad.

Fuentes y metodología detalladas: `produccion/final/Guia_de_pruebas.md`.

## Capturas y derechos

Las dos capturas reales de Windows 11 se atribuyen en pantalla: The Windows Club (Modo Juego) y gHacks (preferencia gráfica). Son imágenes de terceros y su licencia o autorización para reutilizarlas no ha sido verificada. La atribución no sustituye el permiso; antes de una publicación comercial o en YouTube, obtener autorización o sustituirlas por capturas propias. Las imágenes conceptuales no son capturas de Windows. La tipografía Inter se distribuye bajo la licencia incluida en `produccion/motion/fonts/OFL.txt`.

## Reproducir

Requiere Python 3, Pillow, imageio-ffmpeg con FFmpeg que incluya libass y libx264, y los archivos versionados de `produccion/motion`, `produccion/renovacion/assets`, `produccion/ultra/assets` y `produccion/final`. Desde la raíz:

```sh
python produccion/aaa_motion/preparar.py
python produccion/aaa_motion/render.py
```

El render guarda intermedios regenerables en `produccion/aaa_motion/frames/` y `segments/`. Si se modifican gráficos o tiempos, borrar esos intermedios antes de volver a renderizar: los segmentos existentes se reutilizan para permitir reanudar. `--test` renderiza una muestra y `--frames` solo genera los elementos gráficos. El archivo final se monta con copia de la pista AAC original.
