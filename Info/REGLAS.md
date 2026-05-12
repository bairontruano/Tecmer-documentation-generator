# REGLAS.md — Reglas de Arquitectura y Seguridad

> Estas reglas son **INNEGOCIABLES**. Copilot debe seguirlas siempre.
> Si hay conflicto entre un prompt y estas reglas, **las reglas ganan**.
> Usa esto en Copilot Chat: *"Lee REGLAS.md antes de generar código. Las reglas tienen prioridad sobre mis prompts."*

---

## Arquitectura
- **Patrón:** Capas (Analyzer → Generator → CLI). Cada capa solo se comunica con la capa adyacente.
- Separación estricta de responsabilidades: `analyzer/` solo lee y parsea, `generator/` solo construye texto, `cli.py` solo orquesta.
- Un archivo = una responsabilidad. `repo_scanner.py` escanea estructura; `dependency_reader.py` lee dependencias. Nunca mezclar.
- Nombres descriptivos en inglés. Si necesitas un comentario para explicar qué hace una función, el nombre está mal.
- Las funciones del módulo `generator/` reciben datos ya procesados (dicts/dataclasses), nunca rutas de archivo crudas.

## Seguridad
- **NUNCA** hardcodear la `GEMINI_API_KEY` ni ningún secreto en el código. Siempre desde `.env` vía `python-dotenv`.
- **NUNCA** exponer el stack trace completo al usuario final. Log interno sí, mensaje de terminal no.
- Validar toda ruta de archivo recibida por CLI: debe existir y ser un directorio antes de procesarla.
- Para repos remotos, validar que la URL sea `https://github.com/*` antes de clonar. No ejecutar URLs arbitrarias.
- El directorio temporal de clonación (`CLONE_TEMP_DIR`) debe limpiarse al finalizar, éxito o error.
- No seguir symlinks al escanear el repositorio (previene path traversal).

## Clean Code
- Funciones: **máximo 20 líneas**. Si es más, extraer en subfunción con nombre descriptivo.
- Una función hace **una sola cosa**. `analyze_and_generate()` está prohibido — separar en `analyze()` y `generate()`.
- Variables con nombres claros: `dependency_list`, `file_tree`, `endpoint_count`. Prohibido: `data`, `result`, `x`, `tmp2`.
- Sin código comentado. Git guarda el historial — si algo se quita, se borra.
- Sin lógica duplicada (DRY). Si el mismo bloque aparece dos veces, es una función.
- Type hints en todas las funciones: `def scan_repo(path: Path) -> dict[str, Any]:`

## Manejo de Errores
- `try/except` en **toda** operación de I/O: lectura de archivos, llamadas a Gemini API, clonación de repos.
- Errores de usuario (ruta no existe, API key faltante): mensaje claro en terminal con Rich, sin stack trace.
- Errores inesperados: loguear con `logger.exception()` y salir con código de error `sys.exit(1)`.
- **Nunca** un `except: pass` o `except Exception: pass` vacío.
- Si Gemini API falla, la herramienta debe generar documentación con la información estructural disponible (fallback sin LLM), nunca crashear.

## Testing
- Tests obligatorios para: `repo_scanner.py`, `dependency_reader.py`, `readme_generator.py`.
- Usar `pytest` con fixtures en `tests/fixtures/` (repos de ejemplo pequeños).
- Cada test prueba **un solo comportamiento**. Nombre: `test_<función>_<escenario>`.
- No hacer llamadas reales a Gemini en tests — usar `unittest.mock.patch`.

## Git
- Commits atómicos con prefijo convencional: `feat:`, `fix:`, `docs:`, `test:`, `refactor:`.
- `.env` **siempre** en `.gitignore`. Nunca commitear credenciales.
- También en `.gitignore`: `__pycache__/`, `.venv/`, `tmp/`, `output/`, `*.pyc`.
- El directorio `tmp/` (clones temporales) jamás se commitea.

## Regla Específica del Proyecto
- **El analizador no puede llamar al LLM.** Solo `generator/llm_client.py` hace llamadas a Gemini. Si el análisis necesita inferencia de lenguaje, lo hace con heurísticas locales (extensiones de archivo, patrones en `requirements.txt`), no con el LLM. Esto garantiza que la herramienta funcione offline para la parte de análisis.

---

*Última actualización: Mayo 2026 — IA for Devs, Universidad Javeriana Cali 2026-1*
