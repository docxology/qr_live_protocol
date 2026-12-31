"""Exercise the release gate against real package layouts without importing them."""

from pathlib import Path

from scripts.check_versioning import main, package_version


def test_release_gate_checks_the_src_package(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text('[project]\nversion = "1.2.3"\n', encoding="utf-8")
    (tmp_path / "CITATION.cff").write_text(
        "title: Example\nauthors:\n  - name: Example\nlicense: MIT\n"
        "repository-code: https://example.org/project\nversion: 1.2.3\n",
        encoding="utf-8",
    )
    (tmp_path / "CHANGELOG.md").write_text("## Unreleased\n\n## [1.2.3]\n", encoding="utf-8")
    src = tmp_path / "src"
    nested = src / "child"
    nested.mkdir(parents=True)
    (nested / "__init__.py").write_text('__version__ = "1.2.3"\n', encoding="utf-8")
    init = src / "__init__.py"
    args = ["--root", str(tmp_path)]

    init.write_text('__version__ = "1.2.3"\n', encoding="utf-8")
    assert package_version(tmp_path) == ("src", "1.2.3")
    assert main(args) == 0

    init.write_text('__version__ = "9.9.9"\n', encoding="utf-8")
    assert main(args) == 1
    assert main([*args, "--package", "child"]) == 0

    init.write_text("", encoding="utf-8")
    assert main(args) == 1


def test_src_directory_can_still_be_a_package_container(tmp_path: Path) -> None:
    package = tmp_path / "src" / "example"
    package.mkdir(parents=True)
    (package / "__init__.py").write_text('__version__ = "1.2.3"\n', encoding="utf-8")
    assert package_version(tmp_path) == ("example", "1.2.3")
