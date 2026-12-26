# Getting started

QR Live Protocol generates rotating, verifiable QR overlays for livestreams and recorded releases, with freshness checks and signed payload verification for trusted issuer keys.

## Setup

```bash
uv sync --locked --extra dev
```

## First checks

```bash
uv run --no-sync python -m pytest --no-cov
```

Read [../verification.md](../verification.md) for every gate and what it proves, [../repository-standard.md](../repository-standard.md) for the repository contract, and the [documentation index](../documentation-index.md) for all documents.
