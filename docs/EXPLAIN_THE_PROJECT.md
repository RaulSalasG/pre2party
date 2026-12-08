# Cómo explicar Pre2Party

Pre2Party es un notebook de Marimo que se abre como aplicación. Ayuda a decidir quién organiza el pre y a qué local ir después. El mapa y los colores son la presentación; los datos y cálculos están en Python y SQL.

## El recorrido de los datos

1. Python descarga locales reales de OpenStreetMap. La base tiene seis tablas: users, groups, group_members, venues, plans y votes. Los amigos y puntos de reunión son ejemplos ficticios, como decía el plan.
2. El usuario elige grupo, asistentes, anfitriones dispuestos, tipo de local y distancia máxima. SQL recupera los miembros y locales. Los valores elegidos se pasan con `?`, separados del texto SQL.
3. Python compara distancias y elige al anfitrión con menor distancia media desde los asistentes. Propone hasta tres locales cercanos. El JOIN añade sus nombres y coordenadas para la tabla y el mapa.
4. La IA permite describir preferencias en una frase. El código comprueba la respuesta antes de usarla como filtro. Otra llamada puede recomendar una de las propuestas existentes.
5. El usuario registra votos. SQL los cuenta para el gráfico y un bucle independiente de Python comprueba que el total coincide.

## Cómo explicar el JOIN

plans guarda los IDs del local y del anfitrión. Los detalles están en venues y users. El JOIN los reúne sin copiar todos los nombres y coordenadas en cada plan.

Las relaciones son `plans.venue_id = venues.venue_id` y `plans.host_id = users.user_id`. Como esos IDs son claves primarias, cada plan encuentra un local y un anfitrión. Se cuentan las filas antes y después para comprobar que no se pierdan ni se dupliquen planes.

En el vídeo, señala esas relaciones en la consulta del notebook y muestra los números reales de la comprobación.

## Cómo explicar la IA

Una frase como `a pub within 2 km` debería producir pub y 2 en JSON, que Python convierte en un diccionario. Se comprueban las categorías permitidas y que la distancia sea un número dentro del rango admitido. Tras revisar el resultado, pulsa Apply reviewed filters.

Suggest an option with AI envía las propuestas disponibles. La respuesta debe indicar un ID existente y un motivo permitido; las afirmaciones sobre distancias se comprueban. Selecciona la opción recomendada en Explore an option para verla en el mapa.

La IA interpreta lenguaje; SQL busca datos y Python calcula distancias. No se envían coordenadas al modelo. Si la respuesta es inválida o falta la clave, se explica el problema y siguen disponibles los filtros manuales. Para defender esta parte, muestra una respuesta real y explica cómo se valida.

## Cómo explicar los votos

Cada persona tiene un voto por grupo. Otra elección reemplaza su voto anterior. Cambiar los planes borra los votos que pertenecían a las propuestas antiguas.

SQL cuenta con GROUP BY plan_id. Python asocia cada total con su opción y muestra cero si no tiene votos. La comprobación independiente vuelve a contar las filas originales con otro diccionario. Si dos personas votan una opción, ambos métodos deberían dar 2; enseña los valores reales de tu sesión.

## Qué aparece en el material y qué añadimos

- town-bills-app.py muestra desplegable, consulta con parámetros, tabla y gráfico de Altair. El archivo compartido no incluye un JOIN.
- El notebook 09 muestra OpenRouter, JSON, validación y pruebas con entradas conocidas.
- El notebook 08 muestra claves, restricciones, cambios de datos, parámetros y una base temporal en memoria.
- Folium, HTML/CSS y `mo.state` son añadidos. No puedo afirmar que se explicaran en clase basándome solo en los notebooks.

Hay dos valores de `mo.state`: filtros y resultados de los grupos, y pestaña abierta. El botón de recomendación controla cuándo se hace esa llamada. El diseño está en views.py y assets/style.css; el mapa, en map_view.py. Así el notebook concentra los pasos de entrada, consulta y resultado.

El enunciado pide una interfaz sencilla en Marimo y una ampliación Going Further, no una aplicación comercial completa; aparece en las páginas 2–4 y 6.

## Límites y preparación

Es una demostración por sesión en un dispositivo, sin cuentas ni chat compartido. Las distancias son en línea recta. No se inventan precios, entradas ni tiempos de viaje. Las ideas futuras siguen en el README.

Antes de entregar, cambia un filtro, explica qué esperas y comprueba el resultado. Revisa el README con tus propias palabras y completa las pruebas reales pendientes.
