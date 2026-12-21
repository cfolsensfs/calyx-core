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
