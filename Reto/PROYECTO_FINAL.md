# Proyecto Final - Demo Day (Sesión 5)

### Reto 4: "Documentation Generator"

**Objetivo:** Construir una herramienta que analice un repositorio de código y genere automáticamente documentación de calidad (`ARCHITECTURE.md` + `README.md`).

**¿Qué debe hacer?**
- Recibir la ruta de un repositorio (o URL de GitHub)
- Analizar la estructura, archivos, dependencias y código
- Generar documentación en formato markdown que sea realmente útil

**Funcionalidades obligatorias:**
| # | Funcionalidad | Descripción |
|---|--------------|-------------|
| 1 | Análisis de estructura | Detectar carpetas, archivos principales, stack tecnológico |
| 2 | Detección de dependencias | Leer `package.json`, `requirements.txt`, `pyproject.toml`, etc. |
| 3 | Generación de README.md | Con: descripción, instalación, uso, estructura del proyecto |
| 4 | Generación de ARCHITECTURE.md | Con: diagrama textual, flujo principal, decisiones técnicas |
| 5 | Output en markdown | Archivos `.md` bien formateados y legibles |

**Funcionalidades extras (puntos adicionales):**
- Detección de endpoints/rutas automáticamente
- Análisis de tests (cobertura, frameworks)
- Generación de diagrama Mermaid

**Stack sugerido:** Python + Click/Typer + AST parsing + LLM API (Gemini/OpenAI) para texto descriptivo

**Entregable:**
- Repo con la herramienta funcional
- `CONTEXT.md` + `REGLAS.md` + `ARQUITECTURA.md` completos
- Al menos 1 repositorio de ejemplo para probar la herramienta
- README con instrucciones de uso
- Los archivos `.md` generados como ejemplo

**Ejemplo de uso esperado:**
```bash
python docgen.py https://github.com/usuario/repositorio-ejemplo

✅ Analizando repositorio...
✅ Detectado: Python + FastAPI + SQLite
✅ 12 archivos, 3 endpoints, 5 dependencias
✅ README.md generado
✅ ARCHITECTURE.md generado
```

---

*Proyecto Final — IA for Devs — Universidad Javeriana Cali 2026-1*
