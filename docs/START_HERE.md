# Empezar con Pre2Party

## 1. Copiar los archivos

Copia el contenido del proyecto en la carpeta `pre2party` que ya tienes clonada. Conserva la carpeta `.git` de tu repositorio: contiene el commit del plan que entregaste antes de programar. No crees otro repositorio ni vuelvas a iniciar Git.

Abre esa carpeta desde GitHub Desktop con `Open in Visual Studio Code`. En VS Code, abre `Terminal > New Terminal`. Comprueba que ves `pyproject.toml` en la raíz del proyecto.

## 2. Preparar y abrir la aplicación

Ejecuta estos comandos, uno a uno:

```bash
uv sync --locked
uv run python db/build.py
uv run marimo run pre2party.py
```

El primer comando instala las versiones fijadas en `uv.lock`. El segundo reconstruye la base de datos con los archivos incluidos en `db/data/`. El tercero abre la aplicación.

Para ver y editar las celdas del código, cierra la aplicación de la terminal con Ctrl+C y ejecuta:

```bash
uv run marimo edit pre2party.py
```

Los locales son datos de OpenStreetMap. Los amigos, grupos y puntos de reunión son ejemplos ficticios. Las propuestas y los votos se guardan solo durante la sesión: otras personas tienen su propia demostración y no están participando en un chat compartido.

## 3. Activar la IA

Copia `.env.example` como `.env`. En `.env`, introduce la clave de la página OpenRouter Class Key de Canvas en `OPENROUTER_API_KEY`.

La clave de Babson del agente de programación no es la clave de la aplicación. `.env` está excluido de Git. No lo incluyas en capturas, vídeos ni commits.

Reinicia la aplicación si acabas de cambiar `.env`. La búsqueda manual funciona aunque no configures la clave. Para completar la parte de IA del trabajo, prueba después una solicitud real y comprueba que la respuesta coincide con tus preferencias.

Después de configurar la clave, ejecuta la evaluación con los casos ya escritos:

```bash
uv run python checks/check_ai.py --live
```

El comando realiza peticiones reales con la clave de clase y guarda las respuestas en `checks/ai_results.json`. Revisa los fallos y conserva los resultados reales; no cambies las respuestas esperadas solo para conseguir más aciertos.

## 4. Comprobar la aplicación

Ejecuta:

```bash
uv run python checks/verify.py
uv run python checks/check_ai.py
uv run python pre2party.py
```

Pasaron 15 pruebas de datos y planificación, 24 de validación de IA y la ejecución del notebook. También pasaron 39 comprobaciones de eventos de Marimo; la parte de IA usó respuestas locales preparadas. La prueba visual y las respuestas reales del modelo siguen pendientes. Comprueba estos clics en tu navegador.

Prueba rápida del navegador, unos dos minutos:

1. Elige Friday crew. En Plan & Map, abre Change friends, hosts and venue filters. Elige nightclub y 3 km, y pulsa Update plans.
2. Cambia Explore an option. Comprueba que cambian la ficha y el marcador. Abre Visit venue website si aparece.
3. En Group, elige Alex, Option 2 y Save vote. Haz lo mismo con Sam. Abre Check the numbers: Python y SQL deben mostrar 0, 2 y 0 votos, con Agree en true.
4. Cambia el voto de Alex a Option 1. Debe quedar 1, 1 y 0; no debe añadirse un tercer voto.
5. En los filtros, deja solo Alex como anfitrión dispuesto, manteniéndolo entre los asistentes, y pulsa Update plans. El anfitrión debe cambiar a Alex y los votos anteriores borrarse.

Después, comprueba el caso sin resultados: nightclub y 0.1 km. Debe aparecer el mensaje de que no hay locales. Restaura 3 km y cambia a Weekend explorers para ver el segundo grupo.

Con la clave configurada, escribe `a pub within 2 km` en el campo de IA y pulsa Ask AI. Revisa tipo pub y distancia 2; pulsa Apply reviewed filters y luego Suggest an option with AI. La respuesta indica una opción de las propuestas. Selecciónala en Explore an option para verla en el mapa; la recomendación no cambia ese desplegable automáticamente. Si aparece un error, conserva el mensaje exacto para corregirlo antes de grabar.

Las distancias son aproximaciones en línea recta, no rutas ni tiempos de viaje. Los datos de OpenStreetMap pueden no tener horarios, música, precios o una web. Un enlace a la web de un local no garantiza que existan entradas disponibles.

## 5. Guardar en GitHub

Lee el JOIN y la IA en el notebook y adapta las explicaciones del README a tus propias palabras. Empieza por `docs/EXPLAIN_THE_PROJECT.md`, que explica el flujo en español. `docs/NEW_CONCEPTS.md` es el glosario de las partes nuevas. Debes poder explicar qué pasa al cambiar un filtro.

En GitHub Desktop, revisa los cambios. Deben incluir el código, los datos de origen, `pyproject.toml`, `uv.lock` y la documentación. `.env`, `.venv` y `database.duckdb` no deben aparecer.

Haz commit, por ejemplo con `final: build Pre2Party and verify database results`, y pulsa `Push origin`.

## 6. Publicar en Render

El repositorio incluye `render.yaml`. En [Render](https://dashboard.render.com/), crea un Blueprint desde el repositorio `pre2party` y revisa que el servicio use el plan Free. Configura `OPENROUTER_API_KEY` en los ajustes de Render con la clave de clase. No la escribas en GitHub.

Si prefieres crear un Web Service manualmente, copia los comandos exactos de `render.yaml` en los campos Build Command y Start Command. El servicio debe ejecutar `marimo run`, escuchar en `0.0.0.0` y utilizar el puerto `$PORT` de Render.

Cuando Render indique Live, abre la URL desde otro navegador. Prueba el mapa, una selección, un voto y una petición de IA. Copia la URL real en la sección How to use it del README.

Un servicio gratuito puede tardar aproximadamente un minuto en despertarse después de estar inactivo. No recargues repetidamente mientras aparece la pantalla de inicio. Render gratuito no conserva cambios en archivos locales tras reinicios; este prototipo usa sesiones temporales y no promete guardar planes entre visitas.

## 7. Prueba con otra persona

Pide a alguien que no esté cursando OIM6301 que pruebe la aplicación. Usa `docs/FEEDBACK.md` para anotar qué hizo, qué preguntó y qué cambiaste después. Completa la sección The person who tried it del README con esa experiencia real.

## 8. Vídeo y entrega

Adapta `docs/VIDEO_SCRIPT.md` a tus resultados. Ensaya para quedar por debajo de tres minutos. Graba en WebEx con cámara y pantalla compartida. Enseña el producto, la consulta con JOIN, la parte de IA, una comprobación y el feedback real.

Según las instrucciones facilitadas, comparte la grabación con `zli@babson.edu` desde WebEx y entrega su enlace en Canvas. Añade también ese enlace al README.

Antes de entregar, sustituye todos los textos pendientes sobre el despliegue, el vídeo y la prueba externa. Si Render falla realmente, el profesor permite entregar el repositorio y mostrar la aplicación local; explica el problema y conserva el comando para ejecutarla.

La aplicación y el vídeo se entregan el 13 de diciembre de 2026 a las 23:59 según el enunciado. La entrega del plan del 6 de diciembre era un paso separado.

## Fuentes de estas instrucciones

- [Marimo: comandos](https://docs.marimo.io/cli/).
- [Render: Web Services](https://render.com/docs/web-services).
- [Render: Blueprints](https://render.com/docs/infrastructure-as-code).
- [Render: Python](https://render.com/docs/python-version).
- [Render: servicios gratuitos](https://render.com/docs/free).
- Enunciado Final Project OIM6301 facilitado por el alumno: fechas en página 1 y grabación/entrega en páginas 5–6.
