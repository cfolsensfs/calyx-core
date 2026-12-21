#!/usr/bin/env bash
# Demo: install capture (run from project repo root after .calyx/core is present)
set -euo pipefail
git submodule update --init --recursive
bash .calyx/core/tooling/calyx-setup-capture.sh
# Restart Cursor so .cursor/hooks.json is picked up
bash .calyx/core/tooling/calyx-verify-capture.sh
