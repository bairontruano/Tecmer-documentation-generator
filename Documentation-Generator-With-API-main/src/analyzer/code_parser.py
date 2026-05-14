from __future__ import annotations

import ast
from pathlib import Path

from src.analyzer.analysis_result import CodeModuleRecord
from src.utils.logger import get_logger

logger = get_logger(__name__)

_HTTP_ROUTE_VERBS = {"get", "post", "put", "patch", "delete", "options", "head", "route"}


def _decorator_endpoint_label(decorator: ast.expr) -> str | None:
    if not isinstance(decorator, ast.Call):
        return None
    func = decorator.func
    if not isinstance(func, ast.Attribute):
        return None
    verb = func.attr.lower()
    if verb not in _HTTP_ROUTE_VERBS:
        return None
    path_value = ""
    if decorator.args:
        first_arg = decorator.args[0]
        if isinstance(first_arg, ast.Constant) and isinstance(first_arg.value, str):
            path_value = first_arg.value
    return f"{verb.upper()} {path_value}".strip()


def _route_labels_from_function(
    function_node: ast.FunctionDef | ast.AsyncFunctionDef,
) -> list[str]:
    labels: list[str] = []
    for decorator in function_node.decorator_list:
        label = _decorator_endpoint_label(decorator)
        if label:
            labels.append(label)
    return labels


def _is_public_name(name: str) -> bool:
    return not name.startswith("_")


def _function_display_name(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str | None:
    if not _is_public_name(node.name):
        return None
    if isinstance(node, ast.AsyncFunctionDef):
        return f"async {node.name}"
    return node.name


class _PythonModuleVisitor(ast.NodeVisitor):
    def __init__(self) -> None:
        self.function_names: set[str] = set()
        self.class_names: set[str] = set()
        self.route_labels: set[str] = set()
        self._class_depth = 0

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        if _is_public_name(node.name):
            self.class_names.add(node.name)
        self._class_depth += 1
        self.generic_visit(node)
        self._class_depth -= 1

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._register_function(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._register_function(node)

    def _register_function(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        self.route_labels.update(_route_labels_from_function(node))
        if self._class_depth == 0:
            display = _function_display_name(node)
            if display:
                self.function_names.add(display)
        self.generic_visit(node)


def summarize_python_file(file_path: Path, repo_root: Path) -> CodeModuleRecord | None:
    try:
        source_text = file_path.read_text(encoding="utf-8")
    except OSError:
        logger.exception("Unable to read Python file %s", file_path)
        return None
    try:
        tree = ast.parse(source_text)
    except SyntaxError:
        logger.warning("Syntax error while parsing %s", file_path)
        return None
    visitor = _PythonModuleVisitor()
    visitor.visit(tree)
    relative_path = file_path.relative_to(repo_root).as_posix()
    line_total = len(source_text.splitlines())
    return CodeModuleRecord(
        module_path=relative_path,
        public_functions=sorted(visitor.function_names),
        classes=sorted(visitor.class_names),
        route_endpoints=sorted(visitor.route_labels),
        line_count=line_total,
    )


def _iter_python_files(repo_root: Path) -> list[Path]:
    files: list[Path] = []
    for candidate in repo_root.rglob("*.py"):
        if candidate.is_symlink():
            continue
        if not candidate.is_file():
            continue
        files.append(candidate)
    return sorted(files)


def scan_python_codebase(repo_root: Path) -> tuple[list[CodeModuleRecord], int, int]:
    modules: list[CodeModuleRecord] = []
    endpoint_total = 0
    repo_root = repo_root.resolve()
    for py_file in _iter_python_files(repo_root):
        summary = summarize_python_file(py_file, repo_root)
        if summary is None:
            continue
        modules.append(summary)
        endpoint_total += len(summary.route_endpoints)
    return modules, len(modules), endpoint_total
