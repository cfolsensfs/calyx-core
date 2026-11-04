#!/usr/bin/env bash
# Write the Operating, Learned, and Best practice pages onto calyx/record.
#
#   bash .calyx/core/tooling/calyx-ui.sh
#
# Run from a project that pins this bundle. The git root is the project.
# Running this script inside the calyx-core checkout does not open a record.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "${SCRIPT_DIR}/calyx_ui.py" "$@"
