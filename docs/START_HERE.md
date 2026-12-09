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

## 3. Comprobar la nueva interfaz de chat

En esta versión, **Map** muestra tres locales con números 1, 2 y 3 en un único panel interactivo. Pulsa **Show on map** en una tarjeta de ese panel para cambiar la selección: la tarjeta y el marcador se ven morados y los otros, azules. El nombre, la distancia y la línea de la previa al local también cambian. **Group** mantiene dos columnas: a la izquierda, un chat más alto con la caja para escribir integrada en su parte inferior; a la derecha, la encuesta y las recomendaciones de IA. El selector Demo member está encima de la conversación.

1. Selecciona Friday crew. En Map, filtra `pub`, `2 km` y pulsa **Update map**. Comprueba los tres marcadores numerados. Pulsa **Show on map** debajo de las tarjetas 2 y 3 y comprueba que se destaca la correspondiente, cambia el resumen y se conserva la línea a la previa. El mapa y las tarjetas están dentro del mismo panel; mira los cambios en el resumen a la derecha del mapa.
2. Abre **Group**. No debe aparecer un segundo mapa. En el desplegable Demo member elige Alex, escribe `We want a pub within 2 km` en el campo justo debajo del chat y pulsa **Send**.
3. Cambia a Maya y envía otra respuesta. Cada mensaje debe mostrar su autor en una burbuja.
4. En la tarjeta **Group poll** de la columna derecha, elige un local y pulsa **Vote as Maya**. Cambia a Alex y vota: deben actualizarse los números y barras de la encuesta **en la encuesta de la derecha**. Una persona puede cambiar su voto.
5. En el panel **AI recommendations** (derecha), pide que interprete el último mensaje del perfil seleccionado, aplica los filtros revisados y solicita una sugerencia. El resultado debe aparecer en el panel derecho.
6. Abre **Project details & SQL checks** y compara los votos contados en SQL y Python.

Las ubicaciones de los amigos son ficticias. Los votos se borran al regenerar planes; los mensajes solo permanecen durante la sesión. No es un chat en tiempo real entre dispositivos.

## 4. Activar y probar la IA

Sigue la nueva guia **[AI_SETUP_ES.md](AI_SETUP_ES.md)**: en Windows puedes ejecutar `Copy-Item .env.example .env` desde la raiz del repositorio, abrir `.env` en VS Code y pegar **tu OpenRouter Class Key de Canvas** despues de `OPENROUTER_API_KEY=`. La clave del agente de programacion de Babson es otra. No compartas ni subas `.env` a GitHub. Despues **reinicia Marimo**. La guia explica una prueba corta de solo dos solicitudes reales y como corregir errores de conexion, credito o modelo.

En Group, selecciona Alex y envía `a pub within 2 km`. En el panel **AI recommendations** a la derecha, pulsa **Ask AI about my last message**. La petición usa solo el último mensaje de ese perfil, no toda la conversación. Revisa pub y 2, pulsa Apply reviewed filters y después Suggest a place. Busca la opción recomendada en Map usando Show on map.

Enviar mensajes, votar o mirar otro local no debe generar peticiones por sí solo. Si envías una preferencia nueva, revísala y aplícala antes de pedir otra sugerencia. Sin clave puedes seguir escribiendo mensajes, filtrando y votando.

Ejecuta las comprobaciones:

```bash
uv run python checks/verify.py
uv run python checks/check_ai.py
uv run python checks/test_ai_client.py
uv run python checks/check_ui.py
uv run python checks/check_chat_layout.py
uv run python pre2party.py
```

Las comprobaciones ya existentes incluyen 19 de datos y mensajes, 24 de validacion de IA, 25 pruebas offline de HTML y un registro previo de 55 eventos del kernel de Marimo para una interfaz anterior. **Ahora se han anadido 9 pruebas nuevas** con un cliente de API simulado, todas superadas localmente. No son llamadas reales ni sustituyen la prueba de botones y formularios en tu navegador. La clave real debe configurarse localmente; no figura en el ZIP.

Con la clave configurada, empieza con la prueba corta:

```bash
uv run python checks/check_ai.py --smoke
```

Hace **2 peticiones reales** y, si se ejecutan, guarda un informe en `checks/ai_smoke_results.json`. Solo despues, si quieres comprobar doce ejemplos, utiliza `uv run python checks/check_ai.py --live`. Conserva tanto los aciertos como los fallos reales; no cambies las respuestas esperadas para aumentar la puntuacion. Los errores se explican en [AI_SETUP_ES.md](AI_SETUP_ES.md).

## 5. Entender y guardar el trabajo

Lee docs/EXPLAIN_THE_PROJECT.md y revisa el JOIN y la IA en el notebook. Adapta el README a tus palabras. Debes poder predecir qué pasará al cambiar un filtro.

En GitHub Desktop, revisa los archivos. `.env`, `.venv` y database.duckdb no deben aparecer. Haz commit, por ejemplo `fix: restore group layout and make venue cards clickable`, y pulsa Push origin.

## 6. Render, prueba externa y entrega

El despliegue sigue pendiente. El enunciado prevé trabajarlo en clase el 9 de diciembre. Cuando corresponda, crea un Blueprint en [Render](https://dashboard.render.com/) desde tu repositorio usando render.yaml y revisa el plan Free. Añade la clave de clase en los ajustes de Render. Si creas el Web Service manualmente, copia los comandos Build Command y Start Command de render.yaml.

Cuando el servicio esté Live, abre la URL desde otro navegador y prueba mapa, mensaje, voto e IA. Un servicio gratuito puede tardar aproximadamente un minuto en despertarse. Añade la URL real al README. Si el despliegue realmente falla, el enunciado permite entregar el repositorio y mostrar la ejecución local; explica el problema.

Pide a alguien fuera de OIM6301 que lo pruebe. Completa docs/FEEDBACK.md y la sección correspondiente del README con lo que hizo, preguntó y cambiaste.

Adapta docs/VIDEO_SCRIPT.md y graba menos de tres minutos en WebEx con cámara y pantalla. Enseña el producto, JOIN, IA, comprobación y feedback real. Comparte la grabación con zli@babson.edu y añade su enlace al README. Entrega los enlaces del producto y vídeo en Canvas antes del 13 de diciembre de 2026 a las 23:59, según el enunciado.

## Fuentes

- [Marimo CLI](https://docs.marimo.io/cli/).
- [Render Blueprints](https://render.com/docs/infrastructure-as-code) y [servicios gratuitos](https://render.com/docs/free).
- Enunciado Final Project OIM6301: fechas en página 1, despliegue en página 4 y vídeo/entrega en páginas 5–6.
