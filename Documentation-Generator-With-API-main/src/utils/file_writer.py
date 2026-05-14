from __future__ import annotations

from pathlib import Path

from src.utils.logger import get_logger

logger = get_logger(__name__)


def write_markdown_documents(
    output_directory: Path,
    readme_content: str,
    architecture_content: str,
) -> None:
    try:
        output_directory.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        logger.exception("Cannot create output directory %s", output_directory)
        raise RuntimeError("No se pudo crear el directorio de salida.") from exc
    readme_path = output_directory / "README.md"
    architecture_path = output_directory / "ARCHITECTURE.md"
    try:
        readme_path.write_text(readme_content, encoding="utf-8")
        architecture_path.write_text(architecture_content, encoding="utf-8")
    except OSError as exc:
        logger.exception("Failed writing markdown files")
        raise RuntimeError("No se pudieron escribir los archivos Markdown.") from exc
