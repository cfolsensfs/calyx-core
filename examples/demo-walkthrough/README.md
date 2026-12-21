# Calyx demo walkthrough — Redis session cache example

**Purpose:** One coherent story for live demos, slide decks, and animated explainers. Read files **in order** (1 → 8), then optionally run the commands in section 9.

**Production:** Paste [`video-generation-prompt.txt`](video-generation-prompt.txt) into [Knowlify](https://knowlify.com), or open **`canvases/calyx-flow-demo.canvas.tsx`** in Cursor (**Editor view** → **Open Canvas**) for an interactive walkthrough.

---

## Read in order

| # | File | Stage |
|---|------|--------|
| 1 | [`00-problem-commit-message.txt`](00-problem-commit-message.txt) | The pain (thin commit) |
| 2 | [`01-install-commands.sh`](01-install-commands.sh) | Install |
| 3 | [`02-local-chat-log-snippet.md`](02-local-chat-log-snippet.md) | Capture — Cursor |
| 4 | [`03-inbox-stub.md`](03-inbox-stub.md) | Capture — git |
| 5 | [`04-reasoning-log.md`](04-reasoning-log.md) | Distill |
| 6 | [`05-ADR-0003-redis-session-cache.md`](05-ADR-0003-redis-session-cache.md) | Bind |
| 7 | [`06-latest-feedback.md`](06-latest-feedback.md) | Enforce |
| 8 | [`07-latest-status.md`](07-latest-status.md) | Actionable output |

---

## One-command demo

From a clone of calyx-core:

```bash
bash tooling/calyx-demo.sh
```

That builds a throwaway project, replays these fixtures, classifies the committed Redis change, and opens the generated UI. A committed copy of that page is [`ui/index.html`](ui/index.html). The same file is published from [`demo/sample/index.html`](../../demo/sample/index.html). Regenerate both with `make demo-sample`. A browser walkthrough that does not need Cursor is [`demo/index.html`](../../demo/index.html).

## Optional: regenerate live reports

From a Calyx-enabled project repo (not required to view fixtures):

```bash
bash .calyx/core/tooling/calyx-feedback-loop.sh --mode guided
bash .calyx/core/tooling/calyx-status-report.sh
bash .calyx/core/tooling/calyx-eow-governance.sh
```

---

## Narrative arc (one sentence per stage)

1. **Problem** — Commit says `fix cache`; the debate is gone.
2. **Install** — `calyx-setup-capture.sh` wires hooks once per machine.
3. **Capture** — Chat log + inbox stub = raw signal without transcript dumping.
4. **Distill** — Librarian turns raw signal into a reasoning log.
5. **Bind** — ADR ratifies what future work must respect.
6. **Enforce** — Feedback loop expects evidence on architecture changes.
7. **Output** — Status and EOW reports say what to do next.
