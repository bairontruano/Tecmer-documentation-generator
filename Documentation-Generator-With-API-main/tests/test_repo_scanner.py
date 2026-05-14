from pathlib import Path

from src.analyzer.repo_scanner import (
    build_file_tree_lines,
    infer_stack_hints_from_files,
    is_https_github_repository_url,
)


def test_is_https_github_repository_url_accepts_project_urls() -> None:
    assert is_https_github_repository_url("https://github.com/octocat/Hello-World")


def test_is_https_github_repository_url_rejects_non_github() -> None:
    assert not is_https_github_repository_url("https://gitlab.com/foo/bar")


def test_infer_stack_hints_detects_python_files(tmp_path: Path) -> None:
    module = tmp_path / "service.py"
    module.write_text("print('hi')\n", encoding="utf-8")
    hints = infer_stack_hints_from_files(tmp_path)
    assert "Python" in hints


def test_build_file_tree_lines_respects_depth(tmp_path: Path) -> None:
    nested = tmp_path / "pkg" / "inner"
    nested.mkdir(parents=True)
    (nested / "module.py").write_text("x=1\n", encoding="utf-8")
    lines = build_file_tree_lines(tmp_path, max_depth=2)
    joined = "\n".join(lines)
    assert "pkg" in joined
