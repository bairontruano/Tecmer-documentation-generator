from __future__ import annotations

from src.analyzer.analysis_result import AnalysisResult


def _format_dependency_table(analysis: AnalysisResult) -> str:
    rows = [
        f"| {record.name} | {record.version or 'n/d'} | {record.source_file} |"
        for record in analysis.dependencies[:40]
    ]
    header = "| Dependencia | Versión | Origen |\n| --- | --- | --- |"
    if not rows:
        return "_No se detectaron archivos de dependencias conocidos._"
    return "\n".join([header, *rows])


def _format_endpoint_section(analysis: AnalysisResult) -> str:
    if analysis.endpoint_count == 0:
        return "_No se detectaron decoradores típicos de rutas HTTP._"
    lines = []
    for module in analysis.code_modules:
        for route in module.route_endpoints:
            lines.append(f"- `{module.module_path}` → {route}")
    return "\n".join(lines[:50])


def _format_project_tree(analysis: AnalysisResult) -> str:
    snippet = analysis.file_tree_lines[:60]
    return "\n".join(f"    {line}" for line in snippet)


def _readme_heading_and_description(
    analysis: AnalysisResult,
    llm_narratives: dict[str, str],
) -> list[str]:
    description = llm_narratives.get(
        "project_description",
        "Descripción generada automáticamente.",
    )
    return [
        f"# Documentación generada: {analysis.source_label}",
        "",
        "## Descripción",
        description,
        "",
    ]


def _readme_stack_and_tests(analysis: AnalysisResult) -> list[str]:
    stack_line = ", ".join(analysis.stack_hints) or "Sin inferencias claras"
    test_line = (
        ", ".join(analysis.test_framework_hints)
        if analysis.test_framework_hints
        else "No detectado"
    )
    return [
        "## Stack detectado",
        stack_line,
        "",
        "## Pruebas",
        test_line,
        "",
    ]


def _readme_intro_blocks(
    analysis: AnalysisResult,
    llm_narratives: dict[str, str],
) -> list[str]:
    return _readme_heading_and_description(analysis, llm_narratives) + _readme_stack_and_tests(
        analysis
    )


def _readme_guidance_blocks() -> list[str]:
    return [
        "## Instalación sugerida",
        "1. Clona el repositorio original.",
        "2. Instala dependencias según el gestor detectado (`pip`, `npm`, `mvn`, etc.).",
        "3. Configura variables de entorno requeridas por el proyecto.",
        "",
        "## Uso",
        "Consulta los scripts definidos en `package.json` o la documentación interna del repo.",
        "",
    ]


def _readme_evidence_blocks(analysis: AnalysisResult) -> list[str]:
    return [
        "## Estructura relevante",
        "```text",
        _format_project_tree(analysis),
        "```",
        "",
        "## Dependencias declaradas",
        _format_dependency_table(analysis),
        "",
        "## Endpoints / rutas detectadas",
        _format_endpoint_section(analysis),
        "",
        "---",
        f"_Generado automáticamente para `{analysis.repository_root_display}`._",
    ]


def build_readme_markdown(
    analysis: AnalysisResult,
    llm_narratives: dict[str, str],
) -> str:
    blocks = (
        _readme_intro_blocks(analysis, llm_narratives)
        + _readme_guidance_blocks()
        + _readme_evidence_blocks(analysis)
    )
    return "\n".join(blocks)
