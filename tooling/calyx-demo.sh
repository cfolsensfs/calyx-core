#!/usr/bin/env bash
# Build a throwaway project, replay the Redis walkthrough, and open the UI.
#
# Offline. Uses this checkout as .calyx/core via a symlink, because
# `git submodule add` of a local path fails with transport 'file' not allowed.
#
#   bash tooling/calyx-demo.sh
#   bash tooling/calyx-demo.sh --no-open
#
# Each run replaces the demo directory, so a second run starts clean.
# The directory is left in place so the opened page keeps working.
#   CALYX_DEMO_DIR   where to build (default: $TMPDIR/calyx-demo)
#   CALYX_DEMO_NOW   sweep date (default: 2026-07-03, matching the fixtures)
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CORE="$(cd "$SCRIPT_DIR/.." && pwd)"
NO_OPEN=0
DEMO_DIR="${CALYX_DEMO_DIR:-${TMPDIR:-/tmp}/calyx-demo}"
NOW="${CALYX_DEMO_NOW:-2026-07-03}"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --no-open) NO_OPEN=1; shift ;;
    --dir) DEMO_DIR="${2:-}"; shift 2 ;;
    --now) NOW="${2:-}"; shift 2 ;;
    -h|--help)
      sed -n '2,12p' "$0"
      exit 0
      ;;
    *)
      echo "calyx-demo: unknown argument $1" >&2
      exit 1
      ;;
  esac
done

step() { printf '\n== %s ==\n' "$1"; }

step "Scaffold a throwaway project (no submodule)"
rm -rf "$DEMO_DIR"
mkdir -p "$DEMO_DIR"
bash "$CORE/tooling/scaffold-cursor-app.sh" "$DEMO_DIR" \
  --name "Calyx Redis demo" --minimal --no-submodule

step "Link this checkout as .calyx/core"
ln -s "$CORE" "$DEMO_DIR/.calyx/core"

step "Install capture"
(cd "$DEMO_DIR" && bash .calyx/core/tooling/calyx-setup-capture.sh)

export GIT_AUTHOR_NAME="Calyx Demo"
export GIT_AUTHOR_EMAIL="calyx-demo@example.com"
export GIT_COMMITTER_NAME="Calyx Demo"
export GIT_COMMITTER_EMAIL="calyx-demo@example.com"

step "Commit the scaffold. The message is the whole story in git."
(
  cd "$DEMO_DIR"
  git add -A
  git commit -m "$(cat "$CORE/examples/demo-walkthrough/00-problem-commit-message.txt")"
)

step "Add the Redis reasoning, ADR, and a small infra change"
FIX="$CORE/examples/demo-walkthrough"
mkdir -p \
  "$DEMO_DIR/apps/api/src/infra" \
  "$DEMO_DIR/local/chat-log" \
  "$DEMO_DIR/.calyx/reasoning/inbox" \
  "$DEMO_DIR/.calyx/decisions"
cp "$FIX/02-local-chat-log-snippet.md" "$DEMO_DIR/local/chat-log/2026-07-03.md"
cp "$FIX/03-inbox-stub.md" "$DEMO_DIR/.calyx/reasoning/inbox/auto-20260703-redis.md"
cp "$FIX/04-reasoning-log.md" "$DEMO_DIR/.calyx/reasoning/2026-07-03-redis-session-cache.md"
cp "$FIX/05-ADR-0003-redis-session-cache.md" "$DEMO_DIR/.calyx/decisions/ADR-0003-redis-session-cache.md"
cat > "$DEMO_DIR/apps/api/src/infra/redis-session.ts" <<'EOF'
// Shared session flags for API replicas. Timeout 50ms. Degrade to uncached reads.
export const sessionTimeoutMs = 50;
EOF
(
  cd "$DEMO_DIR"
  git add -A
  git commit -m "feat(api): add Redis session cache with timeout fallback"
)

step "Classify the committed change"
(cd "$DEMO_DIR" && bash .calyx/core/tooling/calyx-feedback-loop.sh --mode guided --base HEAD~1)

step "Write the reading pages in one record commit"
bash "$CORE/tooling/calyx-publish-reports.sh" --project-root "$DEMO_DIR" --now "$NOW"

UI="$DEMO_DIR/.calyx/reasoning/reports/ui/index.html"
if [[ ! -f "$UI" ]]; then
  echo "calyx-demo: missing $UI" >&2
  exit 1
fi
if ! grep -q "Learned" "$UI"; then
  echo "calyx-demo: Learned section missing from $UI" >&2
  exit 1
fi

step "Done"
echo "Project:  $DEMO_DIR"
echo "UI:       $UI"
echo "Feedback: $DEMO_DIR/.calyx/reasoning/reports/feedback/latest-feedback.md"
echo "Leave this directory in place. The next run replaces it."

if [[ "$NO_OPEN" -eq 0 ]]; then
  if command -v open >/dev/null 2>&1; then
    open "$UI"
  elif command -v xdg-open >/dev/null 2>&1; then
    xdg-open "$UI" >/dev/null 2>&1 || true
  else
    echo "Open the UI path above in a browser."
  fi
fi
