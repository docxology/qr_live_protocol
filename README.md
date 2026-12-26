# QR Live Protocol

QRLP generates rotating QR codes for livestream overlays and recorded releases.
A verifier can check freshness and authenticate signed payload bytes with a
trusted issuer key. Those checks describe the QR payload.

Install the locked package with Python 3.11 or newer and uv:

```sh
uv sync --locked
```

Start at the [documentation index](docs/INDEX.md). Use the
[offline walkthrough](docs/OFFLINE.md) to generate and verify a QR with
temporary local keys, or the [streaming guide](docs/STREAMING.md) to set up an
OBS Browser Source. The [technical note](docs/manuscript/README.md) records
what the offline example establishes.

Code is licensed under [MIT](LICENSE). Documentation and the technical note are
licensed under [CC BY 4.0](LICENSE-CONTENT.md).

## Testing and verification

Run the test suite with `uv run --locked python -m pytest`; see
[docs/verification.md](docs/verification.md) for the full verification commands
and the lint/type gates. Manuscript validation is described in
[docs/manuscript/README.md](docs/manuscript/README.md).

## Citation

Cite QR Live Protocol using the metadata in [CITATION.cff](CITATION.cff). The
code is MIT-licensed and the documentation and technical note are CC BY 4.0;
see [LICENSE](LICENSE) and [LICENSE-CONTENT.md](LICENSE-CONTENT.md).
