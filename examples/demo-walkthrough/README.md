# Calyx demo walkthrough — Redis session cache example

**Purpose:** One coherent story for live demos, slide decks, and animated explainers. Read files **in order** (1 → 8), then optionally run the commands in section 9.

**Production:** Paste [`video-generation-prompt.txt`](video-generation-prompt.txt) into [Knowlify](https://knowlify.com), or open **[`examples/calyx-flow-demo.canvas.tsx`](../calyx-flow-demo.canvas.tsx)** in Cursor (View → Open Canvas) for an interactive walkthrough.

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
