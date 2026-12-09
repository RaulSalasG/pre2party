# Activar y comprobar la IA de Pre2Party

**Punto de partida:** el ultimo commit que hiciste fue `fix: improve chat design and voting charts`. El nuevo cambio solo prepara las pruebas de IA y actualiza la documentacion. No modifica el plan que ya entregaste ni publica nada en Render.

## 1. Configurar la clave sin publicarla

1. Abre la carpeta `pre2party` del repositorio en VS Code. Debes ver `pre2party.py`, `ai.py` y `.env.example` en el mismo nivel.
2. Busca en Canvas la pagina de la asignatura **OpenRouter Class Key**. Es la clave para enviar peticiones al modelo, **no** la clave del agente de programacion de Babson.
3. Copia `.env.example` como un archivo nuevo llamado exactamente `.env`. En PowerShell, dentro de la carpeta del repositorio, puedes ejecutar:

   ```powershell
   Copy-Item .env.example .env
   ```

4. Abre `.env` y escribe la clave que te da Canvas despues del signo `=` de la primera linea. Deja la segunda linea tal como esta:

   ```dotenv
   OPENROUTER_API_KEY=TU_CLAVE_PRIVADA_DE_CANVAS
   OPENROUTER_MODEL=deepseek/deepseek-v4.1-flash-1017
   ```

   **Sustituye** `TU_CLAVE_PRIVADA_DE_CANVAS` por tu clave real. No copies este ejemplo literal.
5. Guarda el archivo. **No compartas la clave por chat, no la incluyas en capturas, no la subas a GitHub y no la muestres en el video.** El `.gitignore` ya excluye `.env`. No lo copies dentro de ninguna carpeta `docs` o `checks`.

La documentacion oficial de OpenRouter confirma que `deepseek/deepseek-v4.1-flash-1017` es un identificador valido y que se puede utilizar la API de mensajes de Anthropic. La llamada de `ai.py` sigue el patron del Notebook 9 de clase.

## 2. Comprobar la conexion real (dos peticiones)

En la terminal de VS Code, dentro de `pre2party`:

```powershell
uv sync --locked
uv run python checks/check_ai.py --smoke
```

Este comando intenta **dos peticiones reales** a OpenRouter:

- Interpretar `We want a pub within 2 km of the pre-party in Boston.` como `pub` y `2 km`.
- Pedir una recomendacion entre **dos locales de prueba ficticios**, comprobando que el ID elegido exista en la lista y que cualquier afirmacion de distancia sea coherente.

Deberias ver `Extraction: PASS` y `Recommendation: PASS`. Se genera `checks/ai_smoke_results.json` con las respuestas, el modelo y los tokens, pero **sin la clave**. Si alguna prueba da FAIL, conserva el resultado: no cambies las respuestas para aparentar un acierto. Puede haber variacion entre llamadas del modelo.

El test `--smoke` es distinto de las pruebas sin internet. Puede consumir una pequena cantidad de credito de clase. Si solo quieres probar el codigo de forma local, sin peticiones reales:

```powershell
uv run python checks/check_ai.py
uv run python checks/test_ai_client.py
```

La primera verifica 24 reglas de validacion. La segunda hace 9 pruebas con un cliente simulado para comprobar la estructura de la peticion, las respuestas, los fallos de red y el rechazo de datos inventados.

Si necesitas evaluar mas ejemplos reales, ejecuta `uv run python checks/check_ai.py --live`. Son **12 peticiones**, no lo ejecutes repetidamente sin necesidad. Los resultados se guardan en `checks/ai_results.json`.

## 3. Probarla dentro de la aplicacion

1. Si Marimo estaba abierto, detente en la terminal con `Ctrl+C`.
2. Ejecuta `uv run python db/build.py` y despues `uv run marimo run pre2party.py`.
3. En **Group**, elige el miembro `Alex` (o cualquier otro), escribe `a pub within 2 km` y pulsa **Send**.
4. Busca el mensaje **Pre2Party AI** dentro del chat y pulsa **Ask AI about my last message**. Deberia mostrar `pub`, `2 km`, la validacion y el consumo de tokens.
5. Pulsa **Apply reviewed filters**. Si hay locales, pulsa **Suggest a place** y comprueba que recomienda una de las opciones que existen en el mapa.
6. Vuelve a **Map** y selecciona esa opcion en **Show on map**.

Enviar un mensaje por si solo **no llama a la IA**. La IA solo se usa al pulsar sus botones. El modelo no ve todo el chat, no conoce ubicaciones privadas y no inventa precios o disponibilidad de entradas verificados.

## 4. Si algo falla

| Situacion | Que comprobar |
|---|---|
| `AI is optional` / boton desactivado | Guarda `.env`, verifica el nombre exacto (no `.env.txt`), que este al lado de `pre2party.py`, que la clave no este vacia y reinicia Marimo |
| `401` o `403` | La clave no se acepta: revisa que sea la **OpenRouter Class Key** de Canvas |
| `402` | El credito o saldo disponible no es suficiente |
| `429` | Hay un limite temporal de peticiones; no repitas muchas veces seguidas |
| `400` o `404` | Revisa `OPENROUTER_MODEL` y que no hayas modificado la linea del modelo |
| Timeout o error de conexion | Revisa internet y vuelve a probar mas tarde |
| `FAIL` en una respuesta | Abre `checks/ai_smoke_results.json` y consulta el valor que devolvio el modelo; no lo des por aprobado sin revisarlo |

## 5. Siguiente commit y Render

Cuando la prueba este revisada, en GitHub Desktop haz el siguiente commit:

**Summary:** `test: add OpenRouter checks and document AI setup`

**Description:** `Add a two-request AI smoke test, offline API checks, secure class-key instructions and updated README evidence. Keep the original plan and app structure.`

Pulsa **Push origin**. Antes de confirmar, revisa que `.env` no aparezca en la lista de archivos que GitHub Desktop va a incluir. Si aparece, **detente** y corrige `.gitignore`.

En clase podras desplegar en Render. Alli deberas anadir `OPENROUTER_API_KEY` como variable de entorno en la configuracion del servicio. **No** la escribas en `render.yaml` ni en el repositorio. Render Free puede reiniciar el servicio y perder mensajes/votos de la sesion; el profesor dijo que no se exige guardarlos permanentemente.

El README todavia necesita la URL real de Render, el feedback de una persona ajena a OIM6301 y el enlace del video. No los inventamos.
