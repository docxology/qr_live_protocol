# Versioning and releases

Use calendar versions (`YYYY.MM.DD`) for development. A planned changelog entry identifies a development version. Publish release notes and a date only when the release ships. Keep earlier tags and release identifiers unchanged.

The development version is `2026.12.29`.

The version must agree in `pyproject.toml` (or the package manifest), the package `__version__` when present, `CITATION.cff`, and the first version heading in `CHANGELOG.md`:

```bash
python scripts/check_versioning.py --root .
```

Keep an `Unreleased` section in `CHANGELOG.md`. Before a release, run the checks in [../verification.md](../verification.md), update the release note under `docs/releases/`, and tag only with maintainer authorization. Never move or delete tags or minted DOIs; DOI/Zenodo actions require explicit maintainer approval.
