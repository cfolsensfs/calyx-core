#!/usr/bin/env bash
# Write the journal, report card, dashboard, best-practice page, UI, and sweep
# onto calyx/record as one commit. A second run with the same inputs does not
# add a commit.
#
#   bash .calyx/core/tooling/calyx-publish-reports.sh
#   bash .calyx/core/tooling/calyx-publish-reports.sh --project-root /path --now 2026-07-03
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT="."
NOW=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --project-root) PROJECT="${2:-}"; shift 2 ;;
    --now) NOW="${2:-}"; shift 2 ;;
    -h|--help)
      sed -n '2,8p' "$0"
      exit 0
      ;;
    *)
      echo "calyx-publish-reports: unknown argument $1" >&2
      exit 1
      ;;
  esac
done

PROJECT="$(cd "$PROJECT" && pwd)"
echo "calyx-publish-reports: sync memory, then stage the pages"
bash "$SCRIPT_DIR/calyx-record.sh" --repo "$PROJECT" sync-worktree

BATCH="$(mktemp -d)"
cleanup() { rm -rf "$BATCH"; }
trap cleanup EXIT
export CALYX_RECORD_BATCH_DIR="$BATCH"

run_report() {
  local script="$1"
  shift
  bash "$SCRIPT_DIR/$script" --project-root "$PROJECT" "$@"
}

run_report calyx-journal.sh
if [[ -n "$NOW" ]]; then
  run_report calyx-report.sh --now "$NOW"
  run_report calyx-dashboard.sh --now "$NOW"
  run_report calyx-best-practice.sh --now "$NOW"
  run_report calyx-ui.sh --now "$NOW"
  run_report calyx-record-sweep.sh --now "$NOW"
else
  run_report calyx-report.sh
  run_report calyx-dashboard.sh
  run_report calyx-best-practice.sh
  run_report calyx-ui.sh
  run_report calyx-record-sweep.sh
fi

bash "$SCRIPT_DIR/calyx-record.sh" --repo "$PROJECT" flush-batch --message "calyx: reports"
echo "calyx-publish-reports: done"
