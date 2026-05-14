from __future__ import annotations

import os
import uuid
from pathlib import Path

import typer
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table

load_dotenv()

from src.analyzer.analyze import analyze_repository
from src.analyzer.repo_scanner import (
    clone_github_repository,
    is_https_github_repository_url,
    remove_directory_if_exists,
)
from src.generator.architecture_generator import build_architecture_markdown
from src.generator.llm_client import fetch_llm_narratives
from src.generator.readme_generator import build_readme_markdown
from src.utils.file_writer import write_markdown_documents
from src.utils.logger import get_logger

logger = get_logger(__name__)
console = Console()


def resolve_output_directory(output: Path | None) -> Path:
    if output is not None:
        return output.expanduser().resolve()
    return Path(os.getenv("OUTPUT_DIR", "./output")).expanduser().resolve()


def acquire_repository_paths(repo_argument: str) -> tuple[Path, str, Path | None]:
    trimmed = repo_argument.strip()
    if is_https_github_repository_url(trimmed):
        base_tmp = Path(os.getenv("CLONE_TEMP_DIR", "./tmp")).resolve()
        base_tmp.mkdir(parents=True, exist_ok=True)
        temp_dir = base_tmp / f"clone-{uuid.uuid4().hex}"
        clone_github_repository(trimmed, temp_dir)
        return temp_dir, trimmed, temp_dir
    local_path = Path(trimmed).expanduser().resolve()
    if not local_path.exists() or not local_path.is_dir():
        raise ValueError("La ruta local no existe o no es un directorio valido.")
    return local_path, str(local_path), None


def run_documentation_pipeline(
    repository_root: Path,
    source_label: str,
    output_directory: Path,
) -> None:
    analysis_snapshot = analyze_repository(repository_root, source_label)
    llm_narratives = fetch_llm_narratives(analysis_snapshot)
    readme_document = build_readme_markdown(analysis_snapshot, llm_narratives)
    architecture_document = build_architecture_markdown(
        analysis_snapshot,
        llm_narratives,
    )
    write_markdown_documents(output_directory, readme_document, architecture_document)
    _render_success_table(analysis_snapshot, output_directory)


def _render_success_table(analysis_snapshot, output_directory: Path) -> None:
    table = Table(title="Resumen de generacion")
    table.add_column("Indicador", style="cyan", no_wrap=True)
    table.add_column("Valor", style="white")
    table.add_row("README.md", str(output_directory / "README.md"))
    table.add_row("ARCHITECTURE.md", str(output_directory / "ARCHITECTURE.md"))
    table.add_row("Stack detectado", ", ".join(analysis_snapshot.stack_hints) or "n/d")
    table.add_row("Dependencias", str(len(analysis_snapshot.dependencies)))
    table.add_row("Modulos Python", str(analysis_snapshot.python_file_count))
    table.add_row("Endpoints", str(analysis_snapshot.endpoint_count))
    console.print(table)


def generate(
    repo: str = typer.Argument(..., help="Ruta local o URL https://github.com/.../repo.git"),
    output: Path | None = typer.Option(
        None,
        "--output",
        "-o",
        help="Directorio de salida para README.md y ARCHITECTURE.md",
    ),
) -> None:
    temporary_clone_dir: Path | None = None
    try:
        repository_root, source_label, temporary_clone_dir = acquire_repository_paths(repo)
        output_directory = resolve_output_directory(output)
        console.print("[cyan]Analizando repositorio...")
        run_documentation_pipeline(repository_root, source_label, output_directory)
    except ValueError as user_error:
        console.print(f"[red]{user_error}")
        raise typer.Exit(code=1) from user_error
    except RuntimeError as runtime_error:
        console.print(f"[red]{runtime_error}")
        raise typer.Exit(code=1) from runtime_error
    except Exception:
        logger.exception("Fallo inesperado generando documentacion")
        console.print("[red]Ocurrio un error inesperado. Revisa los logs internos.")
        raise typer.Exit(code=1)
    finally:
        if temporary_clone_dir is not None:
            remove_directory_if_exists(temporary_clone_dir)


if __name__ == "__main__":
    typer.run(generate)
