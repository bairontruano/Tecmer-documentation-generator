# CONTEXT.md — Contexto del Proyecto

> Referencia este archivo en Copilot Chat con `#CONTEXT.md` o `@workspace` antes de pedir código.

---

## Nombre del Proyecto
Tecmer Documentation Generator

## Descripción
Herramienta CLI que analiza un repositorio de código (local o URL de GitHub) y genera automáticamente documentación de calidad en formato Markdown (`README.md` y `ARCHITECTURE.md`). Resuelve el problema de repositorios sin documentación o con documentación desactualizada, automatizando el proceso con análisis estático y un LLM para generar texto descriptivo y útil.

## Público Objetivo
Desarrolladores y equipos de software que necesitan documentar proyectos existentes de forma rápida, consistente y reproducible.

## Stack Tecnológico
- **Lenguaje:** Python 3.12
- **CLI Framework:** Typer 0.12
- **Análisis de código:** ast (stdlib), pathlib (stdlib)
- **Output enriquecido:** Rich 13.x (tablas, progreso, colores en terminal)
- **LLM API:** Google Gemini API (gemini-1.5-flash — gratuita)
- **HTTP Client:** httpx 0.27
- **Clonado de repos remotos:** GitPython 3.1
- **Variables de entorno:** python-dotenv 1.0

## Estructura del Proyecto
```
tecmer-documentation-generator/
├── src/
│   ├── analyzer/
│   │   ├── __init__.py
│   │   ├── repo_scanner.py       # Escanea estructura de carpetas y archivos
│   │   ├── dependency_reader.py  # Lee requirements.txt, package.json, etc.
│   │   └── code_parser.py        # AST parsing para detectar funciones/clases/endpoints
│   ├── generator/
│   │   ├── __init__.py
│   │   ├── readme_generator.py   # Construye README.md
│   │   ├── architecture_generator.py  # Construye ARCHITECTURE.md
│   │   └── llm_client.py         # Llama a Gemini API para texto descriptivo
│   └── utils/
│       ├── __init__.py
│       ├── file_writer.py        # Escribe los .md generados en disco
│       └── logger.py             # Logging centralizado
├── tests/
│   ├── test_analyzer.py
│   ├── test_generator.py
│   └── fixtures/                 # Repos de ejemplo para tests
├── examples/
│   └── sample_repo/              # Repo de prueba incluido en el proyecto
├── cli.py                        # Entry point: `python cli.py <repo>`
├── requirements.txt
├── .env.example
├── .gitignore
├── CONTEXT.md
├── REGLAS.md
├── ARQUITECTURA.md
└── README.md
```

## Funcionalidades Principales
1. **Análisis de estructura:** Detectar carpetas, archivos principales y stack tecnológico automáticamente
2. **Detección de dependencias:** Leer `requirements.txt`, `package.json`, `pyproject.toml`, `pom.xml`
3. **Generación de README.md:** Con descripción, instalación, uso y estructura del proyecto
4. **Generación de ARCHITECTURE.md:** Con diagrama textual, flujo principal y decisiones técnicas
5. **Soporte local y remoto:** Aceptar ruta local `/path/to/repo` o URL `https://github.com/user/repo`
6. **Output enriquecido en terminal:** Progreso, colores y resumen final con Rich

## Variables de Entorno
```
GEMINI_API_KEY=          # API key de Google Gemini (gratuita en aistudio.google.com)
OUTPUT_DIR=./output      # Carpeta donde se guardan los .md generados
CLONE_TEMP_DIR=./tmp     # Carpeta temporal para clonar repos remotos
LOG_LEVEL=INFO           # DEBUG | INFO | WARNING | ERROR
```

## Decisiones de Diseño
- **Gemini sobre OpenAI:** La API de Gemini tiene tier gratuito generoso, lo que permite demos sin costo y facilita que cualquier equipo la replique.
- **Typer sobre Click/argparse:** Typer genera help automático, tiene mejor DX y type hints nativos.
- **Módulos separados analyzer/generator:** Permite testear el análisis independientemente de la generación; también facilita añadir nuevos generadores (ej: `CHANGELOG.md`) sin tocar el analizador.
- **AST parsing sobre regex:** El módulo `ast` de Python es más robusto y menos frágil que regex para detectar funciones, clases y decoradores de rutas.
- **Rich para output:** La terminal se convierte en parte de la demo — progreso visual y tablas hacen la herramienta más profesional para el Demo Day.

---

*Completa/actualiza este archivo conforme evoluciona el proyecto. Siempre referencíalo al pedir código a Copilot.*
