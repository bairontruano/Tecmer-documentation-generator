from pathlib import Path

from src.analyzer.dependency_reader import (
    collect_dependency_records,
    read_package_json,
    read_requirements_txt,
)


def test_read_requirements_txt_parses_versions(tmp_path: Path) -> None:
    requirements_file = tmp_path / "requirements.txt"
    requirements_file.write_text("requests==2.31.0\n# comment\npytest>=7\n", encoding="utf-8")
    records = read_requirements_txt(requirements_file)
    names = {record.name: record.version for record in records}
    assert names["requests"] == "2.31.0"
    assert names["pytest"] == "7"


def test_read_package_json_merges_sections(tmp_path: Path) -> None:
    package_file = tmp_path / "package.json"
    package_file.write_text(
        '{"dependencies":{"react":"18.0.0"},"devDependencies":{"vite":"5.0.0"}}',
        encoding="utf-8",
    )
    records = read_package_json(package_file)
    names = {record.name: record.version for record in records}
    assert names["react"] == "18.0.0"
    assert names["vite"] == "5.0.0"


def test_collect_dependency_records_detects_manifests(tmp_path: Path) -> None:
    (tmp_path / "requirements.txt").write_text("httpx==0.27.0\n", encoding="utf-8")
    records = collect_dependency_records(tmp_path)
    assert any(record.name == "httpx" for record in records)
