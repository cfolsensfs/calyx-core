# Cursor canvases

Interactive `.canvas.tsx` files for Cursor live in this folder (`canvases/` at the repo root). Cursor discovers them here. The source path is `canvases/calyx-flow-demo.canvas.tsx`, not `examples/`.

- **Calyx flow demo:** `calyx-flow-demo.canvas.tsx` — Problem → Install → Capture → Distill & bind → Enforce → Actionable

## Open the preview

Clicking the file in the explorer opens the TypeScript source. The preview is a separate command.

1. Open `canvases/calyx-flow-demo.canvas.tsx`.
2. Open the command palette: `Cmd+Shift+P` (macOS) or `Ctrl+Shift+P` (Windows and Linux).
3. Run **Open visible inline canvas preview**.

That command renders the file you already have open.

To pick the canvas from a list instead:

1. Switch to the Editor view. **Open Canvas** is often missing in the Agents-only layout.
2. Open the command palette.
3. Run **Open Canvas**.
4. Pick **calyx-flow-demo**. If it is not in the short list, choose **Show more**.

From chat, you can ask to open `canvases/calyx-flow-demo.canvas.tsx` as a canvas, then click the canvas card in the reply if one appears.

## Blank preview

A blank pane usually means the canvas host did not attach, not that the file is empty.

- Update Cursor. Canvas needs a recent 3.x build.
- Close the preview tab, restart Cursor, reopen the file, and run **Open visible inline canvas preview** again.
- Open **Help → Toggle Developer Tools → Console** and look for a canvas server error. On some setups the preview stays blank until Cursor is restarted after that error.
- Confirm the file is under `canvases/` at the repo root. A copy under `examples/` is not discovered.

Fixtures the canvas quotes live under `examples/demo-walkthrough/`. The same story in markdown is `docs/calyx-animated-flow.md`. A browser copy that does not need Cursor is `demo/index.html`.
