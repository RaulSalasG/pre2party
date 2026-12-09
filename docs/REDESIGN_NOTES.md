# Pre2Party — rediseño visual (9 de diciembre de 2026)

## Qué cambia

- La aplicación ahora usa el ancho completo de Marimo y una interfaz oscura con acentos morados.
- **Map** es una pestaña independiente: filtros, radio de búsqueda visible en el mapa, ficha de la previa y tres opciones para comparar.
- **Group** es otra pestaña independiente: **el mapa y los locales quedan a la izquierda; el chat, las votaciones y la IA aparecen a la derecha**. Al volver a Map no permanece visible el panel de chat.
- El mapa usa mosaicos oscuros de CartoDB y sigue mostrando datos reales de OpenStreetMap.
- Los recuadros de los locales tienen fondos decorativos de CSS, no fotografías supuestamente reales de los establecimientos.
- Se mantienen las comprobaciones de SQL, las votaciones por miembro y la IA probada en la versión anterior.

## Cómo comprobarlo en tu ordenador

1. Detén Marimo (`Ctrl+C`) y vuelve a ejecutar `uv run marimo run pre2party.py`.
2. En **Map**, selecciona `pub` y `2 km` y pulsa **Update map**. Verifica que aparecen locales y el círculo del radio.
3. Selecciona una de las opciones en **Show on map**; comprueba que cambian el pin y la ficha de la previa.
4. Entra en **Group**: debe verse la vista del mapa **a la izquierda** y el panel **Group chat** **a la derecha**.
5. Escribe un mensaje con **Send** y prueba otro **Demo member**. Vota y comprueba el gráfico horizontal.
6. Despliega **Open AI assistant**. Envía `We want a pub within 2 km`, pulsa **Ask AI about my last message**, comprueba los valores, usa **Apply reviewed filters** y luego **Suggest a place**.
7. Abre **Project details & SQL checks** para mostrar la consulta JOIN y la comprobación independiente de votos.

Si el navegador sigue mostrando la versión antigua, detén Marimo, cierra la pestaña antigua y ejecuta de nuevo `uv run marimo run pre2party.py`.

## Alcance de las pruebas

`python checks/check_ui.py` valida 25 casos de HTML (incluida la seguridad al mostrar mensajes y los resultados con cero votos). `python checks/check_redesign.py` valida 26 condiciones de estructura, estilos, mapa y entradas de Marimo. Se inspeccionó una **vista previa HTML** con Chromium, pero **no se ha podido ejecutar aquí el servidor Marimo completo con Python 3.14**; la comprobación visual final debe hacerse en el ordenador del estudiante. No se ha realizado un despliegue nuevo en Render y el chat sigue siendo una demostración de una sola sesión.

Commit sugerido: `style: redesign dashboard and group sidebar`.
