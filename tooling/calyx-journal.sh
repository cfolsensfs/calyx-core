#!/usr/bin/env bash
# Build Journal onto calyx/record. A log without an options table stays unfinished.
#
#   bash .calyx/core/tooling/calyx-journal.sh
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "${SCRIPT_DIR}/calyx_journal.py" "$@"
