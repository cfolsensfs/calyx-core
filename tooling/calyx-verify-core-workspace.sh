#!/usr/bin/env bash
# Calyx — verify capture plumbing for the calyx-core repository.
#
# Usage (calyx-core repo root):
#   bash tooling/calyx-verify-core-workspace.sh
#   bash tooling/calyx-verify-core-workspace.sh --ci
#
# Consumer projects should use calyx-verify-capture.sh via .calyx/core/tooling/.

set -euo pipefail

CI_MODE=0
if [[ "${1:-}" == "--ci" ]] || [[ "${CALYX_VERIFY_CI:-}" == "1" ]]; then
  CI_MODE=1
fi

ROOT="$(git rev-parse --show-toplevel 2>/dev/null)" || {
  echo "FAIL: not inside a git repository" >&2
  exit 1
}
cd "$ROOT"

if [[ ! -f "${ROOT}/manifest.yaml" ]]; then
  echo "FAIL: manifest.yaml missing — run from calyx-core repository root" >&2
  exit 1
fi

FAILS=0
ok() { echo "OK   $*"; }
fail() { echo "FAIL $*" >&2; FAILS=$((FAILS + 1)); }
warn() { echo "WARN $*" >&2; }

echo "=== Calyx verify core workspace ==="
echo "Root: $ROOT"
[[ "${CI_MODE}" -eq 1 ]] && echo "(CI mode: skipping local git hook install check)"
echo

if [[ -f "$ROOT/tooling/calyx-post-commit.sh" ]]; then
  ok "calyx-post-commit.sh present (in-tree)"
else
  fail "tooling/calyx-post-commit.sh missing"
fi

if [[ -f "$ROOT/tooling/calyx-setup-core-workspace.sh" ]]; then
  ok "calyx-setup-core-workspace.sh present"
else
  fail "tooling/calyx-setup-core-workspace.sh missing"
fi

if [[ -f "$ROOT/templates/cursor-hooks/hooks.example.json" ]]; then
  ok "cursor-hooks templates present"
else
  fail "templates/cursor-hooks/ incomplete"
fi

if command -v python3 >/dev/null 2>&1; then
  ok "python3: $(python3 --version 2>&1)"
else
  fail "python3 not on PATH (required for Cursor chat-log hook)"
fi

HOOK_PY="$ROOT/.cursor/hooks/log_chat_turn.py"
HOOK_SH="$ROOT/.cursor/hooks/log-chat-turn.sh"
if [[ -f "$HOOK_PY" && -f "$HOOK_SH" ]]; then
  ok "Cursor hook scripts present under .cursor/hooks/"
  if [[ -x "$HOOK_SH" ]]; then
    ok "log-chat-turn.sh is executable"
  else
    fail "log-chat-turn.sh is not executable - chmod +x .cursor/hooks/log-chat-turn.sh"
  fi
else
  fail "Missing .cursor/hooks/log_chat_turn.py or log-chat-turn.sh - run calyx-setup-core-workspace.sh"
fi

HOOKS_JSON="$ROOT/.cursor/hooks.json"
if [[ -f "$HOOKS_JSON" ]]; then
  export CALYX_VERIFY_HOOKS_JSON="$HOOKS_JSON"
  if python3 <<'PY' 2>/dev/null; then
import json, os, sys
path = os.environ.get("CALYX_VERIFY_HOOKS_JSON", "")
with open(path, encoding="utf-8") as f:
    data = json.load(f)
hooks = data.get("hooks") or {}
for name in ("beforeSubmitPrompt", "afterAgentResponse"):
    block = hooks.get(name)
    if not block:
        sys.exit(f"hooks.json: missing {name}")
    text = json.dumps(block)
    if "log-chat-turn" not in text:
        sys.exit(f"hooks.json: {name} should reference log-chat-turn.sh")
sys.exit(0)
PY
    ok "hooks.json parses and references log-chat-turn"
  else
    fail "hooks.json invalid or missing beforeSubmitPrompt/afterAgentResponse -> log-chat-turn"
  fi
  unset CALYX_VERIFY_HOOKS_JSON
else
  fail "Missing .cursor/hooks.json - run calyx-setup-core-workspace.sh"
fi

if [[ "${CI_MODE}" -eq 0 ]]; then
  GIT_DIR="$(git rev-parse --git-dir)"
  PC="$GIT_DIR/hooks/post-commit"
  if [[ -f "$PC" ]] && grep -q 'calyx-post-commit.sh' "$PC" 2>/dev/null; then
    ok "post-commit invokes calyx-post-commit.sh"
  else
    fail "Git post-commit hook missing or does not call calyx-post-commit.sh - run: bash tooling/calyx-setup-core-workspace.sh"
  fi
else
  ok "(skipped) post-commit hook install - not required in CI"
fi

if [[ -d "$ROOT/.calyx/reasoning" ]]; then
  ok ".calyx/reasoning/ exists"
else
  fail ".calyx/reasoning/ missing - run calyx-setup-core-workspace.sh"
fi

if [[ -f "$ROOT/.calyx/AGENT_ROLES.md" ]]; then
  ok ".calyx/AGENT_ROLES.md present"
else
  warn ".calyx/AGENT_ROLES.md missing — run: bash tooling/calyx-install-agent-roles.sh"
fi

echo
if [[ "${FAILS}" -eq 0 ]]; then
  echo "=== All checks passed ==="
  echo "Smoke test: make a small commit and confirm .calyx/reasoning/inbox/ + local/chat-log/ after using Cursor."
  exit 0
else
  echo "=== ${FAILS} check(s) failed ===" >&2
  exit 1
fi
