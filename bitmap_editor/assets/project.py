import json
from pathlib import Path
import numpy as np

from assets.bitmap import Bitmap
from assets.layer import Layer, hex_to_color

FORMAT_VERSION = 2


class Project:
    """A composition: a canvas plus several *variants*, each a stack of layers.

    Layers reference drawings in the gallery (see Layer). Order: index 0 is
    the bottom layer, the last one is drawn on top.
    """

    def __init__(self, width: int, height: int, gallery):
        self.width = int(width)
        self.height = int(height)
        self.gallery = gallery
        self.variants: dict[str, list[Layer]] = {}

    # ---- variants -----------------------------------------------------
    def add_variant(self, name: str, copy_from: str | None = None):
        if name in self.variants:
            raise ValueError(f"Variant '{name}' already exists")
        self.variants[name] = [l.copy() for l in self.variants[copy_from]] if copy_from else []

    def rename_variant(self, old: str, new: str):
        if new in self.variants and new != old:
            raise ValueError(f"Variant '{new}' already exists")
        self.variants = {(new if k == old else k): v for k, v in self.variants.items()}

    def remove_variant(self, name: str):
        if len(self.variants) <= 1:
            raise ValueError("A project needs at least one variant")
        del self.variants[name]

    # ---- gallery references -------------------------------------------
    def uses_asset(self, name: str) -> bool:
        return any(l.asset == name for ls in self.variants.values() for l in ls)

    def rename_asset(self, old: str, new: str):
        for ls in self.variants.values():
            for l in ls:
                if l.asset == old:
                    if l.name == old:
                        l.name = new
                    l.asset = new

    def missing_assets(self):
        return sorted({l.asset for ls in self.variants.values() for l in ls
                       if l.asset not in self.gallery})

    # ---- rendering ----------------------------------------------------
    def layer_mask(self, layer: Layer) -> np.ndarray:
        """The layer's drawing placed on the canvas, clipped. (H, W) uint8."""
        out = np.zeros((self.height, self.width), dtype=np.uint8)
        asset = self.gallery.get(layer.asset)
        if asset is None:
            return out
        src = asset.bitmap.pixels
        sh, sw = src.shape
        x0, y0 = max(layer.x, 0), max(layer.y, 0)
        x1, y1 = min(layer.x + sw, self.width), min(layer.y + sh, self.height)
        if x1 > x0 and y1 > y0:
            out[y0:y1, x0:x1] = src[y0 - layer.y:y1 - layer.y, x0 - layer.x:x1 - layer.x]
        return out

    def mask(self, variant: str, only_visible=True) -> np.ndarray:
        """OR of all (visible) layers: the bool 'DrawRequest' shape."""
        out = np.zeros((self.height, self.width), dtype=np.uint8)
        for layer in self.variants[variant]:
            if layer.visible or not only_visible:
                out |= self.layer_mask(layer)
        return out

    def composite(self, variant: str, background=(0, 0, 0)) -> np.ndarray:
        """(H, W, 3) uint8 image. Higher layers overwrite lower ones."""
        img = np.empty((self.height, self.width, 3), dtype=np.uint8)
        img[:, :] = background
        for layer in self.variants[variant]:
            if layer.visible:
                img[self.layer_mask(layer).astype(bool)] = layer.color
        return img

    def resize(self, width: int, height: int):
        """Canvas size only; drawings and offsets are untouched."""
        self.width, self.height = int(width), int(height)

    # ---- persistence --------------------------------------------------
    def to_dict(self):
        return {
            "format": "bitmap-editor-project", "version": FORMAT_VERSION,
            "width": self.width, "height": self.height,
            "variants": {n: {"layers": [l.to_dict() for l in ls]} for n, ls in self.variants.items()},
        }

    @classmethod
    def from_dict(cls, data, gallery):
        version = data.get("version", 1)
        if version == 1:
            return cls._from_v1(data, gallery)
        if version != FORMAT_VERSION:
            raise ValueError(f"Unsupported project version {version}")
        proj = cls(data["width"], data["height"], gallery)
        for name, v in data["variants"].items():
            proj.variants[name] = [Layer.from_dict(l) for l in v["layers"]]
        if not proj.variants:
            raise ValueError("Project has no variants")
        return proj

    def save(self, path):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_dict(), indent=1), encoding="utf-8")
        return path

    @classmethod
    def load(cls, path, gallery):
        return cls.from_dict(json.loads(Path(path).read_text(encoding="utf-8")), gallery)

    # ---- migration / templates ---------------------------------------
    @classmethod
    def _from_v1(cls, data, gallery):
        """Old format: every layer embedded its own pixels -> move them into the gallery."""
        proj = cls(data["width"], data["height"], gallery)
        for vname, v in data["variants"].items():
            layers = []
            for ld in v["layers"]:
                color = hex_to_color(ld.get("color", "#e74c3c"))
                asset = gallery.import_bitmap(f"{ld['name']}_{vname}", Bitmap.from_rows(ld["rows"]), color)
                layers.append(Layer(asset, ld["name"], 0, 0, color,
                                    ld.get("visible", True), ld.get("locked", False)))
            proj.variants[vname] = layers
        if not proj.variants:
            raise ValueError("Project has no variants")
        return proj

    @classmethod
    def from_legacy_bitmaps(cls, full: Bitmap, broken: Bitmap, gallery):
        """Two single-bitmap JSON files (the very first format)."""
        if (full.width, full.height) != (broken.width, broken.height):
            raise ValueError("Legacy bitmaps differ in size")
        proj = cls(full.width, full.height, gallery)
        proj.variants["full"] = [Layer(gallery.import_bitmap("brick_full", full), "Brick")]
        proj.variants["broken"] = [Layer(gallery.import_bitmap("brick_broken", broken), "Brick")]
        return proj

    @classmethod
    def new_brick(cls, gallery, width=32, height=16):
        body = Bitmap.empty(width, height)
        body.pixels[1:height - 1, 1:width - 1] = 1
        proj = cls(width, height, gallery)
        proj.variants["full"] = [Layer(gallery.import_bitmap("brick_full", body), "Brick")]
        proj.variants["broken"] = [Layer(gallery.import_bitmap("brick_broken", body), "Brick")]
        return proj
