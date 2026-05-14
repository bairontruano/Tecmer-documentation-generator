from __future__ import annotations

import shutil
from pathlib import Path
from urllib.parse import urlparse

from git import GitCommandError, Repo

from src.utils.logger import get_logger

logger = get_logger(__name__)

_EXTENSION_STACK_MAP: dict[str, str] = {
    ".py": "Python",
    ".js": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript (React)",
    ".jsx": "JavaScript (React)",
    ".java": "Java",
    ".kt": "Kotlin",
    ".go": "Go",
    ".rs": "Rust",
    ".cs": "C#",
    ".rb": "Ruby",
    ".php": "PHP",
    ".sql": "SQL",
    ".html": "HTML",
    ".css": "CSS",
    ".scss": "SCSS",
    ".json": "JSON data",
    ".yaml": "YAML",
    ".yml": "YAML",
    ".toml": "TOML",
    ".xml": "XML",
    ".md": "Markdown",
}


def is_https_github_repository_url(url: str) -> bool:
    parsed = urlparse(url.strip())
    host = (parsed.hostname or "").lower()
    path_has_repo = bool(parsed.path and len(parsed.path.strip("/").split("/")) >= 2)
    return parsed.scheme == "https" and host == "github.com" and path_has_repo


def clone_github_repository(url: str, destination: Path) -> None:
    destination.mkdir(parents=True, exist_ok=True)
    try:
        Repo.clone_from(url, destination, depth=1, no_single_branch=True)
    except GitCommandError as exc:
        logger.exception("Git clone failed for %s", url)
        raise RuntimeError("No se pudo clonar el repositorio remoto.") from exc


def remove_directory_if_exists(path: Path) -> None:
    if not path.exists():
        return
    try:
        shutil.rmtree(path, ignore_errors=False)
    except OSError as exc:
        logger.exception("Failed to remove temp directory %s", path)
        raise RuntimeError("No se pudo limpiar el directorio temporal.") from exc


def _walk_paths_skipping_symlinks(root: Path) -> list[Path]:
    collected: list[Path] = []
    for candidate in root.rglob("*"):
        try:
            if candidate.is_symlink():
                continue
            if candidate.is_file():
                collected.append(candidate)
        except OSError:
            logger.warning("Skipping unreadable path: %s", candidate)
    return collected


def infer_stack_hints_from_files(root: Path) -> list[str]:
    hints: set[str] = set()
    for file_path in _walk_paths_skipping_symlinks(root):
        suffix = file_path.suffix.lower()
        label = _EXTENSION_STACK_MAP.get(suffix)
        if label:
            hints.add(label)
    return sorted(hints)


def build_file_tree_lines(root: Path, max_depth: int = 4) -> list[str]:
    lines: list[str] = []
    root = root.resolve()

    def walk(current: Path, prefix: str, depth: int) -> None:
        if depth > max_depth:
            lines.append(f"{prefix}… (profundidad omitida)")
            return
        try:
            entries = sorted(
                [p for p in current.iterdir() if not p.is_symlink()],
                key=lambda p: (not p.is_dir(), p.name.lower()),
            )
        except OSError:
            lines.append(f"{prefix}[inaccesible]")
            return
        for index, entry in enumerate(entries):
            connector = "└── " if index == len(entries) - 1 else "├── "
            lines.append(f"{prefix}{connector}{entry.name}")
            if entry.is_dir():
                extension = "    " if index == len(entries) - 1 else "│   "
                walk(entry, prefix + extension, depth + 1)

    lines.append(root.name + "/")
    walk(root, "", 1)
    return lines
