# Pre2Party — corrección de organización y selección de locales

## Qué se ha corregido

- **Group vuelve a tener dos columnas**, como pedía el usuario: una conversación ancha a la izquierda y recomendaciones de IA a la derecha. Ya no hay una tercera columna de miembros que haga todo muy estrecho.
- La caja **Message** queda integrada en el borde inferior de la conversación, sin un recuadro independiente. La conversación es más alta y tiene desplazamiento interno. La encuesta **Group poll** se ha movido a la columna derecha, encima de la IA. El selector **Demo member** sigue arriba del chat.
- **Map** mantiene filtros, un mapa grande y tres propuestas. Los botones anteriores de Marimo no funcionaron en el navegador del usuario. Se retiraron. Ahora **las tarjetas y el mapa comparten un único iframe Folium**, de modo que al pulsar en una tarjeta o **Show on map** se cambia en el navegador el marcador destacado, la línea de la previa al local, la posición del mapa y el nombre y distancia del lugar seleccionado.
- **No confundimos selección y voto.** Comparar un local en Map no cuenta como voto. Los votos siguen en la encuesta de Group.
- Siguen funcionando las consultas SQL, el cómputo de anfitrión, el chat temporal y las acciones de IA, sin introducir datos inventados de precios o afluencia.

## Instalación

1. Detén Marimo con `Ctrl + C`.
2. Copia el contenido del ZIP de solo cambios en la raíz del repositorio `pre2party`, **conservando `.git` y `.env`**.
3. Abre el proyecto en VS Code y ejecuta `uv run marimo run pre2party.py` (o `uv sync --locked` primero si cambió tu entorno).
4. Abre **Map**, selecciona `pub` y `2 km`, y pulsa **Update map**. Desplázate a las tarjetas del mismo panel del mapa. Pulsa **Show on map** en **Hub Pub** y luego en **Good Life**. Deben cambiar los marcadores 2 y 3, la línea y el nombre del local en el cuadro de la derecha del mapa.
5. Entra en **Group**. Solo debe haber **dos columnas**: conversacion y formulario a la izquierda, encuesta e IA a la derecha. Envía un mensaje desde la caja justo debajo de los mensajes, vota y usa la IA si ya tienes `.env` configurado.

## Verificación realizada

- Comprobación de sintaxis y dependencias entre celdas de Marimo.
- `checks/test_map_and_ai_layout.py`: genera el mapa Folium con **tres tarjetas reales**, comprueba HTML seguro y selección JavaScript.
- `checks/check_chat_layout.py`: estructura y funciones del chat con IA a la derecha.
- Chromium sin cargar el mapa remoto: clics en las tarjetas 2 y 3 cambiaron el nombre y la selección; una prueba con objetos Leaflet simulados verificó cambios de iconos, ruta y encuadre.

**Limitación:** el navegador de pruebas no podía cargar el JavaScript de Leaflet desde la red. Por tanto, aún hay que verificar el mapa visual real y el funcionamiento completo de Marimo en tu ordenador. El acceso a OpenRouter y la extracción/recomendación de IA ya habían sido probados por el estudiante en una versión anterior; esas llamadas no se han repetido.

Commit sugerido para esta mejora: `style: move group poll beside AI and integrate chat composer`.
