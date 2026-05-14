# Documentation Generator With API

![Name](https://img.shields.io/badge/Author-Sebastián-blue?style=for-the-badge&logo=github)

Herramienta CLI que analiza un repositorio local o una URL de GitHub (`https://github.com/...`) y genera `README.md` y `ARCHITECTURE.md` en Markdown.

## Requisitos

- Python 3.12+
- Git instalado (solo para URLs remotas)
- Opcional: `GEMINI_API_KEY` para narrativa enriquecida (hay fallback sin LLM)

## Instalación

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Define `GEMINI_API_KEY` en `.env` si quieres descripciones generadas con Gemini.

## Uso

```bash
python cli.py "C:\ruta\al\repo" --output .\docs
python cli.py https://github.com/usuario/repo -o .\docs
```

Los archivos se escriben en el directorio indicado por `--output` o en `OUTPUT_DIR` del `.env`.

## Pruebas

```bash
pytest
```

## Documentación del curso

Los lineamientos del proyecto están en `Info/CONTEXT.md`, `Info/REGLAS.md` e `Info/ARQUITECTURA.md`.

## Ejemplo incluido

- `examples/sample_repo`: mini-proyecto FastAPI para probar el analizador.
- `examples/sample_documentation_output`: ejemplo de `README.md` y `ARCHITECTURE.md` generados a partir de ese repo (rutas relativas al proyecto).
