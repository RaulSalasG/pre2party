# Empezar con Pre2Party

## 1. Sustituir los archivos

Copia el contenido del proyecto en la carpeta pre2party que ya tienes clonada. Conserva la carpeta `.git` de tu repositorio y tu `.env` si ya configuraste la clave. Así mantienes el commit original del plan. Este ZIP contiene la aplicación local; todavía no se ha publicado en Render.

Desde GitHub Desktop, abre Open in Visual Studio Code. En VS Code, usa Terminal > New Terminal y comprueba que estás en la carpeta que contiene pyproject.toml.

## 2. Abrir la aplicación

Ejecuta estos comandos, uno a uno:

```bash
uv sync --locked
uv run python db/build.py
uv run marimo run pre2party.py
```

Instalan las versiones fijadas, reconstruyen la base y abren la aplicación. Para inspeccionar las celdas, cierra el proceso con Ctrl+C y ejecuta:

```bash
uv run marimo edit pre2party.py
```

Los locales son datos reales de OpenStreetMap; amigos y puntos de reunión son ficticios. Los mensajes empiezan vacíos. Se muestran los últimos 50, pero los anteriores siguen en la sesión. Otras personas tienen sesiones distintas: elegir Demo member no inicia sesión con una cuenta real.

## 3. Comprobar el diseño, unos tres minutos

1. Elige Friday crew. En Map, selecciona nightclub y 3 km, y pulsa Update map. Deben aparecer el mapa y tres tarjetas debajo. Cambia Show on map y abre una web cuando exista.
2. En Group, elige Alex en Demo member. Baja hasta **Write to the group** y escribe `a pub within 2 km` en el campo inferior y pulsa Send. Debe aparecer el mensaje sin llamar a la IA.
3. Elige Option 2 y pulsa Vote as Alex. Cambia Demo member a Sam y pulsa Vote as Sam para la misma opción. Debe tener dos votos. Las tres barras deben mostrar su número de votos, incluso las que tengan 0.
4. Abre Project details & SQL checks, debajo de las pestañas. Las columnas Python y SQL deben coincidir: 0, 2 y 0. Cambia el voto de Alex a Option 1; debe quedar 1, 1 y 0.
5. Vuelve a Map, abre Who's coming & hosting? y deja solo a Alex como anfitrión dispuesto, manteniéndolo entre los asistentes. Pulsa Update friends. El pre debe pasar a Alex y los votos deben borrarse; el mensaje debe seguir en Group.
6. Prueba nightclub y 0.1 km con Update map. Debe aparecer un resultado vacío. Restaura 3 km. Cambia a Weekend explorers y vuelve a Friday crew: sus mensajes deben estar separados.

Las distancias son en línea recta. El mapa no demuestra una ruta ni que un local esté abierto ahora. No hay precios ni disponibilidad de entradas verificados.

## 4. Activar y probar la IA

Copia `.env.example` como `.env`. Añade en OPENROUTER_API_KEY la clave de OpenRouter Class Key de Canvas. La clave de Babson del agente de programación es otra. No subas `.env` a GitHub ni lo enseñes en el vídeo. Reinicia la aplicación tras configurar la clave.

En Group, selecciona Alex y envía `a pub within 2 km`. Abre **AI assistant (optional)** y pulsa **Ask AI about my last message**. La petición usa solo el último mensaje de ese perfil, no toda la conversación. Revisa pub y 2, pulsa Apply reviewed filters y después Suggest a place. Busca la opción recomendada en Map usando Show on map.

Enviar mensajes, votar o mirar otro local no debe generar peticiones por sí solo. Si envías una preferencia nueva, revísala y aplícala antes de pedir otra sugerencia. Sin clave puedes seguir escribiendo mensajes, filtrando y votando.

Ejecuta las comprobaciones:

```bash
uv run python checks/verify.py
uv run python checks/check_ai.py
uv run python checks/check_ui.py
uv run python pre2party.py
```

La versión anterior pasó 19 comprobaciones de datos y mensajes, 24 de validación de IA y 55 eventos reales de Marimo (con respuestas de IA preparadas). Esta versión actualiza solo la interfaz: ha pasado 25 comprobaciones offline de HTML, y he revisado una vista previa estática con tamaños de escritorio y móvil. **Aún tienes que probar esta versión en Marimo**, especialmente los botones y formularios, y conectar la IA con la clave real.

Con la clave configurada, ejecuta:

```bash
uv run python checks/check_ai.py --live
```

Este comando hace peticiones reales y guarda el resultado en checks/ai_results.json. Conserva los aciertos y fallos reales; no cambies las respuestas esperadas para aumentar la puntuación.

## 5. Entender y guardar el trabajo

Lee docs/EXPLAIN_THE_PROJECT.md y revisa el JOIN y la IA en el notebook. Adapta el README a tus palabras. Debes poder predecir qué pasará al cambiar un filtro.

En GitHub Desktop, revisa los archivos. `.env`, `.venv` y database.duckdb no deben aparecer. Haz commit, por ejemplo `final: arrange map and group screens`, y pulsa Push origin.

## 6. Render, prueba externa y entrega

El despliegue sigue pendiente. El enunciado prevé trabajarlo en clase el 9 de diciembre. Cuando corresponda, crea un Blueprint en [Render](https://dashboard.render.com/) desde tu repositorio usando render.yaml y revisa el plan Free. Añade la clave de clase en los ajustes de Render. Si creas el Web Service manualmente, copia los comandos Build Command y Start Command de render.yaml.

Cuando el servicio esté Live, abre la URL desde otro navegador y prueba mapa, mensaje, voto e IA. Un servicio gratuito puede tardar aproximadamente un minuto en despertarse. Añade la URL real al README. Si el despliegue realmente falla, el enunciado permite entregar el repositorio y mostrar la ejecución local; explica el problema.

Pide a alguien fuera de OIM6301 que lo pruebe. Completa docs/FEEDBACK.md y la sección correspondiente del README con lo que hizo, preguntó y cambiaste.

Adapta docs/VIDEO_SCRIPT.md y graba menos de tres minutos en WebEx con cámara y pantalla. Enseña el producto, JOIN, IA, comprobación y feedback real. Comparte la grabación con zli@babson.edu y añade su enlace al README. Entrega los enlaces del producto y vídeo en Canvas antes del 13 de diciembre de 2026 a las 23:59, según el enunciado.

## Fuentes

- [Marimo CLI](https://docs.marimo.io/cli/).
- [Render Blueprints](https://render.com/docs/infrastructure-as-code) y [servicios gratuitos](https://render.com/docs/free).
- Enunciado Final Project OIM6301: fechas en página 1, despliegue en página 4 y vídeo/entrega en páginas 5–6.
