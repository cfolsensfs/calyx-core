#!/usr/bin/env bash
# Report card onto calyx/record. One row per log and ADR. No person score.
#
#   bash .calyx/core/tooling/calyx-report.sh
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "${SCRIPT_DIR}/calyx_report.py" "$@"
