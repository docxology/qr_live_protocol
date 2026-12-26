# Testing

The test suite is part of the tracked source and should run offline with real files or deterministic fixtures.

```bash
uv sync --locked --extra dev
uv run --no-sync python -m pytest --no-cov
```

## Related gates

```bash
uv run --no-sync ruff check src tests && uv run --no-sync mypy src
uv run python main.py --help
```

See [../verification.md](../verification.md) for expected scope and
[../manuscript/README.md](../manuscript/README.md) for manuscript checks.
