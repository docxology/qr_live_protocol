# QR Live Protocol manuscript maintenance

Use the [manuscript index](README.md) and the [documentation guide](../AGENTS.md).
Keep the [trust model](01_trust.md), [offline example](02_offline.md), and
[interpretation](03_limits.md) aligned. The fictional issuer example binds the
verified JSON bytes to a registered public key. Freshness depends on the
verifier's local clock and policy. Keep claims about camera decoding, external
timestamp attestation, and stream-wide authenticity outside the example's result.

The [offline walkthrough](../OFFLINE.md) owns the figure and its evidence.
Retain the offline settings and separate issuer and verifier roles. Follow the
walkthrough's success criteria before using its PNG, and keep only the figure
for rendering. A fresh example may produce different image bytes. Keep the
[registry](figure_registry.json) aligned with the filename, label, and alt text
in the offline example.

Follow the [pinned render recipe](../RENDERING.md) for PDF and HTML. Read the
[archive status](../archive/manuscript-status.md) for historical scope. Review
the rendered figure and references, then check validation and provenance under
`output/reports/` for the actual source and figure used.
