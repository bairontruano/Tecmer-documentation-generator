from __future__ import annotations

from pathlib import Path

from src.analyzer.analysis_result import AnalysisResult
from src.analyzer.code_parser import scan_python_codebase
from src.analyzer.dependency_reader import collect_dependency_records, detect_test_framework_hints
from src.analyzer.repo_scanner import build_file_tree_lines, infer_stack_hints_from_files


def analyze_repository(repo_root: Path, source_label: str) -> AnalysisResult:
    resolved_root = repo_root.resolve()
    tree_lines = build_file_tree_lines(resolved_root)
    stack_hints = infer_stack_hints_from_files(resolved_root)
    dependency_records = collect_dependency_records(resolved_root)
    code_modules, python_total, endpoint_total = scan_python_codebase(resolved_root)
    test_hints = detect_test_framework_hints(resolved_root)
    return AnalysisResult(
        source_label=source_label,
        repository_root_display=str(resolved_root),
        file_tree_lines=tree_lines,
        stack_hints=stack_hints,
        dependencies=dependency_records,
        code_modules=code_modules,
        python_file_count=python_total,
        endpoint_count=endpoint_total,
        test_framework_hints=test_hints,
    )
