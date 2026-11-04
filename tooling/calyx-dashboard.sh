#!/usr/bin/env bash
# Dashboard onto calyx/record. One page, grouped by thread. No person score.
#
#   bash .calyx/core/tooling/calyx-dashboard.sh
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "${SCRIPT_DIR}/calyx_dashboard.py" "$@"
