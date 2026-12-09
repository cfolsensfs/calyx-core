# What ships in calyx-core

This is the inventory that used to lead the README. Nothing here was removed from the bundle.

| Deliverable | Location |
|-------------|----------|
| **Brain bundle** (constitution, prompts, master taxonomy, ADR/reasoning templates) | `constitution/`, `prompts/`, `taxonomy/`, `templates/` |
| **New project creation (generic)** | **`tooling/scaffold-cursor-app.sh`** + **`templates/app-scaffold/`** |
| **New project + GitHub push (optional SFS flow)** | **`tooling/create-sfs-workspace.sh`** (wraps the scaffold; needs `gh` for remote create) |
| **Project-creation guide** | **`docs/new-project.md`** — prerequisites, flags, env vars, what gets created |
| **First run / onboarding** | **`docs/first-run.md`** — prerequisites + **why**, checklist; **`tooling/calyx-verify-capture.sh`** — guardrail checks; scaffolds add **`SETUP_CALYX.md`** + **`.github/workflows/calyx-verify.yml`** (non-blocking) |
| **UX flow (Mermaid)** | **`docs/ux-flow.md`** — from “incorporate Calyx” to day-to-day habits |
| **Work rhythm (Mermaid)** | **`docs/workflow.md`** — reasoning, ADRs, specialists, checkpoint (**living doc**) |
| **Glossary (ccl / col / cpl)** | **`docs/glossary.md`** |
| **Org vs projects** | **`docs/org-and-projects.md`** — studio/agency → many repos; Calyx shape independent of disk |
| **Capture (v1 baseline)** | **`tooling/calyx-setup-capture.sh`** — git post-commit + Cursor hooks; **`docs/automation.md`**, **`docs/cursor-local-chat-log.md`** |
| **Thin EOW governance** | **`tooling/calyx-eow-governance.sh`** (single weekly command), **`templates/eow-config.json`**, **`templates/eow-weekly-report.md`**, **`docs/eow-governance.md`** |
| **Durable record, sweep, journal, report card, dashboard, best practice, UI** | **`tooling/calyx-record.sh`**, **`tooling/calyx-record-sweep.sh`**, **`tooling/calyx-journal.sh`**, **`tooling/calyx-report.sh`**, **`tooling/calyx-dashboard.sh`**, **`tooling/calyx-best-practice.sh`**, **`tooling/calyx-ui.sh`**, **`docs/calyx-record.md`** — memory outlives the product branch; the journal shows verdicts; the card is one row per artifact; the dashboard groups by thread; the best-practice gate stays closed until a human marks `Share: org`; the UI is three local pages |
| **Calyx Status report (v1)** | **`tooling/calyx-status-report.sh`** — `latest-status.md` + JSON under **`.calyx/reasoning/reports/status/`**; **`docs/calyx-status-report.md`** |
| **Cursor model routing** | **`templates/cursor-model-routing/`** — scaffold → `agents/MODEL-ROUTING.md` + `.cursor/rules/model-routing.mdc` (**`--no-model-routing`** to skip); optional **Agent context** on reasoning/ADR |
| **Knowledge feedback loop** | **`tooling/calyx-feedback-loop.sh`** (classify -> policy -> remediation), **`templates/feedback-config.json`**, **`docs/feedback-loop.md`**; scaffold adds optional **`.github/workflows/calyx-feedback.yml`**, PR/issue Calyx templates |
| **ADR adoption checklist** | **`docs/adr-adoption-checklist.md`** — how ADRs backflow into planning, review, CI policy, and weekly governance |
| **Agent roles / org lift / taxonomy prompts** | **`tooling/calyx-install-agent-roles.sh`** → **`.calyx/AGENT_ROLES.md`**; **`prompts/org-lift-cadence.txt`**, **`prompts/promote-cpl-to-col.txt`**, **`prompts/librarian-taxonomy-sync.txt`**; **`prompts/README.md`** |
| **Code quality defaults (new repos)** | Scaffold **`templates/app-scaffold/`** — **`.editorconfig`**, **`.prettierrc.json`**, **`.prettierignore`**; norms in **`AGENTS.md`** / **`docs-GIT.md`** |
| **Machine index** | `manifest.yaml` |
| **Cutting releases** | **`docs/releasing.md`** — maintainers, tags (**`v1.2.0`** current), pre-flight checklist |
| **GitHub** | **`docs/github-repository-setup.md`** — visibility, description, releases, traffic |
| **Changelog** | **`CHANGELOG.md`** |
| **License** | **`LICENSE`** (MIT) |
| **Philosophy** | **`docs/philosophy.md`** — stewardship vs extraction; epistemic framing |
| **Why Calyx now (one page)** | **`docs/why-calyx-now.md`** — org intelligence vs solo speed; capture; boundaries |
| **Experiments and future directions** | **`docs/experiments-and-future.md`** — design notes, **status legend**, **scope recap**; optional processes not bundled as `tooling/` |
| **Impact telemetry (reference)** | **`docs/impact-telemetry.md`** — optional metrics, release-boundary audits, ROI estimates; no dedicated runner in this repo |
| **Scope: governance vs deferred metrics** | **`docs/decisions/ADR-0001-governance-feedback-and-deferred-telemetry.md`** — what ships in `tooling/` vs **parked** continuous impact/scoring |
| **Cursor-first showcase (partner brief)** | **`docs/cursor-first-showcase.md`** — architecture, touchpoints, and demo flow for Cursor-native Calyx |
| **Animated flow (production guide)** | **`docs/calyx-animated-flow.md`** + **`examples/demo-walkthrough/`** + **`canvases/calyx-flow-demo.canvas.tsx`** (interactive) |
| **Offline demo** | **`tooling/calyx-demo.sh`**, **`demo/index.html`**, **`examples/demo-walkthrough/ui/index.html`** |
| **One report commit** | **`tooling/calyx-publish-reports.sh`** — journal, card, dashboard, best practice, UI, and sweep |
