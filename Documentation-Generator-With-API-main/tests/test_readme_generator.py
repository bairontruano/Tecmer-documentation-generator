from src.analyzer.analysis_result import AnalysisResult, CodeModuleRecord, DependencyRecord
from src.generator.readme_generator import build_readme_markdown


def test_build_readme_markdown_contains_core_sections() -> None:
    analysis = AnalysisResult(
        source_label="fixture",
        repository_root_display="/tmp/fixture",
        file_tree_lines=["root/", " └── app.py"],
        stack_hints=["Python"],
        dependencies=[
            DependencyRecord(name="httpx", version="0.27.0", source_file="requirements.txt")
        ],
        code_modules=[
            CodeModuleRecord(
                module_path="app.py",
                public_functions=["read_demo"],
                classes=[],
                route_endpoints=["GET /demo"],
                line_count=12,
            )
        ],
        python_file_count=1,
        endpoint_count=1,
        test_framework_hints=["pytest"],
    )
    narratives = {
        "project_description": "Proyecto de prueba.",
        "technical_rationale": "Se prioriza simplicidad.",
    }
    markdown = build_readme_markdown(analysis, narratives)
    assert "Proyecto de prueba" in markdown
    assert "httpx" in markdown
    assert "GET /demo" in markdown
