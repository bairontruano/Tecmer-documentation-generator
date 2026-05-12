# ARQUITECTURA.md — Documentation Generator

> Este documento describe la arquitectura de Tecmer Documentation Generator.
> Mantenerlo actualizado conforme evoluciona el proyecto.

---

## Diagrama de Arquitectura

```
  Entrada (CLI)
  ─────────────────────────────────────────────────────
  $ python cli.py <repo_path_o_url> [--output ./docs]
        │
        ▼
  ┌─────────────────────────────────────────────────────┐
  │                     cli.py                          │
  │  (Orquestador: valida input, llama capas en orden)  │
  └──────────────────────┬──────────────────────────────┘
                         │
          ┌──────────────▼──────────────┐
          │         ANALYZER            │
          │  ┌─────────────────────┐    │
          │  │  repo_scanner.py    │    │  → Árbol de carpetas y archivos
          │  │  dependency_reader  │    │  → Lista de dependencias
          │  │  code_parser.py     │    │  → Funciones, clases, endpoints
          │  └─────────────────────┘    │
          └──────────────┬──────────────┘
                         │  AnalysisResult (dict/dataclass)
          ┌──────────────▼──────────────┐
          │         GENERATOR           │
          │  ┌─────────────────────┐    │
          │  │  llm_client.py      │◄───┼── Gemini API (texto descriptivo)
          │  │  readme_generator   │    │  → Genera README.md
          │  │  architecture_gen   │    │  → Genera ARCHITECTURE.md
          │  └─────────────────────┘    │
          └──────────────┬──────────────┘
                         │  Archivos .md (strings)
          ┌──────────────▼──────────────┐
          │         UTILS               │
          │  ┌─────────────────────┐    │
          │  │  file_writer.py     │    │  → Escribe .md en OUTPUT_DIR
          │  │  logger.py          │    │  → Logs centralizados
          │  └─────────────────────┘    │
          └─────────────────────────────┘
                         │
  Salida
  ─────────────────────────────────────────────────────
  output/
  ├── README.md
  └── ARCHITECTURE.md
```

---

## Capas del Sistema

### Capa de Entrada — CLI (`cli.py`)
Punto de entrada único. Usa **Typer** para parsear argumentos y opciones. Responsabilidades:
- Validar que el input sea una ruta local existente o una URL de GitHub válida.
- Si es URL, delegar clonación a `repo_scanner.py` en una carpeta temporal.
- Orquestar la secuencia: Analyzer → Generator → FileWriter.
- Mostrar progreso con **Rich** (spinner, barra, tabla resumen al final).
- Limpiar directorio temporal al terminar (éxito o error).

### Capa de Análisis — `src/analyzer/`
Lee el repositorio y extrae información estructural. **No llama al LLM nunca.**

| Módulo | Responsabilidad |
|--------|----------------|
| `repo_scanner.py` | Recorre el árbol de directorios, detecta el stack por extensiones de archivo, genera el árbol visual |
| `dependency_reader.py` | Lee `requirements.txt`, `package.json`, `pyproject.toml`, `pom.xml` y retorna lista de dependencias con versión |
| `code_parser.py` | Usa `ast` (Python) para detectar funciones, clases, docstrings y decoradores de rutas (`@app.get`, `@router.post`) |

Retorna un `AnalysisResult` con toda la información estructurada, lista para pasar al generador.

### Capa de Generación — `src/generator/`
Construye los archivos Markdown. Recibe únicamente el `AnalysisResult`.

| Módulo | Responsabilidad |
|--------|----------------|
| `llm_client.py` | Llama a **Gemini API** para generar descripciones en lenguaje natural (descripción del proyecto, justificaciones técnicas). Tiene fallback si la API falla. |
| `readme_generator.py` | Ensambla el `README.md` combinando datos estructurales + texto del LLM |
| `architecture_generator.py` | Construye el `ARCHITECTURE.md` con diagrama textual, tabla de dependencias y flujo |

### Capa de Utilidades — `src/utils/`
| Módulo | Responsabilidad |
|--------|----------------|
| `file_writer.py` | Escribe los archivos `.md` en el directorio de salida; crea el directorio si no existe |
| `logger.py` | Configuración centralizada de logging con niveles desde `.env` |

---

## Flujo Principal

```
1. Usuario ejecuta:
   $ python cli.py https://github.com/usuario/repo --output ./docs

2. cli.py valida la URL y clona el repo en CLONE_TEMP_DIR/

3. repo_scanner.py recorre el árbol:
   - Detecta extensiones → infiere stack (Python, Node.js, Java, etc.)
   - Genera árbol visual de carpetas

4. dependency_reader.py lee archivos de dependencias:
   - requirements.txt / package.json / pyproject.toml
   - Retorna lista [{name, version, purpose}]

5. code_parser.py parsea archivos de código:
   - Detecta funciones públicas, clases, endpoints de rutas
   - Cuenta líneas de código por módulo

6. Todo se empaqueta en AnalysisResult y pasa al Generator

7. llm_client.py llama a Gemini con el contexto del análisis:
   - Genera descripción del proyecto en 2-3 líneas
   - Genera justificaciones de decisiones técnicas

8. readme_generator.py ensambla README.md

9. architecture_generator.py ensambla ARCHITECTURE.md

10. file_writer.py guarda ambos archivos en ./docs/

11. cli.py limpia el directorio temporal y muestra resumen:
    ✅ README.md generado
    ✅ ARCHITECTURE.md generado
    📁 Stack detectado: Python + FastAPI
    📦 12 dependencias encontradas
    🔗 3 endpoints documentados
```

---

## Decisiones Técnicas

| Decisión | Alternativa Descartada | Justificación |
|----------|----------------------|---------------|
| **Gemini API (gratuita)** | OpenAI GPT-4 (de pago) | Tier gratuito permite demos sin costo; cualquier equipo puede replicarlo con una cuenta de Google |
| **Typer** | Click / argparse | Genera `--help` automático, type hints nativos, mejor DX; menos boilerplate |
| **ast stdlib** | regex / tree-sitter | El módulo `ast` de Python es robusto para repos Python; evita dependencias externas para el caso principal |
| **Rich** | print() / colorama | Tablas, spinners y colores hacen la herramienta presentable para el Demo Day; misma dependencia sirve para progreso y output final |
| **GitPython** | subprocess + git CLI | API Pythonica, manejo de errores más limpio, no asume `git` en PATH |
| **Fallback sin LLM** | Fallar si API no disponible | La herramienta debe ser útil aunque Gemini esté caído; el análisis estructural solo ya da valor |
| **Separación Analyzer/Generator** | Módulo monolítico | Permite testear el análisis con repos de fixtures sin llamar al LLM; también facilita añadir nuevos generadores |

---

## Dependencias

| Librería | Versión | Para qué |
|----------|---------|----------|
| `typer` | 0.12.x | CLI con type hints y help automático |
| `rich` | 13.x | Output enriquecido: tablas, colores, spinners |
| `httpx` | 0.27.x | Cliente HTTP async para llamadas a Gemini API |
| `gitpython` | 3.1.x | Clonar repos remotos de GitHub |
| `python-dotenv` | 1.0.x | Cargar variables de entorno desde `.env` |
| `pytest` | 8.x | Framework de testing |
| `pytest-mock` | 3.x | Mocking de llamadas a Gemini en tests |

---

## Registro de Decisiones y Problemas Durante el Desarrollo

| Fecha | Problema / Decisión | Solución |
|-------|---------------------|----------|
| <!-- Ir llenando conforme avanza el proyecto --> | | |

---

*IA for Devs — Universidad Javeriana Cali 2026-1 | Equipo: Tecmer*
