# Calyx

[![CI](https://github.com/cfolsensfs/calyx-core/actions/workflows/ci.yml/badge.svg)](https://github.com/cfolsensfs/calyx-core/actions/workflows/ci.yml)

Calyx keeps the why from AI-assisted work in git, so the next person and the next agent start from the judgment, not only the diff.

For teams who already work in Cursor and git, and who need that reasoning to stay in the project after the branch is gone.

![Six stages, from a thin commit to a reasoning log](docs/images/demo.gif)

## See it in 2 minutes

- [Six-stage walkthrough](demo/index.html) in the browser. GitHub Pages publishes this folder when the repository Pages source is **GitHub Actions**.
- [Learned section](examples/demo-walkthrough/ui/index.html#learned) from the Redis session-cache story.
- From a clone: `bash tooling/calyx-demo.sh`

![Learned verdicts: Redis chosen, Memcached and in-process rejected](docs/images/learned.png)

## Quickstart

In a project that already has this repo as a submodule, check out the pin inside `.calyx/core` and install capture on each machine:

```bash
cd .calyx/core && git fetch && git checkout v1.2.0
cd ../..
bash .calyx/core/tooling/calyx-setup-capture.sh
```

Commit that submodule pointer in the project repo. A new project from this clone starts at [docs/new-project.md](docs/new-project.md).

**Pin:** **`v1.2.0`** is the git tag a project checks out inside `.calyx/core`. **Bundle index:** **`1.7.9`** in [`manifest.yaml`](manifest.yaml) is a separate counter for drift checks. The two numbers are not the same, and the tag does not move when the index does. [Releasing](docs/releasing.md) · [Changelog](CHANGELOG.md) · [License](LICENSE)

The rest of the docs are grouped in [docs/README.md](docs/README.md): try the demo, set up a project, or read how it works. Layer names (ccl, col, cpl) live in the [glossary](docs/glossary.md).

## Why Calyx

For most of history, a huge share of careful thinking never became durable—debates, synthesis, and “why we didn’t do X” lived in conversations that left little trace. AI-assisted work increases how much of that thinking happens in **human–agent threads**, which makes the **loss** worse if you only keep **commit messages**—and makes **faithful capture** mandatory if anything is to compound.

**Capture is still the spine:** a **git post-commit** path to **`.calyx/reasoning/inbox/`** and **Cursor hooks** to **`local/chat-log/`** (see **`tooling/calyx-setup-capture.sh`**). Judgment still happens when you **distill** into reasoning logs and ADRs; without capture, there is nothing to distill. Those logs and ADRs stay on **`calyx/record`** when the product branch is merged or dropped.

**On top of capture**, this bundle adds **lightweight operations** you can adopt progressively: a **durable record** and the pages that read it ([`docs/calyx-record.md`](docs/calyx-record.md)), a **single weekly** governance pass ([`docs/eow-governance.md`](docs/eow-governance.md)), a **feedback loop** that ties change impact to Calyx evidence ([`docs/feedback-loop.md`](docs/feedback-loop.md)), a **status report** for adoption visibility ([`docs/calyx-status-report.md`](docs/calyx-status-report.md)), **agent-facing** indexes and prompts for **org lift** and **taxonomy** (see [docs/deliverables.md](docs/deliverables.md)), and **reference** material for **impact-style metrics** without mandatory telemetry ([`docs/impact-telemetry.md`](docs/impact-telemetry.md)). The record keeps reasoning (except inbox), decisions, and local tags on `calyx/record`. The sweep writes a journal, a report card, a dashboard, a best-practice page, and three local UI pages from that ref. Those pages do not score people.

**Calyx is not about vacuuming chats or harvesting private sessions.** It is **stewardship of reasoning**: lightweight, versioned artifacts (reasoning logs, ADRs, shared vocabulary) so the thinking your organization already pays for **compounds inside the project and org**—where confidentiality and obligation belong. Wider contribution to shared knowledge, when it happens at all, is **opt-in and sanitized**—patterns and arguments, not raw transcripts.

The lasting power is local first: teams keep their “why,” reuse it, and improve it. Any benefit to the broader commons is **spillover**, not extraction.

The full list of what ships is [docs/deliverables.md](docs/deliverables.md).

**Start here for a new repo:** [docs/new-project.md](docs/new-project.md), then use the commands in **New app repo** below.

## Layout

| Path | Purpose |
|------|---------|
| `constitution/` | Non-negotiable principles and mandatory artifacts |
| `prompts/` | Specialist agent system prompts (10th Man, Librarian, Broker) |
| `taxonomy/` | Master tag vocabulary (`master-tags.yaml`) |
| `templates/` | **Canonical** reasoning log and ADR shapes; **import runbook** (`distill-external-to-calyx.md`) for Slack/email → Calyx |
| `examples/` | Illustrative artifacts (not production data); **`demo-walkthrough/`** for animated/live demos |
| `canvases/` | Interactive flow demo (`calyx-flow-demo.canvas.tsx`) |
| `demo/` | Browser walkthrough and the sample UI page |
| `tooling/` | Lean scripts: **project creation** (`scaffold-cursor-app.sh`, `create-sfs-workspace.sh`), Ollama, closeout, **durable record** (`calyx-record.sh`, `calyx-record-sweep.sh`, journal, report card, dashboard, best practice, UI), **EOW governance** (`calyx-eow-governance.sh`), **feedback loop** (`calyx-feedback-loop.sh`), **status report** (`calyx-status-report.sh`) |
| `docs/` | **`philosophy.md`**, **`why-calyx-now.md`**, **`first-run.md`**, **`releasing.md`**, **`new-project.md`**, **`ux-flow.md`**, **`workflow.md`**, **`glossary.md`**, **`org-and-projects.md`**, **`automation.md`**, **`calyx-record.md`**, **`eow-governance.md`**, **`feedback-loop.md`**, **`calyx-status-report.md`**, **`adr-adoption-checklist.md`**, **`cursor-first-showcase.md`**, **`calyx-animated-flow.md`**, **`experiments-and-future.md`**, **`impact-telemetry.md`**, **`decisions/`** (e.g. **ADR-0001**) |
| `manifest.yaml` | Machine-readable index for sync automation |
| `templates/app-scaffold/` | Files used by **`tooling/scaffold-cursor-app.sh`** (Calyx + default app layout) |

## Consumption model

1. **Submodule** this repo at **`.calyx/core/`** in each project (pin **`v1.2.0`** or a **newer tag** deliberately once you adopt capture).
2. **After every clone** (each machine): **`bash .calyx/core/tooling/calyx-setup-capture.sh`** from the project root—installs **git** + **Cursor** capture and the copy onto **`calyx/record`**. Requires **`python3`** on `PATH` for chat logging.
3. **Optional org layer** (e.g. Scalefree): second submodule at **`.calyx/org/`** for non-sensitive agency-wide defaults—see `templates/dot-calyx-README.md` for the layout.
4. **Project-local** content always lives beside those mounts: `.calyx/reasoning/`, `.calyx/decisions/`, `.calyx/taxonomy/local-tags.yaml`. Committed reasoning (except inbox), decisions, and `local-tags.yaml` are copied onto **`calyx/record`** in the same repository.
5. Changes to **generic** behavior start in **calyx-core**; agency-only changes live in **org**; engagement-specific work stays in the **project** repo.

This repository includes **`.cursorrules`** so agents follow Calyx when working only in `calyx-core`.

## Cursor workspace (this repo)

After **clone** or **moving the folder**, bootstrap capture for working in calyx-core itself (no `.calyx/core` submodule):

```bash
bash tooling/calyx-setup-core-workspace.sh
```

Then **restart Cursor** and verify:

```bash
bash tooling/calyx-verify-core-workspace.sh
```

This installs **git post-commit** inbox stubs, **`.cursor/hooks.json`** → **`local/chat-log/`**, and a maintainer **`.calyx/`** layer for reasoning and ADRs. Consumer projects use **`bash .calyx/core/tooling/calyx-setup-capture.sh`** instead.

## New app repo (Cursor + Calyx + layout)

Full detail: **[docs/new-project.md](docs/new-project.md)**.

From a clone of **calyx-core**, or with this repo on your `PATH`:

```bash
bash tooling/scaffold-cursor-app.sh /path/to/new-project --name "My App"
```

This creates **`.cursorrules`**, **`.calyx/`** (reasoning, decisions, taxonomy), **`AGENTS.md`** (norms for AI assistants + Calyx logging), **`VERSION`** (starts at `0.1`), **`docs/GIT.md`**, a starter **`.gitignore`**, **`git init`** on `main`, and **`git submodule add`** for `.calyx/core` (override URL with `CALYX_CORE_URL=...`). When the submodule is present, the scaffold runs **`calyx-setup-capture.sh`** so **v1 capture** is live. By default it also adds **`apps/web`**, **`apps/api`**, **`mcp/`**, **`packages/shared`**, **`infra/`**, and **`local/`** (gitignored) so web + API + MCP + DB/infra work has a home from day one. Use `--minimal` for Calyx-only, or `--no-submodule` / `--no-git` when bootstrapping offline—then run **`calyx-setup-capture.sh`** yourself after adding **`.calyx/core`**.

### Scale Free Strategy (SFS) — folder + GitHub in one shot

For **Scale Free Strategy** workspaces under **`~/Documents/CURSOR`** (override with `SFS_WORKSPACE_ROOT`), with an **SFS badge** in `README.md` / `AGENTS.md`, **initial commit**, and **private** GitHub repo + push via **`gh`**:

```bash
bash tooling/create-sfs-workspace.sh "Human Project Name" [repo-slug]
```

Requires **`gh auth login`** for automatic `gh repo create`. Use `--no-github` if you only want a local repo; `--public` for a public remote.

## GitHub and consumers

- **`calyx-core`** — generic Calyx bundle; submodule at **`.calyx/core/`** in every project.
- **Org repo** (e.g. **`calyx-scalefree-org`**) — optional second submodule at **`.calyx/org/`** for your studio’s shared, non-sensitive layer.
- **Project repos** — one repo per product or client; each has its own **local** `.calyx/reasoning/` and `.calyx/decisions/`.
- Tag releases on **calyx-core** (e.g. **`v1.2.0`**) so projects can pin a known-good bundle. Maintainer checklist: **[docs/releasing.md](docs/releasing.md)**.
