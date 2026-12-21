# Changelog

All notable changes to this bundle are documented here. The **Git tag** (e.g. **`v1.3.0`**) is what consumer repos should pin in `.calyx/core`. The **`manifest.yaml` -> `version`** field is a monotonic bundle index for drift tooling and may differ from the tag.

## v1.3.0 — 2026-12-21

**Recommended pin for new projects.** Replaces **v1.2.0** (2026-11-04). Bundle index **1.7.9** in `manifest.yaml`. Constitution **v1** and the `.calyx/` mounts are unchanged.

The demo is on the pin. A newcomer can see the learning payoff in two minutes without a Cursor session, then adopt capture the same way as before.

- **`tooling/calyx-demo.sh`** — offline Redis walkthrough. Opens the generated UI. **`make demo-sample`** refreshes the committed page.
- **`demo/index.html`** — six-stage browser walkthrough. **`.github/workflows/pages.yml`** publishes `demo/`. Hosted at the repository Pages URL when the source is **GitHub Actions**.
- Canvas **`canvases/calyx-flow-demo.canvas.tsx`** starts on Problem and shows artifact excerpts inline for all six stages.
- **`tooling/calyx-feedback-loop.sh --base <ref>`** — classify commits on a clean tree.
- **`tooling/calyx-publish-reports.sh`** — journal, report card, dashboard, best practice, UI, and sweep in one `calyx/record` commit. A repeat with the same inputs does not commit.
- UI table cells render bold, inline code, and relative links after HTML escaping. Scheme URLs stay text.
- README leads with the walkthrough. The deliverables table moved to **`docs/deliverables.md`**. **`docs/README.md`** groups the docs. CI runs unit tests, `bash -n`, and shellcheck.

**Adopt:** `cd .calyx/core && git fetch && git checkout v1.3.0`, then from the project root `bash .calyx/core/tooling/calyx-setup-capture.sh` and `bash .calyx/core/tooling/calyx-verify-capture.sh`. Commit the submodule pointer in the project repo. Record an ADR in the project if a new rhythm becomes theirs.

This release does not rewrite existing ADR Decision text, backfill skipped weeks, score people, promote a project corpus into `.calyx/org/`, or change the constitution mounts.

## 1.7.9 (manifest) — Demo, onboarding, one report commit

Ships in **`v1.3.0`**.

- **`tooling/calyx-demo.sh`** — offline Redis walkthrough. Opens the generated UI. **`make demo-sample`** refreshes the committed page.
- **`demo/index.html`** — six-stage browser walkthrough. **`.github/workflows/pages.yml`** publishes `demo/`.
- **`tooling/calyx-feedback-loop.sh --base <ref>`** — classify commits on a clean tree.
- **`tooling/calyx-publish-reports.sh`** — journal, report card, dashboard, best practice, UI, and sweep in one `calyx/record` commit. A repeat with the same inputs does not commit.
- UI table cells render bold, inline code, and links after HTML escaping.
- README leads with the walkthrough. The deliverables table moved to **`docs/deliverables.md`**. **`docs/README.md`** groups the docs.

## v1.2.0 — 2026-11-04

Replaced by **v1.3.0** as the recommended pin. Bundle index **1.7.8** in `manifest.yaml`. Constitution **v1** and the `.calyx/` mounts are unchanged.

Memory now outlives the product branch. **`calyx/record`** holds `.calyx/reasoning/` (except `inbox/`), `.calyx/decisions/`, and `.calyx/taxonomy/local-tags.yaml`. The copy runs on commit and on Cursor stop without checking that branch out. New filenames union. A conflicting edit to an existing ADR stays put and becomes a note under `.calyx/reasoning/record-conflicts/`. The note is not a winner.

What counts as current comes from the status line plus Supersedes / Superseded-by. Legal tokens are `proposed`, `ratified`, `superseded`, and `abandoned`. A proposed superseder is not current policy. Decision prose is not policy.

The Friday sweep reads `calyx/record` and writes these pages back onto it:

- **Build journal** — verdicts for a finished log. A log with no options table stays unfinished.
- **Report card** — one row per log and ADR. Artifact counts only. No person score.
- **Dashboard** — the same fields on one page, grouped by thread.
- **Best practice** — the gate stays closed until a human adds `.calyx/reasoning/practices/<name>.md` with `Share: org`. Logs, ADRs, and digests are not candidates.
- **UI** — Operating, Learned, and Best practice in `.calyx/reasoning/reports/ui/index.html`. No network assets.

A missed Friday stays a gap. A gap over 14 days names the skipped Fridays. 10th Man is not triggered, triggered and unwritten, or written. A pointer inside a feature log is not a written pass. Inbox emptiness is not a health signal.

Also in this pin, untagged on `main` since **v1.1.0**: org-lift cadence, thin end-of-week governance, scaffold formatting defaults, the knowledge feedback loop, the status report, the ADR adoption checklist, and the Cursor model-routing kit. Continuous impact scoring stays parked ([ADR-0001](docs/decisions/ADR-0001-governance-feedback-and-deferred-telemetry.md)).

**Adopt:** `cd .calyx/core && git fetch && git checkout v1.2.0`, then from the project root `bash .calyx/core/tooling/calyx-setup-capture.sh` and `bash .calyx/core/tooling/calyx-verify-capture.sh`. Record an ADR in the project if the journal, report card, dashboard, or Friday sweep becomes part of the team's rhythm. Protect the remote `calyx/record` branch against force-push and deletion. Ordinary pushes still need to work, because the sweep publishes there.

New scaffolds include `.github/workflows/calyx-record.yml`. It checks out the default branch, because `calyx/record` does not contain the script.

This release does not rewrite existing ADR Decision text, backfill skipped weeks, score people, or promote a project corpus into `.calyx/org/`.

## 1.7.8 (manifest) — Durable record, status resolver, catch-up sweep

- **`tooling/calyx-record.sh`** — keeps `calyx/record` as memory that outlives the product branch. Copies `.calyx/reasoning/` (not `inbox/`), `.calyx/decisions/`, and `.calyx/taxonomy/local-tags.yaml` on commit and on Cursor stop, without checking the branch out. New filenames union. A conflicting edit to an existing ADR stays put and becomes a note under `.calyx/reasoning/record-conflicts/`.
- **`calyx-setup-capture.sh`** installs that hook. **`calyx-verify-capture.sh`** checks it.
- **`tooling/calyx_resolve.py`** — policy comes from the status line plus Supersedes / Superseded-by. Legal tokens are proposed, ratified, superseded, abandoned. A proposed superseder is not current.
- **`tooling/calyx-report.sh`** — report card on `calyx/record`. One row per log and ADR. No person score. No Decision prose.
- **`tooling/calyx-dashboard.sh`** — one page grouped by thread: scope, current policy, status token, supersedes, ratified date, open-action age, sweep gaps, digest gaps when a digest already exists, and 10th Man state. No person score. No recommended pattern.
- **`tooling/calyx-best-practice.sh`** — best-practice page on `calyx/record`. The gate stays closed until a human adds a practice file with `Share: org`. Logs, ADRs, and digests are not candidates.
- **`tooling/calyx-journal.sh`** — Build Journal on `calyx/record`. Verdicts for finished logs. A missing options table stays unfinished and the rest of that file is not copied onto the page.
- **`tooling/calyx-ui.sh`** — three local pages (Operating, Learned, Best practice) at `.calyx/reasoning/reports/ui/index.html`. The sweep writes that file. A closed gate recommends no pattern. Decision prose stays off the page.
- **`tooling/calyx-record-sweep.sh`** — catch-up sweep written back onto `calyx/record`. Also writes the journal, the UI pages, and the other reports. A gap over 14 days names the skipped Fridays. Logs without an options table stay unfinished. 10th Man is not triggered, triggered and unwritten, or written. Inbox emptiness is not a health signal.
- Scaffold workflow **`templates/app-scaffold/github-workflows-calyx-record.yml`** — Friday schedule, and again on push to `calyx/record` when the latest sweep is older than seven days.

## 1.7.7 (manifest) — Cursor model routing + Agent context in artifacts

- New templates: **`templates/cursor-model-routing/`** (`MODEL-ROUTING.md`, `model-routing.mdc`, `README.md`) — task-first model choice; useful with or without Calyx
- **`scaffold-cursor-app.sh`** — copies routing kit to `agents/` + `.cursor/rules/` by default; **`--no-model-routing`** to skip
- **`templates/app-scaffold/AGENTS.md`**, **`templates/project-agent-roles.md`** — model routing in Read first / agent index
- **Agent context (optional)** on **`templates/reasoning-log.md`**, **`adr.md`**, app-scaffold templates — model / tier / escalation (convention, not scoring)
- **`distill-inbox-stub-onepager.txt`**, **`import-distill-onepager.txt`** — preserve model metadata when distilling
- **`docs/cursor-first-showcase.md`**, **`docs/first-run.md`**, **`docs/experiments-and-future.md`** — demo beat; prerequisites; parked hook/telemetry capture (tiers C/D)

## 1.7.6 (manifest) — Calyx Status report (v1) + philosophy guardrail

- New runner: **`tooling/calyx-status-report.sh`** + **`tooling/calyx-status-report.py`** — writes **`.calyx/reasoning/reports/status/latest-status.md`** and **`latest-status.json`** (hooks, capture pulse, decision-memory counts, latest EOW/feedback pointers, org lift readiness; **no individual scoring**)
- New doc: **`docs/calyx-status-report.md`**
- **`docs/philosophy.md`** — **Status surfaces and metrics** subsection (artifact-level signals only; explicitly **not** comparative people metrics)
- Tests: **`tooling/tests/test_calyx_status_report.py`**

## 1.7.5 (manifest) — Cursor-first showcase brief

- New partner/demo brief: **`docs/cursor-first-showcase.md`** (Cursor-first architecture, integration touchpoints, 15-minute demo path)
- **`README.md`** and **`docs/workflow.md`** now link the showcase for outreach and operator onboarding
- **`manifest.yaml`** optional docs include the showcase doc
## 1.7.4 (manifest) — ADR adoption checklist and wiring

- New doc: **`docs/adr-adoption-checklist.md`** (planning, review, CI policy, and weekly governance checks to ensure ADR backflow into daily work)
- **`README.md`**, **`docs/workflow.md`**, **`docs/feedback-loop.md`**, **`docs/eow-governance.md`** now link to the checklist as the operational playbook
- **`manifest.yaml`** optional docs include **`docs/adr-adoption-checklist.md`**

## 1.7.3 (manifest) — ADR for governance scope; experiments legend + recap

- **`docs/decisions/ADR-0001-governance-feedback-and-deferred-telemetry.md`** — ratifies **shipped** EOW + feedback loop vs **deferred** continuous impact/scoring pipeline; points at experiments + impact-telemetry (**2026-05-07**)
- **`docs/experiments-and-future.md`** — **status legend** (not started / parked / won’t do), **scope recap** table, index rows with one-line reasons
- **`docs/eow-governance.md`**, **`docs/feedback-loop.md`**, **`docs/impact-telemetry.md`** — cross-links to ADR and deferred metrics traceability

## 1.7.2 (manifest) — documentation tone (fewer meta / setup prompts)

- **`docs/philosophy.md`** — **In one sentence** replaces GitHub-specific header labeling; topics list removed from philosophy (see hosting doc for `gh` topics example)
- **`docs/github-repository-setup.md`**, **`README.md`**, **`docs/experiments-and-future.md`**, **`docs/impact-telemetry.md`**, **`docs/workflow.md`**, **`docs/why-calyx-now.md`**, **`docs/new-project.md`** — less instructional framing in public descriptors; related-link blurbs shortened

## 1.7.1 (manifest) — experiments index + impact telemetry reference doc

- **`docs/experiments-and-future.md`** — index of design directions **not** shipped as first-class tooling; fork-friendly “thanks for cloning; here is what we thought about”
- **`docs/impact-telemetry.md`** — detailed **process + schema sketch** for ROI-style metrics; **release-boundary audits** as the recommended default; links to feedback-loop outputs
- **`README.md`**, **`docs/philosophy.md`**, **`docs/why-calyx-now.md`**, **`docs/github-repository-setup.md`** — explanatory copy refreshed for **EOW governance**, **feedback loop**, **org lift / taxonomy**, **scaffold quality defaults**, and **experiments** (not only **CHANGELOG**)
- **`docs/philosophy.md`** — **In one sentence** summary block; epistemic sections unchanged in intent
- **`.gitignore`** — ignore **`__pycache__/`** and **`*.py[cod]`**

## 1.7.0 (manifest) — knowledge feedback loop (capture -> distill -> apply -> enforce)

- New runner: **`tooling/calyx-feedback-loop.sh`** + **`tooling/calyx-feedback-loop.py`**
- New engine modules: `tooling/lib/feedback_classify.py`, `feedback_policy.py`, `feedback_override.py`, `feedback_render.py`
- New policy/config/docs: **`templates/feedback-config.json`**, **`docs/feedback-loop.md`**
- New scaffold integrations:
  - `.calyx/feedback-config.json`
  - `.github/workflows/calyx-feedback.yml`
  - PR/issue Calyx compliance templates
- New tests: classifier, policy, override, integration under `tooling/tests/`

## 1.6.1 (manifest) — code quality + formatting baseline in scaffolds

- Scaffold now includes **`.editorconfig`**, **`.prettierrc.json`**, and **`.prettierignore`**
- `templates/app-scaffold/cursorrules` explicitly enforces:
  - working software validation,
  - clear intent-focused code notes,
  - formatter/lint compliance before commit
- `templates/app-scaffold/AGENTS.md` and `docs-GIT.md` now include a concrete quality gate and Prettier usage guidance

## 1.6.0 (manifest) — thin EOW governance workflow

- New runner: **`tooling/calyx-eow-governance.sh`** (entrypoint) + **`tooling/calyx-eow-governance.py`**
- New templates: **`templates/eow-config.json`**, **`templates/eow-weekly-report.md`**
- New docs: **`docs/eow-governance.md`** plus workflow/automation/release integration
- New tests: **`tooling/tests/test_calyx_eow_governance.py`** (trigger/no-trigger, idempotence, overrides)

## 1.5.1 (manifest) — org lift cadence

- **`prompts/org-lift-cadence.txt`** — preferred name **org lift** for cpl → col; suggested cadence; assistant **nudge** rules at checkpoint (non-blocking)
- **`templates/calyx-closeout.md`** — org lift reminder step; **`AGENTS.md`**, **`workflow.md`**, **`automation.md`**, role index aligned

## v1.1.0 — 2026-05-02

**Recommended pin for new projects.** Includes everything from **v1.0.0**, plus **agent-assisted cpl → col** and **taxonomy sync** prompts, **`templates/librarian-taxonomy-review.md`**, **`.calyx/AGENT_ROLES.md`** via **`calyx-install-agent-roles.sh`** (hooked from **`calyx-setup-capture.sh`**), scaffold + verify updates. Bundle index **1.5.0** in `manifest.yaml`.

## 1.5.0 (manifest) — agent-assisted cpl → col + taxonomy

- New prompts: **`promote-cpl-to-col.txt`**, **`librarian-taxonomy-sync.txt`**
- Template: **`librarian-taxonomy-review.md`** (Librarian checklist)
- Project index: **`templates/project-agent-roles.md`** → **`.calyx/AGENT_ROLES.md`** via **`tooling/calyx-install-agent-roles.sh`**
- **`calyx-setup-capture.sh`** runs the installer after hooks; **`calyx-verify-capture.sh`** warns if the index is missing; **`scaffold-cursor-app.sh`** seeds **`AGENT_ROLES.md`** on new projects

## v1.0.0 — 2026-04-30

First **public** release of **calyx-core** as an open bundle: constitution, prompts, taxonomy, templates, capture tooling (Git + Cursor), and documentation—including [docs/philosophy.md](docs/philosophy.md) (stewardship of reasoning). Licensed under the [MIT License](LICENSE).
