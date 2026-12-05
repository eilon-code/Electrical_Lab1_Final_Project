import re
from pathlib import Path
from generators.color_mapper import rgb888_to_rgb444


def _ident(text):
    return re.sub(r"\W+", "_", text).strip("_").lower() or "layer"


def _rows(mask):
    return ["".join("1" if v else "0" for v in row) for row in mask]


def export_asset_mask(asset, path):
    """One gallery drawing as a 1-bit mask, $readmemb style (one row per line, x=0 first)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(asset.bitmap.to_rows()) + "\n", encoding="ascii")
    return path


def export_layer_masks(project, variant, out_dir):
    """One full-canvas 1-bit mask per layer plus a colours header.

    <variant>_<index>_<layer>.mem : $readmemb-compatible, one row per line, leftmost
                                    pixel first (so bit [W-1] of the word is x=0).
    <variant>_colors.svh          : RGB444 colour of every layer as a localparam.
    Layers are listed bottom -> top, so a higher index wins on overlap.
    """
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    layers = project.variants[variant]
    lines = [f"// Layer colours for variant '{variant}' (RGB444), bottom -> top",
             f"localparam int {variant.upper()}_LAYER_COUNT = {len(layers)};"]
    for i, layer in enumerate(layers):
        ident = _ident(layer.name)
        path = out_dir / f"{_ident(variant)}_{i}_{ident}.mem"
        path.write_text("\n".join(_rows(project.layer_mask(layer))) + "\n", encoding="ascii")
        written.append(path)
        lines.append(f"localparam logic [11:0] {variant.upper()}_LAYER{i}_{ident.upper()}_COLOR = "
                     f"12'h{rgb888_to_rgb444(layer.color):03X};")
    svh = out_dir / f"{_ident(variant)}_colors.svh"
    svh.write_text("\n".join(lines) + "\n", encoding="ascii")
    written.append(svh)
    return written
