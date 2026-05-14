from __future__ import annotations

from src.analyzer.analysis_result import AnalysisResult


def _ascii_overview(analysis: AnalysisResult) -> str:
    stack = ", ".join(analysis.stack_hints) or "sin datos"
    return "\n".join(
        [
            "```text",
            "Repositorio",
            " ├── Código fuente",
            " ├── Dependencias declaradas",
            " └── Pruebas (si existen)",
            "```",
            "",
            f"Stack inferido: {stack}",
        ]
    )


def _mermaid_overview(analysis: AnalysisResult) -> str:
    hints = analysis.stack_hints[:6] or ["Componente desconocido"]
    nodes = "\n".join(f'    hint{i}["{label}"]' for i, label in enumerate(hints))
    links = "\n".join(f"    root --> hint{i}" for i in range(len(hints)))
    return "\n".join(
        [
            "```mermaid",
            "flowchart LR",
            '    root["Repositorio analizado"]',
            nodes,
            links,
            "```",
        ]
    )


def _numbered_flow(analysis: AnalysisResult) -> str:
    steps = [
        "Se identifica la estructura de carpetas y archivos relevantes.",
        "Se leen manifiestos de dependencias (`requirements.txt`, `package.json`, etc.).",
        "Se analizan módulos Python con `ast` para extraer símbolos y rutas.",
        "Se sintetiza documentación en Markdown combinando heurísticas y narrativa LLM.",
    ]
    if analysis.endpoint_count:
        steps.insert(
            3,
            f"Se documentan {analysis.endpoint_count} rutas HTTP detectadas automáticamente.",
        )
    return "\n".join(f"{index + 1}. {text}" for index, text in enumerate(steps))


def _decision_section(llm_narratives: dict[str, str]) -> str:
    rationale = llm_narratives.get(
        "technical_rationale",
        "No hay narrativa técnica disponible.",
    )
    return "\n".join(
        [
            "| Tema | Detalle |",
            "| --- | --- |",
            f"| Decisiones técnicas | {rationale} |",
            "| Observabilidad | Basado en análisis estático; validar en runtime. |",
        ]
    )


def _architecture_intro_blocks(analysis: AnalysisResult) -> list[str]:
    return [
        f"# Arquitectura inferida — {analysis.source_label}",
        "",
        "## Diagrama textual",
        _ascii_overview(analysis),
        "",
        "## Diagrama Mermaid",
        _mermaid_overview(analysis),
        "",
        "## Flujo principal documentado",
        _numbered_flow(analysis),
        "",
    ]


def _architecture_detail_blocks(
    analysis: AnalysisResult,
    llm_narratives: dict[str, str],
) -> list[str]:
    module_sample = ", ".join(module.module_path for module in analysis.code_modules[:8])
    module_line = module_sample or "Sin módulos Python públicos"
    return [
        "## Módulos destacados",
        module_line,
        "",
        "## Decisiones técnicas",
        _decision_section(llm_narratives),
        "",
        "## Árbol de directorios (extracto)",
        "```text",
        "\n".join(analysis.file_tree_lines[:80]),
        "```",
        "",
        "---",
        "_Este documento resume señales automáticas; complementa con decisiones humanas._",
    ]


def build_architecture_markdown(
    analysis: AnalysisResult,
    llm_narratives: dict[str, str],
) -> str:
    sections = _architecture_intro_blocks(analysis) + _architecture_detail_blocks(
        analysis,
        llm_narratives,
    )
    return "\n".join(sections)
