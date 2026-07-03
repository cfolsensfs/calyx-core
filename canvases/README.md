# Cursor canvases

Interactive `.canvas.tsx` files for Cursor must live in this folder (`canvases/` at the repo root).

- **Calyx flow demo:** `calyx-flow-demo.canvas.tsx` — install → capture → distill → enforce → actionable output

## Open the rendered view (not source code)

**Clicking the file in the explorer opens the TSX source.** That is normal. Use one of these to see the interactive canvas:

### Option A — With the file open (fastest)

1. Open `canvases/calyx-flow-demo.canvas.tsx` (source tab is fine).
2. `Cmd+Shift+P` / `Ctrl+Shift+P`
3. Run **`Open visible inline canvas preview`**

### Option B — Canvas picker

1. Switch to **Editor** view (Open Canvas is often missing in Agents-only layout).
2. `Cmd+Shift+P` / `Ctrl+Shift+P`
3. Run **`Open Canvas`**
4. Pick **`calyx-flow-demo`**
5. If it is not in the short list, click **⋯ (Show more)** for the full sidebar.

### Option C — From agent chat

Ask in Cursor chat: *“Open and render `canvases/calyx-flow-demo.canvas.tsx` as a canvas”* — then click the **canvas card** in the agent reply (if one appears).

## If preview is blank or errors

- Update Cursor (Canvas needs a recent 3.x build).
- Restart Cursor, then try Option A again.
- Check **Help → Toggle Developer Tools → Console** for canvas server errors (known issue on some setups).

Fixtures referenced by the canvas remain under `examples/demo-walkthrough/`. Markdown fallback: `docs/calyx-animated-flow.md`.
