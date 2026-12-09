#!/usr/bin/env bash
# Regenerate the committed Redis UI sample from the offline demo.
#
#   bash tooling/calyx-demo-sample.sh
#   make demo-sample
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CORE="$(cd "$SCRIPT_DIR/.." && pwd)"
WORK="$(mktemp -d)"
cleanup() { rm -rf "$WORK"; }
trap cleanup EXIT

export CALYX_DEMO_DIR="$WORK"
export CALYX_DEMO_NOW="${CALYX_DEMO_NOW:-2026-07-03}"
bash "$SCRIPT_DIR/calyx-demo.sh" --no-open

SRC="$WORK/.calyx/reasoning/reports/ui/index.html"
mkdir -p "$CORE/examples/demo-walkthrough/ui" "$CORE/demo/sample"
cp "$SRC" "$CORE/examples/demo-walkthrough/ui/index.html"
cp "$SRC" "$CORE/demo/sample/index.html"
echo "Wrote examples/demo-walkthrough/ui/index.html"
echo "Wrote demo/sample/index.html"
