# Cómo explicar Pre2Party

Pre2Party es un notebook de Marimo que se abre como aplicación. Ayuda a decidir quién organiza el pre y a qué local ir después. Map reúne filtros, mapa y locales. Group reúne mensajes, votación, IA a petición y el campo para escribir.

## El recorrido de los datos

1. Python descarga locales reales de OpenStreetMap. La base tiene siete tablas: users, groups, group_members, venues, plans, votes y messages. Los amigos y puntos de reunión son ficticios. Los mensajes empiezan vacíos y los escribe quien usa la demostración.
2. El usuario elige grupo, asistentes, anfitriones, tipo de local y distancia. SQL recupera los datos. Los valores elegidos se pasan con `?`, separados del texto SQL.
3. Python elige al anfitrión con menor distancia media desde los asistentes. Propone hasta tres locales cercanos. El JOIN añade nombres y coordenadas para las tarjetas y el mapa.
4. En Group, el usuario elige Demo member y escribe un mensaje con Send. Solo si lo solicita, la IA interpreta su último mensaje. El código valida los valores antes de aplicarlos como filtros.
5. El usuario vota. SQL cuenta los votos para el gráfico y otro bucle de Python comprueba que el total coincide.

## Cómo explicar el JOIN

plans guarda los IDs del local y anfitrión. Los detalles están en venues y users. El JOIN los reúne sin copiar todos los nombres y coordenadas en cada plan.

Las relaciones son `plans.venue_id = venues.venue_id` y `plans.host_id = users.user_id`. Las claves primarias permiten una coincidencia por ID. Se cuentan las filas antes y después para comprobar que no se pierdan ni dupliquen planes.

Otro JOIN relaciona messages con users para mostrar el nombre del autor. Mostrar los últimos 50 mensajes limita la pantalla; no borra los anteriores. En el vídeo, explica el JOIN principal y enseña sus números reales en Project details & SQL checks.

## Cómo explicar la IA

Como Alex, envía `a pub within 2 km` y pulsa Ask AI about my last message. La IA recibe únicamente el último mensaje de ese perfil, no toda la conversación. Debería devolver pub y 2 en JSON, que Python convierte en un diccionario. Se comprueban categorías, tipos y rango de distancia. Tras revisarlo, pulsa Apply reviewed filters.

Suggest a place envía las propuestas y la petición aplicada. La respuesta debe indicar un ID existente y un motivo permitido; las afirmaciones sobre distancias se comprueban. Busca esa opción en Map con Show on map.

La IA interpreta lenguaje; SQL busca datos y Python calcula distancias. No se envían coordenadas. Send no llama a la IA automáticamente. Sin clave siguen funcionando mensajes, filtros y votos. Para defender esta parte, muestra una respuesta real y explica cómo se valida.

## Cómo explicar mensajes y votos

Demo member elige qué persona ficticia escribe y vota; no es un inicio de sesión. Los mensajes pertenecen al grupo y a esta sesión. No llegan a usuarios en otros dispositivos.

Cada persona tiene un voto por grupo. Una nueva elección reemplaza la anterior. Cambiar los planes borra los votos antiguos y mantiene los mensajes.

SQL cuenta con GROUP BY plan_id. Python asocia el total con cada opción y muestra cero si no tiene votos. La comprobación independiente vuelve a contar las filas originales. Si dos personas votan una opción, ambos métodos deberían dar 2. Enseña lo que aparezca realmente en tu sesión.

## Qué aparece en el material y qué añadimos

- town-bills-app.py muestra desplegable, SQL con parámetros, tabla y gráfico. El archivo compartido no contiene un JOIN.
- El notebook 09 muestra OpenRouter, JSON, validación y pruebas con entradas conocidas.
- El notebook 08 muestra claves, restricciones, cambios de datos, parámetros y una base temporal en memoria.
- Folium, HTML/CSS y `mo.state` son añadidos. No puedo afirmar que se explicaran en clase basándome solo en esos archivos.

Los dos valores de `mo.state` conservan los resultados de los grupos y la pestaña abierta. views.py y assets/style.css contienen la presentación, y map_view.py contiene el mapa. El notebook concentra entradas, consultas y resultados.

El enunciado pide una interfaz sencilla y una ampliación Going Further, no una aplicación comercial completa; aparece en las páginas 2–4 y 6.

## Límites y preparación

Las distancias son en línea recta. No se inventan precios, entradas ni tiempos de viaje. El chat compartido real, cuentas y demás ideas futuras siguen en el README.

Antes de entregar, cambia un filtro, explica qué esperas y comprueba el resultado. Revisa el README con tus propias palabras y completa la prueba externa, las pruebas de IA, el despliegue y el vídeo pendientes.
