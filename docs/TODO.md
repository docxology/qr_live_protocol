# QRLP project backlog

Use the [changelog](../CHANGELOG.md) for release history and
[contributing guide](CONTRIBUTING.md#testing) for the current test command.
The package version is declared in [pyproject.toml](../pyproject.toml).
Check the version with `python setup.py --version` or `qrlp --version`.
The [security policy](../SECURITY.md) explains how to report a vulnerability.

The dated maintenance notes and previous checklist are available in the
[historical backlog snapshot](https://github.com/docxology/qr_live_protocol/blob/713c7162638399f5d1dfa95c34e3b6ef895ae5e4/docs/TODO.md).

## Minor Improvements

### Documentation
- [ ] Add a reproducible CI job for the in-process benchmark described in the
      [optical delivery guide](OPTICAL_DELIVERY.md).
- [ ] Add a "key rotation runbook" (rotate → archive → trust store → verify).

### Typing & Tooling
- [ ] Run `mypy --strict` and address the reported type errors.
- [ ] Add more typing annotations to `examples/` and `run_all.py`.

### CLI Formatting
- [ ] Add `--no-color`/`--plain` output flag for script-friendly CLI.
- [ ] Consistent `--json-output` envelope for all status/health commands.

---

## Medium Improvements

### Key Rotation & Key Lifecycle
- [ ] Add `qrlp keys list --archived` and `qrlp keys restore <key_id>`.
- [ ] Add scheduled/automated rotation policy (age- or usage-based) + CLI `keys
      policy`.
- [ ] Add trust-store diff/merge command for multi-verifier deployments.

### Stream & Transport Resilience
- [ ] Surface partial-failure counts from `batch_generate_qr_async` (not just
      successful subset).
- [ ] Add jitter + burst (correlated loss) models to `OpticalChannelModel`.
- [ ] Add adaptive retransmission: derive `retransmission_window` from live
      loss statistics instead of a fixed config.
- [ ] Add reconnect/backoff handling for WebSocket drops in `web_server.py`.

### Benchmarks
- [ ] Add a `qrlp benchmark-live` that runs the full simulator headlessly and
      writes a CSV/JSON report to a file.
- [ ] Add multi-client WebSocket benchmark (simulated N socket clients).
- [ ] Add a decode-side benchmark using real QR readability checks when
      `pyzbar`/`cv2` are installed.

---

## Major Improvements

### Optical Delivery & Recovery
- [ ] **Fault-tolerant frame recovery with parity/ECC** — add XOR parity frames
      so a single lost frame within a group is reconstructible, not just
      re-requested.
- [ ] Payload compression (zlib/gzip) before encoding to raise usable payload
      per frame / reduce chunk count.
- [ ] QR payload versioning + on-chain content commitment.
- [ ] ECDH-based QR payload encryption and multi-signature payloads.

### Live Engineering
- [ ] Wire throughput controller + frame recovery into `async_core`/`core`
      production loops (opt-in), not just the simulator.
- [ ] OBS / browser-source optimized renderer with higher fps.
- [ ] Native mobile scanner SDK and GPU-accelerated encode path.

### Platform & Operations
- [ ] Docker container with health check; systemd unit; Kubernetes manifest.
- [ ] Add a coverage threshold to the [CI workflow](../.github/workflows/ci.yml).
      CI already runs Ruff (including import sorting), mypy, and pytest with `--no-cov`.
- [ ] Prometheus metrics endpoint + OpenTelemetry tracing.
- [ ] SQLite-backed key store, audit logging, and multi-tenancy.
- [ ] Flask → FastAPI migration and `requests` → `httpx` replacement.

---

## Security Backlog
- [ ] Add Python dependency vulnerability checks and code scanning.
      [Dependabot](../.github/dependabot.yml) already checks for GitHub Actions
      updates weekly.
- [ ] Add QR revocation + decentralized identity (DIDs / verifiable credentials).
