# Render the technical note

The [technical note](manuscript/README.md) uses the pinned external
[Template](https://github.com/docxology/template) engine to build PDF and
HTML. Install uv, Pandoc with a compatible `pandoc-crossref`, and XeLaTeX
with its packages. QRLP supports Python 3.11 or newer and `uv sync` in the
QRLP checkout uses its development version pin. The separate Template
environment in this recipe uses Python 3.14.

Start in the root of a clean, committed QRLP checkout named
`qr_live_protocol`. Use a dedicated checkout if you need to preserve
previous render outputs. Run the [offline walkthrough](OFFLINE.md) in that
checkout first. It writes `output/figures/offline-example.png`. The render
also copies the tracked registry into `output/figures/` and writes results
under `output/` in the QRLP checkout. Use an unused location for the
Template checkout.

```sh
(
set -eu
QRLP_ROOT="$(pwd -P)"
TEMPLATE_ROOT="$QRLP_ROOT/../qrlp-render-template"
test -s output/figures/offline-example.png
git clone https://github.com/docxology/template.git "$TEMPLATE_ROOT"
git -C "$TEMPLATE_ROOT" switch --detach 87704feae0a4490ef7dad9c931d268e8c30273c2
cp docs/manuscript/figure_registry.json output/figures/figure_registry.json

cd "$TEMPLATE_ROOT"
uv sync --locked --no-dev --python 3.14
mkdir -p projects/working
ln -s "$QRLP_ROOT" projects/working/qr_live_protocol
uv run --no-sync python scripts/pipeline/stage_03_render.py --project working/qr_live_protocol --skip-manuscript-hydration
uv run --no-sync python scripts/pipeline/stage_04_validate.py --project working/qr_live_protocol
)
```

Stage 03 renders the tracked manuscript and generated figure. The
`--skip-manuscript-hydration` flag skips Template's manuscript-variable
preparation step. This recipe uses the tracked paper configuration
directly. Stage 04 runs separately and still checks the rendered outputs.

Read the combined PDF at `output/pdf/qr_live_protocol_combined.pdf` and
the combined HTML at `output/web/index.html` in the QRLP checkout. Review
`output/reports/validation_report.json` for the check results and
`output/reports/rendered_provenance.json` for the source and output records.
