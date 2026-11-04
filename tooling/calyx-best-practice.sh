#!/usr/bin/env bash
# Best-practice page onto calyx/record. The gate stays closed until Share: org.
#
#   bash .calyx/core/tooling/calyx-best-practice.sh
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "${SCRIPT_DIR}/calyx_best_practice.py" "$@"
