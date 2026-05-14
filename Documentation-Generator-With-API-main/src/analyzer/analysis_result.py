from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class DependencyRecord:
    name: str
    version: str | None
    source_file: str


@dataclass
class CodeModuleRecord:
    module_path: str
    public_functions: list[str]
    classes: list[str]
    route_endpoints: list[str]
    line_count: int


@dataclass
class AnalysisResult:
    source_label: str
    repository_root_display: str
    file_tree_lines: list[str]
    stack_hints: list[str]
    dependencies: list[DependencyRecord]
    code_modules: list[CodeModuleRecord]
    python_file_count: int
    endpoint_count: int
    test_framework_hints: list[str] = field(default_factory=list)
