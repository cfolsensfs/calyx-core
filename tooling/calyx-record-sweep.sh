#!/usr/bin/env bash
# Catch-up sweep. Reads calyx/record when it has memory, writes the sweep back
# onto that ref, and does not check the branch out.
#
#   bash .calyx/core/tooling/calyx-record-sweep.sh
#   bash .calyx/core/tooling/calyx-record-sweep.sh --if-older-than 7
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "${SCRIPT_DIR}/calyx_record_sweep.py" "$@"
