# Arquitectura inferida — examples/sample_repo

## Diagrama textual
```text
Repositorio
 ├── Código fuente
 ├── Dependencias declaradas
 └── Pruebas (si existen)
```

Stack inferido: Python

## Diagrama Mermaid
```mermaid
flowchart LR
    root["Repositorio analizado"]
    hint0["Python"]
    root --> hint0
```

## Flujo principal documentado
1. Se identifica la estructura de carpetas y archivos relevantes.
2. Se leen manifiestos de dependencias (`requirements.txt`, `package.json`, etc.).
3. Se analizan módulos Python con `ast` para extraer símbolos y rutas.
4. Se documentan 2 rutas HTTP detectadas automáticamente.
5. Se sintetiza documentación en Markdown combinando heurísticas y narrativa LLM.

## Módulos destacados
src/main.py

## Decisiones técnicas
| Tema | Detalle |
| --- | --- |
| Decisiones técnicas | Se priorizó un análisis estructural (árbol de archivos, dependencias y patrones de rutas). La narrativa detallada requiere la API de Gemini o no estuvo disponible durante la generación. |
| Observabilidad | Basado en análisis estático; validar en runtime. |

## Árbol de directorios (extracto)
```text
sample_repo/
├── src
│   └── main.py
└── requirements.txt
```

---
_Este documento resume señales automáticas; complementa con decisiones humanas._
