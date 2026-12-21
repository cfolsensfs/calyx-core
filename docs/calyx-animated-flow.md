# Calyx animated flow — storyboard and production guide

Use this page to produce a **60–90 second animated explainer**: install → capture → distill → enforce → actionable output.

**Fixture files** (same Redis example throughout): [`examples/demo-walkthrough/`](../examples/demo-walkthrough/).

**Interactive canvas:** [`canvases/calyx-flow-demo.canvas.tsx`](../canvases/calyx-flow-demo.canvas.tsx) — must live under `canvases/` for **Open Canvas**. Use **Editor view** → **Open Canvas**, or open the file from the explorer.

---

## Recommended tool

| Priority | Tool | Why |
|----------|------|-----|
| **1 — Start here** | **[Knowlify](https://knowlify.com)** | Upload this doc, the demo walkthrough README, or paste [`examples/demo-walkthrough/video-generation-prompt.txt`](../examples/demo-walkthrough/video-generation-prompt.txt). Best fit for **doc/prompt → narrated animated explainer** with scene editing and re-render. |
| **2 — Whiteboard style** | **[VideoScribe](https://www.videoscribe.co)** or **[Powtoon](https://www.powtoon.com)** | Hand-drawn / template motion; strong for **folder trees and arrows**. Use the scene table below frame-by-frame. |
| **3 — Deck + video** | **[Fliki](https://fliki.ai)** | If you also want a **slide deck** from the same script and a one-click narrated export. |
| **4 — Free MVP** | **[Gamma](https://gamma.app)** + screen record | Generate slides from the narrator script; record while stepping through [`examples/demo-walkthrough/`](../examples/demo-walkthrough/) in Cursor. No animation tool required. |

**Not recommended as the primary Calyx demo:** avatar-only tools (Synthesia, HeyGen) — they read well for training, but Calyx is **Git- and file-shaped**; show paths and artifacts, not a talking head alone.

---

## Production workflow (Knowlify)

1. Open Knowlify → **Platform** (self-serve).
2. Paste the contents of **`examples/demo-walkthrough/video-generation-prompt.txt`** (or upload `examples/demo-walkthrough/README.md` plus this file).
3. Pick a **clean minimal tech** visual style (not corporate stock footage).
4. Review the **storyboard** before full render; fix scene order to match the table below.
5. Export **1080p**; optional: burn in path labels (`.calyx/reasoning/inbox/`, etc.).

---

## Master flow

```mermaid
flowchart LR
  subgraph install [1. Install]
    A[Scaffold or add .calyx/core] --> B[calyx-setup-capture.sh]
    B --> C[Restart Cursor + verify]
  end

  subgraph capture [2. Capture]
    D[Cursor session] --> E[local/chat-log/]
    F[git commit] --> G[inbox stub]
  end

  subgraph distill [3. Distill]
    E --> H[Librarian / distill]
    G --> H
    H --> I[reasoning log]
    I --> J{binds future?}
    J -->|yes| K[ADR]
  end

  subgraph enforce [4. Enforce]
    L[PR / diff] --> M[feedback loop]
    M --> N[evidence or override]
  end

  subgraph output [5. Actionable]
    O[status report]
    P[EOW governance]
    Q[PR links]
  end

  install --> capture
  capture --> distill
  distill --> enforce
  enforce --> output
```

---

## Scene storyboard (~75 seconds)

Running example: **team adds Redis session cache** (fixtures in `examples/demo-walkthrough/`).

| Scene | Sec | Visual | On-screen text | Narrator |
|-------|-----|--------|----------------|----------|
| 0 Cold open | 5 | Chat fades; commit `fix cache` only | Where did the why go? | Your best thinking happens in AI sessions. Commits rarely remember it. |
| 1 Install | 8 | Terminal: `calyx-setup-capture.sh` → hook checkmarks | Install capture | One command wires Git and Cursor to capture — to remember, not to spy. |
| 2 Workspace | 5 | Cursor opens repo; `.calyx/` tree expands | Open repo root | Calyx lives beside your code, versioned in Git. |
| 3 Session | 10 | Chat + lines into `local/chat-log/` (gitignored) | Raw session trail | Turns append to a local chat log — raw material, short retention. |
| 4 Commit | 8 | `git commit` → `inbox/auto-*.md` appears | Inbox stub | After a real commit, a stub asks: reasoning worth keeping? |
| 5 Distill | 12 | Stub + chat → Librarian → `reasoning/*.md` | Distill → memory | Distill into reasoning logs — options, dead ends, outcome. |
| 6 Bind | 8 | Link to `ADR-0003`; supersede stamp on old ADR | Ratify decisions | When a choice binds future work, ratify it as an ADR. |
| 7 Enforce | 10 | Diff → feedback loop → PR needs ADR link | Apply + enforce | High-impact changes need evidence — or an explicit override. |
| 8 Output | 10 | Status + EOW + PR panels | Actionable next steps | Reports tell the team what to do next — not who to rank. |
| 9 Close | 4 | Loop: capture → distill → apply → enforce | Stewardship of reasoning | Capture. Distill. Apply. Enforce. Knowledge compounds. |

---

## 30-second social cut

Scenes **0, 1, 4, 5, 7, 9** only (~30s).

---

## Visual language

| Meaning | Draw it as |
|---------|------------|
| Automatic | Green pulse, machine icon |
| Human judgment | Hand / agent, edit cursor |
| Raw / gitignored | Dotted border on `local/chat-log/` |
| Durable / versioned | Solid border + Git icon on `.calyx/` |
| Policy | Gate on PR step |
| Actionable | Checklist with next actions |

Avoid: surveillance imagery, generic “AI brain,” Notion-style wiki UI.

---

## Related

- [cursor-first-showcase.md](cursor-first-showcase.md) — partner brief and live demo beats
- [why-calyx-now.md](why-calyx-now.md) — positioning copy for narration
- [ux-flow.md](ux-flow.md) — incorporation diagram
- [workflow.md](workflow.md) — ongoing rhythm
- [automation.md](automation.md) — what is automated vs manual
