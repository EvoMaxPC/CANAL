# Cómo comprobar si una optimización ayuda en tu PC

Este procedimiento compara ajustes sin dar por hecho que un consejo de YouTube funcione en todos los equipos. El Modo Juego y la preferencia gráfica «Alto rendimiento» son ajustes diferentes.

## 1. Preparación

- Elegí el benchmark interno de un juego o una ruta corta y reproducible. Conservá resolución, calidad, modo de pantalla, límite de FPS, versión del juego y controladores.
- Mantené la misma alimentación, aplicaciones, captura y overlays. Evitá programas innecesarios y no agregues una segunda herramienta de monitoreo solo en algunas pasadas.
- Calentá el equipo hasta una temperatura habitual y dejá terminar la compilación inicial de shaders. Anotá el juego, hardware, versión de Windows, driver, estado de los ajustes y condiciones.

## 2. Captura

1. Descargá [Intel PresentMon desde su sitio oficial](https://game.intel.com/us/intel-presentmon/) o usá el benchmark interno del juego si ofrece estas métricas. La compatibilidad y los nombres de los controles dependen de la versión y del juego.
2. Abrí el juego y seleccioná su proceso en PresentMon. Empezá una captura, recorré la misma escena y detené la captura al terminar. Conservá los archivos de cada pasada y su resumen. Evitá capturar menús o cargas, salvo que formen parte de la prueba.
3. Compará FPS promedio, 1 % bajo y tiempos de fotograma. El promedio resume el rendimiento general; el 1 % bajo ayuda a ver los cuadros más lentos; los picos altos de frametime pueden coincidir con tirones. Usá la misma herramienta y definición de métrica en todas las pasadas.


### Alternativa: MSI Afterburner + RivaTuner Statistics Server (RTSS)

1. Descargá [MSI Afterburner desde MSI](https://www.msi.com/Landing/afterburner/graphics-cards) e instalá también RTSS. Usá fuentes oficiales y evitá instaladores de sitios desconocidos. No es necesario modificar frecuencias, voltajes ni controles de overclock para medir.
2. En **Ajustes → Monitorización**, activá **Framerate** y **Frametime**. Si aparecen, agregá **Framerate Avg** y **Framerate 1% Low**. Para cada métrica que quieras ver, elegí **Mostrar en información en pantalla** y aplicá. Los nombres y la disponibilidad dependen de la versión y el equipo.
3. En **Benchmark**, asigná atajos distintos para iniciar y detener el registro. Cerrá la ventana de ajustes; con el juego en marcha, iniciá la medición, recorré la misma escena y detenela al terminar. Durante el benchmark, el promedio y el 1 % bajo pueden aparecer en la superposición si están habilitados. Anotá los valores de cada pasada. Si necesitás un registro detallado por fotograma y análisis posterior, PresentMon es una opción; el OSD por sí solo no sustituye ese registro.
4. Alterná las pasadas manteniendo la misma herramienta y superposición: también pueden consumir recursos. Algunas superposiciones o métricas no funcionan con todos los juegos, API o sistemas antitrampas. El cálculo de «1 % bajo» puede diferir entre herramientas: compará siempre la misma métrica con la misma herramienta.

## 3. Comparación de ajustes

Para una comparación básica del Modo Juego, alterná activado/desactivado/activado/desactivado. Hacé varias pasadas de igual duración, anotá la variación y repetí si los resultados se superponen.

Si querés separar el efecto del Modo Juego y de la preferencia gráfica, probá las cuatro combinaciones, sin cambiar otras variables:

| Modo Juego | Preferencia gráfica del juego |
|---|---|
| Desactivado | Dejar que Windows decida |
| Activado | Dejar que Windows decida |
| Desactivado | Alto rendimiento |
| Activado | Alto rendimiento |

Repetí y alterná el orden de las combinaciones; reiniciá el juego tras cambiar la preferencia gráfica. En Windows 11: **Configuración → Sistema → Pantalla → Gráficos → elegir juego → Opciones**. Los nombres y rutas pueden variar según versión. La opción «Alto rendimiento» selecciona una preferencia de GPU cuando hay más de una: si solo hay una GPU integrada, ambas opciones pueden apuntar a la misma. No implica un aumento automático de potencia ni es un plan de energía.

Si calculás un cambio porcentual, indicá claramente qué comparación usaste: `(FPS nuevo − FPS de referencia) / FPS de referencia × 100`. No concluyas que un ajuste funciona si la diferencia es similar a la variación entre pasadas. Una asociación reproducible no identifica necesariamente el mecanismo causal.

## Caso reportado para este video

El usuario informó aproximadamente **10 % más de FPS** en una ASUS PN64 con Intel Core i3-1220P, 16 GB de RAM, gráficos integrados Intel UHD y SSD de 480 GB, al mantener el Modo Juego desactivado y no usar la preferencia gráfica «Alto rendimiento». No se proporcionaron los datos crudos ni detalles del juego; por lo tanto, el resultado no fue verificado independientemente y no permite atribuir la diferencia a un ajuste concreto ni generalizarla.

## Fuentes

- [ASUS: especificaciones del ExpertCenter PN64](https://www.asus.com/displays-desktops/mini-pcs/pn-series/asus-expertcenter-pn64/techspec/).
- [Intel PresentMon: funciones y descarga](https://game.intel.com/us/intel-presentmon/).
- [PresentMon: documentación de la aplicación de captura](https://github.com/GameTechDev/PresentMon/blob/main/README-CaptureApplication.md).
- [Microsoft: optimizaciones y preferencias gráficas en Windows 11](https://support.microsoft.com/en-us/windows/hardware/display-graphics/optimizations-for-windowed-games-in-windows-11).
- [Xbox Support: Modo Juego](https://support.xbox.com/en-US/help/games-apps/game-setup-and-play/use-game-mode-gaming-on-pc).

- [MSI: guía oficial de monitorización, OSD y Benchmark](https://www.msi.com/blog/msi-afterburner-on-screen-display).
- [CapFrameX: interpretación de métricas y diferencias de cálculo](https://www.capframex.com/blog/post/Explanation%20of%20different%20performance%20metrics).

## Nota audiovisual

Los gráficos y paneles de rendimiento que aparecen en las ilustraciones son conceptuales y no representan resultados medidos. Algunas referencias adjuntas fueron adaptadas para retirar números no verificados, corregir textos y conservar la advertencia del caso ASUS. La sección de MSI Afterburner muestra esquemas, no capturas reales del programa. Los subtítulos del segmento inicial son estimados; las secciones añadidas tienen alineación automática y pueden necesitar ajustes finos.

## Comparación externa de FPS en Counter-Strike 2

En la versión con imagen estable se incluye un ejemplo de la [comparación de resoluciones publicada por 9Erza](https://github.com/9Erza/CS2-Optimization-Guide#-section-5-resolutions-comparison), no una prueba del Modo Juego. Según el autor, fueron tres pasadas en un mapa de benchmark de CS2 con CapFrameX, durante abril de 2026, en una PC con Ryzen 7 7800X3D, Radeon RX 9070 XT y 32 GB de RAM. Informó **900,1 FPS promedio a 1280 × 960** y **740,5 FPS promedio a 1920 × 1080**. Los resultados son específicos de ese equipo, escena y configuración; un mapa de benchmark no representa necesariamente una partida competitiva. No se verificaron independientemente ni predicen los FPS de una PC de bajos recursos. La escena de juego del video es una ilustración generada, no una captura de CS2.

## Ejemplo externo de GPU integrada y referencias visuales de la versión Ultra

La comparación de GPU integrada proviene de [Notebookcheck, Counter-Strike 2: benchmarks de portátiles y escritorio](https://www.notebookcheck.net/Counter-Strike-2-in-review-laptop-and-desktop-benchmarks.767018.0.html). En su prueba de 2023, en un ASUS TUF Gaming Advantage A16 con Ryzen 9 7940HS, Radeon 780M integrada y 2 × 8 GB DDR5, registraron **102,4 FPS promedio a 1080p en bajo** y **67,4 FPS a 1080p en medio**. La prueba fue un recorrido manual de aproximadamente 15 segundos en Ancient con bots y una granada de humo, medido con CapFrameX. No mide Modo Juego; tampoco se trata del PN64 ni es directamente comparable con la prueba de resolución de 9Erza. El hardware, la escena y la versión del juego afectan el resultado.

La versión Ultra incluye recortes de capturas de Windows 11 publicadas por [TheWindowsClub: Gaming Settings](https://www.thewindowsclub.com/windows-11-gaming-settings) y [gHacks: Graphics Preferences](https://www.ghacks.net/2021/10/29/how-to-assign-graphics-performance-preferences-to-windows-11-programs/). Son capturas auténticas de terceros, en inglés, con interfaces que pueden variar según la versión. Se incluyen para ilustrar los controles y se acredita su procedencia; **la atribución no sustituye una licencia o autorización**. Antes de publicar comercialmente, verificá los derechos de reutilización o reemplazalas por capturas tomadas por vos. Las demás imágenes de hardware y juegos son ilustraciones generadas; las gráficas conceptuales no son mediciones.

La composición y tipografía se diseñaron en lienzo 3840 × 2160, con material de origen de menor resolución escalado; no todas las imágenes de origen son nativas 4K. Las tarjetas y los gráficos se revelan progresivamente y la cámara permanece fija. Los subtítulos previos son estimados, y los del nuevo ejemplo se alinearon con reconocimiento automático y revisión textual; conviene revisarlos al publicar.

## Edición tipográfica y subtítulos animados

La versión `Modo_Juego_Tipografia.mp4` renueva la jerarquía de títulos y textos con la familia [Barlow, de Jeremy Tribby](https://github.com/google/fonts/tree/main/ofl/barlow), distribuida bajo la SIL Open Font License. Los subtítulos incrustados tienen una entrada y salida gradual, una leve animación de escala y resaltado de términos importantes; no se trata de karaoke ni pretende señalar la palabra exacta que se pronuncia en cada instante. El encuadre permanece fijo.

El archivo SRT adjunto permite editar o activar subtítulos sin efectos; el ASS conserva el estilo y las animaciones en reproductores compatibles. Para reproducir su diseño, instalá `Fuente_Barlow/Barlow-Bold.ttf` (su licencia está en esa carpeta). Los tiempos se ajustaron mediante reconocimiento automático de voz y revisiones puntuales; pueden necesitar ajustes finos antes de publicar. El video ya tiene los subtítulos con efectos incrustados.

## Edición Motion Premium

`Modo_Juego_Motion_Premium.mp4` aplica una composición negra, violeta y cyan con Inter, subtítulos animados, rótulos progresivos, contadores y diagramas. El encuadre permanece fijo: se animan los elementos gráficos, no la cámara. Los iconos circulares con iniciales son representaciones genéricas, no logotipos oficiales. Los valores intermedios durante los contadores son interpolaciones visuales, no mediciones. Las curvas de frametime son conceptuales y están señaladas como tales.

Los subtítulos mantienen la alineación automática y los ajustes puntuales de la edición tipográfica; pueden requerir una revisión final manual. El MP4 contiene subtítulos incrustados; también se entregan SRT sin efectos y ASS con efectos. Para el ASS independiente, instalá `Fuente_Inter/Inter-Bold.ttf`: la familia [Inter](https://github.com/google/fonts/tree/main/ofl/inter) se distribuye bajo la SIL Open Font License incluida. Los efectos sonoros nuevos fueron sintetizados para esta edición y se mezclan discretamente bajo la voz. La música y narración provienen de la edición anterior.

Persisten las condiciones de las capturas reales de terceros: TheWindowsClub y gHacks están atribuidos, pero la atribución no sustituye la autorización de reutilización. Para publicación comercial, verificá sus derechos o usá capturas propias.
