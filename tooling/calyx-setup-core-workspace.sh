#!/usr/bin/env bash
# Calyx v1 — bootstrap Cursor workspace for the calyx-core repository itself.
#
# Use this after cloning or moving the calyx-core folder. Consumer projects should
# run .calyx/core/tooling/calyx-setup-capture.sh instead.
#
# Usage (from calyx-core repo root):
#   bash tooling/calyx-setup-core-workspace.sh
#
# Safe to re-run: refreshes hook scripts; does not overwrite .cursor/hooks.json if present.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CORE_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

ROOT="$(git rev-parse --show-toplevel 2>/dev/null)" || {
  echo "calyx-setup-core-workspace: run from inside the calyx-core git working tree" >&2
  exit 1
}
cd "$ROOT"

if [[ ! -f "${ROOT}/manifest.yaml" ]] || [[ ! -f "${ROOT}/tooling/calyx-post-commit.sh" ]]; then
  echo "calyx-setup-core-workspace: this script is for the calyx-core repository only" >&2
  exit 1
fi

TEMPL="${CORE_DIR}/templates/cursor-hooks"
SCAFFOLD="${CORE_DIR}/templates/app-scaffold"
[[ -d "${TEMPL}" ]] || {
  echo "calyx-setup-core-workspace: missing ${TEMPL}" >&2
  exit 1
}

bash "${SCRIPT_DIR}/install-calyx-core-git-hooks.sh"

mkdir -p "${ROOT}/.cursor/hooks"
cp "${TEMPL}/log_chat_turn.py" "${ROOT}/.cursor/hooks/"
cp "${TEMPL}/log-chat-turn.sh" "${ROOT}/.cursor/hooks/"
chmod +x "${ROOT}/.cursor/hooks/log-chat-turn.sh" "${ROOT}/.cursor/hooks/log_chat_turn.py"

if [[ ! -f "${ROOT}/.cursor/hooks.json" ]]; then
  cp "${TEMPL}/hooks.example.json" "${ROOT}/.cursor/hooks.json"
  echo "calyx-setup-core-workspace: wrote .cursor/hooks.json — restart Cursor (or reload hooks)."
else
  echo "calyx-setup-core-workspace: .cursor/hooks.json already exists — ensure it runs .cursor/hooks/log-chat-turn.sh"
fi

mkdir -p "${ROOT}/.calyx/reasoning" "${ROOT}/.calyx/decisions" "${ROOT}/.calyx/taxonomy" "${ROOT}/local"

if [[ ! -f "${ROOT}/.calyx/README.md" ]]; then
  cat > "${ROOT}/.calyx/README.md" <<'EOF'
# `.calyx/` — calyx-core maintainer layer (**cpl**)

This repository **is** the **ccl** bundle (`calyx-core`). There is no `.calyx/core` submodule here.

| Path | Purpose |
|------|---------|
| `reasoning/` | **cpl** — maintainer thought streams (bundle changes, release notes, design debate) |
| `decisions/` | **cpl** — ADRs that bind calyx-core behavior |
| `taxonomy/local-tags.yaml` | **cpl** — tags for work in this repo only |
| `AGENT_ROLES.md` | **cpl** — agent prompt index (distill, taxonomy sync) |

**Capture:** run `bash tooling/calyx-setup-core-workspace.sh` after clone or folder move. Verify with `bash tooling/calyx-verify-core-workspace.sh`.

Canonical templates live in `templates/` and `constitution/` at the repo root — not under `.calyx/core/`.
EOF
  echo "calyx-setup-core-workspace: wrote .calyx/README.md"
fi

[[ -f "${ROOT}/.calyx/reasoning/_TEMPLATE.md" ]] || cp "${SCAFFOLD}/reasoning-TEMPLATE.md" "${ROOT}/.calyx/reasoning/_TEMPLATE.md"
[[ -f "${ROOT}/.calyx/decisions/ADR-TEMPLATE.md" ]] || cp "${SCAFFOLD}/ADR-TEMPLATE.md" "${ROOT}/.calyx/decisions/ADR-TEMPLATE.md"
[[ -f "${ROOT}/.calyx/taxonomy/local-tags.yaml" ]] || cp "${SCAFFOLD}/local-tags.yaml" "${ROOT}/.calyx/taxonomy/local-tags.yaml"
[[ -f "${ROOT}/.calyx/feedback-config.json" ]] || cp "${CORE_DIR}/templates/feedback-config.json" "${ROOT}/.calyx/feedback-config.json"

ROLES="${SCRIPT_DIR}/calyx-install-agent-roles.sh"
if [[ -f "${ROLES}" ]]; then
  bash "${ROLES}"
fi

if [[ ! -f "${ROOT}/local/README.txt" ]]; then
  echo "This folder is gitignored. Cursor chat logs land in chat-log/ (see docs/cursor-local-chat-log.md)." > "${ROOT}/local/README.txt"
fi

echo "calyx-setup-core-workspace: done."
echo "calyx-setup-core-workspace: restart Cursor, then run: bash tooling/calyx-verify-core-workspace.sh"
