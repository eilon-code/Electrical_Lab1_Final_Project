# Brick Breaker Bitmap Editor

Python/PySide6 editor for boolean bitmaps, built around two separate parts.

## Setup (Windows / Anaconda)

```powershell
conda create -n brick-editor python=3.11 -y
conda activate brick-editor
pip install -r requirements.txt
python main.py
```

## Folder layout

| Folder | Content |
|---|---|
| `gallery/` | Part 1: general drawings, one `<name>.bitmap.json` each (1-bit mask + default colour) |
| `compositions/` | Part 2: multi-layer projects (`bricks.bbproj.json`) built from gallery drawings |
| `outputs/` | Exported files for the FPGA (`.sv`, `.mem`, `.hex`, ...) |

## Part 1 - Gallery editor (tab 1)

Draw single bitmaps (Pencil, Eraser, Fill, Line, Rectangle, Filled rect; right mouse
erases; Ctrl+Z / Ctrl+Y). New / Duplicate / Rename / Delete manage the gallery. Each drawing
can have different dimensions. The colour is only the default used when the drawing is added as a layer.
Unsaved edits are flagged with `*` in the title; you are asked before switching drawings.

## Part 2 - Composer (tab 2)

- A **project** has a canvas size and several **variants** (`full`, `broken`, ...).
- A **variant** is a stack of **layers**; each layer *references* a gallery drawing
  (double-click a drawing, or "Add selected drawing as layer"), with its own X/Y offset and colour.
- Layers are live links: edit a drawing in part 1 and every composition using it updates.
  Renaming a drawing updates the references; deleting one leaves "missing" layers.
- Drag on the canvas to move the active layer; clicking a pixel selects the topmost layer there.
- **Copy drawing** (button / Ctrl+C) copies the drawing of the active layer; see "Copy / paste" below.

## Copy / paste

Copy works on both tabs: in the Gallery editor it copies the open drawing, in the Composer it
copies the drawing of the active layer. Paste works **only in the Gallery editor**: it puts the copied
drawing onto the open one at its top-left corner (clipped to the open drawing's size).
`Ctrl+V` merges (existing pixels stay), `Ctrl+Shift+V` replaces the open drawing's content.
Each paste is a single undo step.

## Keyboard shortcuts

| Key | Action |
|---|---|
| Ctrl+N / Ctrl+O | New drawing / Open project |
| Ctrl+S | Save (open drawing if edited + project) |
| Ctrl+Shift+S | Save project as |
| Ctrl+Z / Ctrl+Y (Ctrl+Shift+Z) | Undo / Redo (of the current tab) |
| Ctrl+C | Copy drawing (editor: open drawing, composer: active layer's drawing) |
| Ctrl+V / Ctrl+Shift+V | Paste onto / replace open drawing (editor tab only) |
| Ctrl+D / F2 | Duplicate / Rename drawing (editor tab) or layer (composer tab) |
| Ctrl+1 / Ctrl+2 | Gallery editor / Composer tab |
| Ctrl+E | Export brick SystemVerilog |
| Ctrl+Q | Quit |
| P / E / F / L / R / Shift+R | Tools: Pencil / Eraser / Fill / Line / Rectangle / Filled rect (editor tab) |
| Ctrl+L | Add selected gallery drawing as layer (composer tab) |
| Delete | Delete active layer (composer tab) |
| Ctrl+] / Ctrl+[ | Move layer up / down (composer tab) |
| Ctrl+H | Show / hide active layer (composer tab) |
| Ctrl+Shift+N | New variant (composer tab) |
| Arrow keys (Shift = 8 px) | Move the active layer while the canvas has focus (click it first) |

## Export

- **Brick SystemVerilog module** (`.sv`): masks of variants `full` and `broken` (OR of visible
  layers) as constants + one module serving N bricks.
- **Layer masks + colors**: a full-canvas `.mem` ($readmemb) per layer + an `.svh` with RGB444 colours.
- **Selected drawing as mask** (`.mem`), plus PNG / BMP / RGB444 HEX / MIF of the flattened variant.

```systemverilog
brick_bitmap #(.N_BRICKS(NUM_BRICKS), .OFFSET_W(11)) bricks_bm (
    .offsetX    (offsetX),      // [N-1:0][10:0]  pixelX - brickX[i]
    .offsetY    (offsetY),      // [N-1:0][10:0]  pixelY - brickY[i]
    .broken     (broken),       // [N-1:0]
    .drawRequest(brickDraw)     // [N-1:0]
);
```
Negative offsets wrap to a large unsigned value and fail the range check. Gate with your own
"brick alive" bit and pick the colour per brick in the parent module.

## Older files

Old layouts are migrated on first start: the two original `outputs/general_*.json` files and
v1 projects (pixels embedded in layers) become gallery drawings referenced by layers.
