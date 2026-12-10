#!/usr/bin/env bash
# Maintain refs/heads/calyx/record without checking it out.
#
# The record holds only project Calyx memory:
#   .calyx/reasoning/   (except reasoning/inbox/)
#   .calyx/decisions/
#   .calyx/taxonomy/local-tags.yaml
# Inbox stubs and local/chat-log/ stay off the record.
#
# New filenames are unioned. An existing ADR whose bytes differ is left in
# place and a sweep note is written under .calyx/reasoning/record-conflicts/.
# The note is not a resolution.
#
# Usage (from a project repo, or pass the repo path):
#   calyx-record.sh init
#   calyx-record.sh union <ref> [<ref>...]
#   calyx-record.sh sync-commit [<ref>]
#   calyx-record.sh sync-worktree
#   calyx-record.sh import --from-dir <dir> --message <text>
#   calyx-record.sh flush-batch --message <text>
#   calyx-record.sh install
#
# Env:
#   CALYX_RECORD_REPO        project git root (default: cwd / this repo)
#   CALYX_SKIP_RECORD=1      skip sync-commit and sync-worktree
#   CALYX_RECORD_BATCH_DIR   stage import files here and skip the commit.
#                            sync-worktree is skipped while a batch is open;
#                            the caller must sync first. flush-batch commits
#                            only those staged files. An unchanged tree
#                            does not get a commit.

set -euo pipefail

SCRIPT_PATH="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/$(basename "${BASH_SOURCE[0]}")"

if [[ "${1:-}" == "--repo" ]]; then
  CALYX_RECORD_REPO="$2"
  shift 2
fi

ROOT="${CALYX_RECORD_REPO:-}"
if [[ -z "$ROOT" ]]; then
  ROOT="$(git rev-parse --show-toplevel 2>/dev/null || true)"
fi
if [[ -z "$ROOT" ]]; then
  echo "calyx-record: not in a git repository" >&2
  exit 1
fi
ROOT="$(cd "$ROOT" && pwd)"
TOP="$(git -C "$ROOT" rev-parse --show-toplevel 2>/dev/null || true)"
if [[ -n "$TOP" ]]; then
  ROOT="$TOP"
fi

BUNDLE="$(cd "$(dirname "$SCRIPT_PATH")/.." && pwd)"
if [[ "$ROOT" == "$BUNDLE" && -f "$BUNDLE/manifest.yaml" && ! -d "$BUNDLE/.calyx" ]]; then
  echo "calyx-record: this checkout is the Calyx bundle, not a project that pins it." >&2
  echo "Run it from a project root: bash .calyx/core/tooling/calyx-ui.sh" >&2
  exit 2
fi

git_repo() {
  git -C "$ROOT" "$@"
}

cmd="${1:-}"
shift || true

if [[ "${CALYX_SKIP_RECORD:-}" == "1" && "$cmd" != "init" && "$cmd" != "union" && "$cmd" != "install" ]]; then
  exit 0
fi

RECORD_REF="refs/heads/calyx/record"

record_commit() {
  git_repo rev-parse --verify "${RECORD_REF}^{commit}" 2>/dev/null || true
}

ensure_record() {
  local existing
  existing="$(record_commit)"
  if [[ -n "$existing" ]]; then
    printf '%s\n' "$existing"
    return 0
  fi
  local empty new
  empty="$(git_repo mktree </dev/null)"
  new="$(git_repo commit-tree "$empty" -m "calyx: open the record")"
  git_repo update-ref "$RECORD_REF" "$new" ""
  echo "calyx-record: opened ${RECORD_REF} at ${new}" >&2
  printf '%s\n' "$new"
}

is_tracked_memory_path() {
  local path="$1"
  case "$path" in
    .calyx/reasoning/inbox | .calyx/reasoning/inbox/*) return 1 ;;
    .calyx/reasoning/*) return 0 ;;
    .calyx/decisions/*) return 0 ;;
    .calyx/taxonomy/local-tags.yaml) return 0 ;;
    *) return 1 ;;
  esac
}

is_numbered_adr() {
  local path="$1"
  local base
  base="$(basename "$path")"
  [[ "$path" == .calyx/decisions/* && "$base" == ADR-[0-9]*.md ]]
}

index_blob() {
  local index="$1"
  local path="$2"
  GIT_INDEX_FILE="$index" git_repo ls-files -s -- "$path" | awk 'NR==1 { print $2 }'
}

write_conflict_note() {
  local index="$1"
  local path="$2"
  local held_blob="$3"
  local other_blob="$4"
  local held_label="$5"
  local other_label="$6"
  local base note_path tmp note_blob
  base="$(basename "$path" .md)"
  note_path=".calyx/reasoning/record-conflicts/${base}--${held_blob:0:12}--${other_blob:0:12}.md"
  if [[ -n "$(index_blob "$index" "$note_path")" ]]; then
    return 0
  fi
  tmp="$(mktemp)"
  {
    printf '# Record conflict — %s\n\n' "$(basename "$path")"
    printf -- '- **Path:** `%s`\n' "$path"
    printf -- '- **Held on the record:** %s `%s`\n' "$held_label" "$held_blob"
    printf -- '- **Not applied:** %s `%s`\n' "$other_label" "$other_blob"
    printf -- '- **Status:** unresolved. The sweep chooses. This note is not a resolution, and the held copy is not a winner.\n\n'
    printf '## Held copy\n\n'
    git_repo cat-file -p "$held_blob"
    printf '\n## Not applied\n\n'
    git_repo cat-file -p "$other_blob"
    printf '\n'
  } >"$tmp"
  note_blob="$(git_repo hash-object -w "$tmp")"
  rm -f "$tmp"
  GIT_INDEX_FILE="$index" git_repo update-index --add --cacheinfo "100644,${note_blob},${note_path}"
  echo "calyx-record: conflict ${path} (${held_label} held, ${other_label} not applied)" >&2
}

apply_blob() {
  local index="$1"
  local path="$2"
  local blob="$3"
  local label="$4"
  local old
  old="$(index_blob "$index" "$path")"
  if [[ -z "$old" ]]; then
    GIT_INDEX_FILE="$index" git_repo update-index --add --cacheinfo "100644,${blob},${path}"
    return 0
  fi
  if [[ "$old" == "$blob" ]]; then
    return 0
  fi
  if is_numbered_adr "$path"; then
    write_conflict_note "$index" "$path" "$old" "$blob" "record" "$label"
    return 0
  fi
  GIT_INDEX_FILE="$index" git_repo update-index --add --cacheinfo "100644,${blob},${path}"
}

apply_commit() {
  local parent="$1"
  local ref="$2"
  local index line mode typ blob path sha label
  sha="$(git_repo rev-parse "${ref}^{commit}")"
  label="${ref} @ ${sha}"
  index="$(mktemp)"
  GIT_INDEX_FILE="$index" git_repo read-tree "$parent^{tree}"
  while IFS= read -r line; do
    [[ -z "$line" ]] && continue
    # <mode> SP <type> SP <object> TAB <path>
    mode="${line%% *}"
    typ="${line#* }"
    typ="${typ%% *}"
    blob="${line#* }"
    blob="${blob#* }"
    blob="${blob%%$'\t'*}"
    path="${line#*$'\t'}"
    [[ "$typ" == "blob" && "$mode" == "100644" ]] || continue
    is_tracked_memory_path "$path" || continue
    apply_blob "$index" "$path" "$blob" "$label"
  done < <(git_repo ls-tree -r "$sha" -- .calyx/reasoning .calyx/decisions .calyx/taxonomy/local-tags.yaml)

  local new_tree old_tree new msgfile
  new_tree="$(GIT_INDEX_FILE="$index" git_repo write-tree)"
  old_tree="$(git_repo rev-parse "${parent}^{tree}")"
  rm -f "$index"
  if [[ "$new_tree" == "$old_tree" ]]; then
    printf '%s\n' "$parent"
    return 0
  fi
  msgfile="$(mktemp)"
  printf 'calyx: union %s into the record\n\nSource %s\n' "$ref" "$label" >"$msgfile"
  new="$(git_repo commit-tree "$new_tree" -p "$parent" -F "$msgfile")"
  rm -f "$msgfile"
  git_repo update-ref "$RECORD_REF" "$new" "$parent"
  echo "calyx-record: ${parent:0:12} -> ${new:0:12} (${ref})" >&2
  printf '%s\n' "$new"
}

cmd_init() {
  ensure_record >/dev/null
}

cmd_union() {
  if [[ "$#" -lt 1 ]]; then
    echo "calyx-record: union needs at least one ref" >&2
    exit 1
  fi
  local parent ref
  parent="$(ensure_record)"
  for ref in "$@"; do
    git_repo rev-parse --verify "${ref}^{commit}" >/dev/null
    parent="$(apply_commit "$parent" "$ref")"
  done
  echo "calyx-record: ${RECORD_REF} at ${parent}"
}

cmd_sync_commit() {
  local ref="${1:-HEAD}"
  local branch parent
  branch="$(git_repo rev-parse --abbrev-ref HEAD 2>/dev/null || echo HEAD)"
  if [[ "$branch" == "calyx/record" ]]; then
    exit 0
  fi
  parent="$(ensure_record)"
  apply_commit "$parent" "$ref" >/dev/null
}

dirty_memory_paths() {
  {
    git_repo diff --name-only HEAD -- .calyx/reasoning .calyx/decisions .calyx/taxonomy/local-tags.yaml
    git_repo ls-files --others --exclude-standard -- .calyx/reasoning .calyx/decisions .calyx/taxonomy/local-tags.yaml
  } | awk 'NF && !seen[$0]++'
}

cmd_sync_worktree() {
  local branch parent path blob label index new_tree old_tree new msgfile
  # flush-batch imports only files the report scripts already staged.
  if [[ -n "${CALYX_RECORD_BATCH_DIR:-}" ]]; then
    echo "calyx-record: sync-worktree skipped while a batch is open; the caller must sync first" >&2
    return 0
  fi
  branch="$(git_repo rev-parse --abbrev-ref HEAD 2>/dev/null || echo HEAD)"
  if [[ "$branch" == "calyx/record" ]]; then
    exit 0
  fi
  parent="$(ensure_record)"
  parent="$(apply_commit "$parent" HEAD)"
  if [[ -z "$(dirty_memory_paths)" ]]; then
    exit 0
  fi
  label="worktree on ${branch}"
  index="$(mktemp)"
  GIT_INDEX_FILE="$index" git_repo read-tree "${parent}^{tree}"
  while IFS= read -r path; do
    [[ -z "$path" ]] && continue
    is_tracked_memory_path "$path" || continue
    if [[ ! -f "$ROOT/$path" ]]; then
      continue
    fi
    blob="$(git_repo hash-object -w -- "$ROOT/$path")"
    apply_blob "$index" "$path" "$blob" "$label"
  done < <(dirty_memory_paths)
  new_tree="$(GIT_INDEX_FILE="$index" git_repo write-tree)"
  old_tree="$(git_repo rev-parse "${parent}^{tree}")"
  rm -f "$index"
  if [[ "$new_tree" == "$old_tree" ]]; then
    exit 0
  fi
  msgfile="$(mktemp)"
  printf 'calyx: record dirty Calyx paths from %s\n' "$label" >"$msgfile"
  new="$(git_repo commit-tree "$new_tree" -p "$parent" -F "$msgfile")"
  rm -f "$msgfile"
  git_repo update-ref "$RECORD_REF" "$new" "$parent"
  echo "calyx-record: worktree -> ${new:0:12}" >&2
}

commit_index() {
  local index="$1"
  local parent="$2"
  local message="$3"
  local new_tree old_tree new msgfile
  new_tree="$(GIT_INDEX_FILE="$index" git_repo write-tree)"
  old_tree="$(git_repo rev-parse "${parent}^{tree}")"
  rm -f "$index"
  if [[ "$new_tree" == "$old_tree" ]]; then
    echo "calyx-record: unchanged; no commit" >&2
    printf '%s\n' "$parent"
    return 0
  fi
  msgfile="$(mktemp)"
  printf '%s\n' "$message" >"$msgfile"
  new="$(git_repo commit-tree "$new_tree" -p "$parent" -F "$msgfile")"
  rm -f "$msgfile"
  git_repo update-ref "$RECORD_REF" "$new" "$parent"
  echo "calyx-record: ${parent:0:12} -> ${new:0:12}" >&2
  printf '%s\n' "$new"
}

cmd_import() {
  local from="" message="calyx: update the record"
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --from-dir) from="$2"; shift 2 ;;
      --message) message="$2"; shift 2 ;;
      *)
        echo "calyx-record: unknown import argument $1" >&2
        exit 1
        ;;
    esac
  done
  if [[ -z "$from" || ! -d "$from" ]]; then
    echo "calyx-record: import needs --from-dir" >&2
    exit 1
  fi
  if [[ -n "${CALYX_RECORD_BATCH_DIR:-}" ]]; then
    local rel
    mkdir -p "${CALYX_RECORD_BATCH_DIR}"
    while IFS= read -r file; do
      [[ -z "$file" ]] && continue
      rel="${file#"$from"/}"
      is_tracked_memory_path "$rel" || continue
      mkdir -p "${CALYX_RECORD_BATCH_DIR}/$(dirname "$rel")"
      cp "$file" "${CALYX_RECORD_BATCH_DIR}/$rel"
    done < <(find "$from" -type f)
    echo "calyx-record: staged import into batch (no commit)" >&2
    return 0
  fi
  local parent index rel blob
  parent="$(ensure_record)"
  index="$(mktemp)"
  GIT_INDEX_FILE="$index" git_repo read-tree "${parent}^{tree}"
  while IFS= read -r file; do
    [[ -z "$file" ]] && continue
    rel="${file#"$from"/}"
    is_tracked_memory_path "$rel" || continue
    blob="$(git_repo hash-object -w -- "$file")"
    apply_blob "$index" "$rel" "$blob" "import"
  done < <(find "$from" -type f)
  commit_index "$index" "$parent" "$message" >/dev/null
}

cmd_flush_batch() {
  local message="calyx: reports" dir held
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --message) message="$2"; shift 2 ;;
      *)
        echo "calyx-record: unknown flush-batch argument $1" >&2
        exit 1
        ;;
    esac
  done
  dir="${CALYX_RECORD_BATCH_DIR:-}"
  if [[ -z "$dir" || ! -d "$dir" ]]; then
    echo "calyx-record: flush-batch needs CALYX_RECORD_BATCH_DIR" >&2
    exit 1
  fi
  if [[ -z "$(find "$dir" -type f -print -quit)" ]]; then
    echo "calyx-record: batch empty; no commit" >&2
    return 0
  fi
  held="$dir"
  unset CALYX_RECORD_BATCH_DIR
  cmd_import --from-dir "$held" --message "$message"
  CALYX_RECORD_BATCH_DIR="$held"
}

install_post_commit() {
  local hook_dir post block git_dir
  git_dir="$(git_repo rev-parse --absolute-git-dir)"
  hook_dir="${git_dir}/hooks"
  mkdir -p "$hook_dir"
  cp "$SCRIPT_PATH" "$hook_dir/calyx-record.sh"
  chmod +x "$hook_dir/calyx-record.sh"
  post="$hook_dir/post-commit"
  block='
# Calyx record — copy memory onto calyx/record without checking it out.
ROOT="$(git rev-parse --show-toplevel)"
GIT_DIR="$(git rev-parse --git-dir)"
CORE_RECORD="$ROOT/.calyx/core/tooling/calyx-record.sh"
LOCAL_RECORD="$GIT_DIR/hooks/calyx-record.sh"
if [ -f "$CORE_RECORD" ]; then
  /usr/bin/env bash "$CORE_RECORD" sync-commit || true
elif [ -f "$LOCAL_RECORD" ]; then
  /usr/bin/env bash "$LOCAL_RECORD" sync-commit || true
fi
'
  if [[ -f "$post" ]] && grep -q 'calyx-record.sh' "$post"; then
    echo "calyx-record: post-commit already chains the record"
    return 0
  fi
  if [[ ! -f "$post" ]]; then
    printf '%s\n' '#!/bin/sh' "$block" >"$post"
    chmod +x "$post"
    echo "calyx-record: wrote $post"
    return 0
  fi
  # Insert before the optional user hook, or append.
  python3 - "$post" "$block" <<'PY'
import pathlib, sys
path, block = sys.argv[1], sys.argv[2]
text = pathlib.Path(path).read_text()
needle = 'USER_HOOK='
idx = text.find(needle)
if idx == -1:
    text = text.rstrip() + "\n" + block
else:
    text = text[:idx] + block + "\n" + text[idx:]
pathlib.Path(path).write_text(text)
PY
  chmod +x "$post"
  echo "calyx-record: chained record sync in $post"
}

install_stop_hook() {
  local hooks_dir stop json
  hooks_dir="$ROOT/.cursor/hooks"
  mkdir -p "$hooks_dir"
  stop="$hooks_dir/calyx-record-stop.sh"
  cat >"$stop" <<'EOF'
#!/bin/sh
# Cursor stop: copy dirty Calyx memory onto calyx/record. Chat payload is discarded.
cat >/dev/null || true
ROOT="$(git rev-parse --show-toplevel 2>/dev/null)" || exit 0
GIT_DIR="$(git -C "$ROOT" rev-parse --absolute-git-dir 2>/dev/null)" || exit 0
CORE="$ROOT/.calyx/core/tooling/calyx-record.sh"
LOCAL="$GIT_DIR/hooks/calyx-record.sh"
if [ -f "$CORE" ]; then
  exec /usr/bin/env bash "$CORE" sync-worktree
elif [ -f "$LOCAL" ]; then
  exec /usr/bin/env bash "$LOCAL" sync-worktree
fi
exit 0
EOF
  chmod +x "$stop"
  json="$ROOT/.cursor/hooks.json"
  python3 - "$json" <<'PY'
import json, pathlib, sys
path = pathlib.Path(sys.argv[1])
command = ".cursor/hooks/calyx-record-stop.sh"
if path.is_file():
    data = json.loads(path.read_text())
else:
    data = {"version": 1, "hooks": {}}
hooks = data.setdefault("hooks", {})
stop = hooks.setdefault("stop", [])
if not any(isinstance(item, dict) and item.get("command") == command for item in stop):
    stop.append({"command": command})
path.parent.mkdir(parents=True, exist_ok=True)
path.write_text(json.dumps(data, indent=2) + "\n")
print(f"calyx-record: stop hook listed in {path}")
PY
}

cmd_install() {
  install_post_commit
  install_stop_hook
}

case "$cmd" in
  init) cmd_init ;;
  union) cmd_union "$@" ;;
  sync-commit) cmd_sync_commit "$@" ;;
  sync-worktree) cmd_sync_worktree ;;
  import) cmd_import "$@" ;;
  flush-batch) cmd_flush_batch "$@" ;;
  install) cmd_install ;;
  *)
    echo "calyx-record: usage: init | union <ref>... | sync-commit [ref] | sync-worktree | import --from-dir <dir> --message <text> | flush-batch --message <text> | install" >&2
    exit 1
    ;;
esac
