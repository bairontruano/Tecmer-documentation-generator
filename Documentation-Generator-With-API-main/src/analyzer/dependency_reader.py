from __future__ import annotations

import json
import tomllib
import xml.etree.ElementTree as ET
from pathlib import Path

from src.analyzer.analysis_result import DependencyRecord
from src.utils.logger import get_logger

logger = get_logger(__name__)


def _read_text_file(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        logger.exception("Failed reading %s", path)
        return None


def _parse_requirements_line(raw_line: str) -> tuple[str, str | None] | None:
    line = raw_line.split("#", 1)[0].strip()
    if not line or line.startswith("-"):
        return None
    separators = ("==", ">=", "<=", "~=", "!=", ">", "<")
    name = line
    version: str | None = None
    for marker in separators:
        if marker in line:
            name, _, rest = line.partition(marker)
            version = rest.strip()
            break
    name = name.strip()
    if not name:
        return None
    extras_split = name.split("[", 1)[0]
    return extras_split, version


def read_requirements_txt(file_path: Path) -> list[DependencyRecord]:
    content = _read_text_file(file_path)
    if content is None:
        return []
    records: list[DependencyRecord] = []
    for raw_line in content.splitlines():
        parsed = _parse_requirements_line(raw_line)
        if parsed is None:
            continue
        dependency_name, version = parsed
        records.append(
            DependencyRecord(
                name=dependency_name,
                version=version,
                source_file=str(file_path.name),
            )
        )
    return records


def read_package_json(file_path: Path) -> list[DependencyRecord]:
    content = _read_text_file(file_path)
    if content is None:
        return []
    try:
        payload = json.loads(content)
    except json.JSONDecodeError:
        logger.warning("Invalid JSON in %s", file_path)
        return []
    combined: dict[str, str] = {}
    for section in ("dependencies", "devDependencies", "peerDependencies"):
        block = payload.get(section)
        if isinstance(block, dict):
            combined.update({str(k): str(v) for k, v in block.items()})
    return [
        DependencyRecord(name=name, version=version, source_file=file_path.name)
        for name, version in sorted(combined.items())
    ]


def _append_project_dependencies(
    records: list[DependencyRecord],
    dependencies: object,
    source_name: str,
) -> None:
    if not isinstance(dependencies, list):
        return
    for entry in dependencies:
        parsed = _parse_requirements_line(str(entry))
        if parsed is None:
            continue
        name, version = parsed
        records.append(
            DependencyRecord(name=name, version=version, source_file=source_name)
        )


def _append_optional_dependency_groups(
    records: list[DependencyRecord],
    optional: object,
    source_name: str,
) -> None:
    if not isinstance(optional, dict):
        return
    for group, items in optional.items():
        if not isinstance(items, list):
            continue
        for entry in items:
            parsed = _parse_requirements_line(str(entry))
            if parsed is None:
                continue
            name, version = parsed
            records.append(
                DependencyRecord(
                    name=f"{name} [{group}]",
                    version=version,
                    source_file=source_name,
                )
            )


def read_pyproject_toml(file_path: Path) -> list[DependencyRecord]:
    content = _read_text_file(file_path)
    if content is None:
        return []
    try:
        data = tomllib.loads(content)
    except tomllib.TOMLDecodeError:
        logger.warning("Invalid TOML in %s", file_path)
        return []
    project = data.get("project", {})
    deps = project.get("dependencies", []) if isinstance(project, dict) else []
    optional = project.get("optional-dependencies", {})
    records: list[DependencyRecord] = []
    _append_project_dependencies(records, deps, file_path.name)
    _append_optional_dependency_groups(records, optional, file_path.name)
    return records


def _xml_local_name(tag: str) -> str:
    if "}" in tag:
        return tag.rsplit("}", 1)[-1]
    return tag


def _child_text(parent: ET.Element, local: str) -> str | None:
    for child in parent:
        if _xml_local_name(child.tag) == local:
            return (child.text or "").strip() or None
    return None


def read_pom_xml(file_path: Path) -> list[DependencyRecord]:
    content = _read_text_file(file_path)
    if content is None:
        return []
    try:
        root = ET.fromstring(content)
    except ET.ParseError:
        logger.warning("Invalid XML in %s", file_path)
        return []
    records: list[DependencyRecord] = []
    for node in root.iter():
        if _xml_local_name(node.tag) != "dependency":
            continue
        artifact = _child_text(node, "artifactId")
        if not artifact:
            continue
        version_text = _child_text(node, "version")
        records.append(
            DependencyRecord(
                name=artifact,
                version=version_text,
                source_file=file_path.name,
            )
        )
    return records


def collect_dependency_records(repo_root: Path) -> list[DependencyRecord]:
    readers = {
        "requirements.txt": read_requirements_txt,
        "package.json": read_package_json,
        "pyproject.toml": read_pyproject_toml,
        "pom.xml": read_pom_xml,
    }
    aggregated: list[DependencyRecord] = []
    for filename, reader in readers.items():
        candidate = repo_root / filename
        if candidate.is_file() and not candidate.is_symlink():
            aggregated.extend(reader(candidate))
    return aggregated


def detect_test_framework_hints(repo_root: Path) -> list[str]:
    hints: list[str] = []
    package_json = repo_root / "package.json"
    if package_json.is_file() and not package_json.is_symlink():
        text = _read_text_file(package_json)
        if text and "jest" in text.lower():
            hints.append("Jest")
        if text and "vitest" in text.lower():
            hints.append("Vitest")
        if text and "mocha" in text.lower():
            hints.append("Mocha")
    requirements = repo_root / "requirements.txt"
    if requirements.is_file() and not requirements.is_symlink():
        text = _read_text_file(requirements) or ""
        lowered = text.lower()
        if "pytest" in lowered:
            hints.append("pytest")
        if "unittest" in lowered:
            hints.append("unittest")
    pyproject = repo_root / "pyproject.toml"
    if pyproject.is_file() and not pyproject.is_symlink():
        text = _read_text_file(pyproject) or ""
        if "pytest" in text.lower():
            hints.append("pytest")
    pom = repo_root / "pom.xml"
    if pom.is_file() and not pom.is_symlink():
        text = _read_text_file(pom) or ""
        if "junit" in text.lower():
            hints.append("JUnit")
    return sorted(set(hints))
