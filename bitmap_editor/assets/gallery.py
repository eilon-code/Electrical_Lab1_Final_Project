"""The gallery: general-purpose drawings, one file each, in a dedicated folder.

    gallery/<name>.bitmap.json  ->  {"width", "height", "default_color", "rows": ["0101..", ...]}
"""
import json
import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from assets.bitmap import Bitmap
from assets.layer import color_to_hex, hex_to_color

DEFAULT_COLOR = (231, 76, 60)
SUFFIX = ".bitmap.json"
_NAME_RE = re.compile(r"^[\w\- ]{1,64}$")


def valid_name(name: str) -> bool:
    """Names become file names, so only letters, digits, '_', '-' and spaces."""
    return bool(_NAME_RE.match(name)) and name == name.strip()


def safe_name(text: str, fallback="asset") -> str:
    s = re.sub(r"[^\w\- ]+", "_", text).strip()[:64].strip()
    return s or fallback


@dataclass
class Asset:
    name: str
    bitmap: Bitmap
    default_color: tuple = DEFAULT_COLOR

    def to_dict(self):
        return {
            "format": "bitmap-asset", "version": 1,
            "width": self.bitmap.width, "height": self.bitmap.height,
            "default_color": color_to_hex(self.default_color),
            "rows": self.bitmap.to_rows(),
        }

    @classmethod
    def from_dict(cls, name, d):
        return cls(name, Bitmap.from_rows(d["rows"]), hex_to_color(d.get("default_color", "#e74c3c")))


class Gallery:
    def __init__(self, folder):
        self.folder = Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)
        self._assets: dict[str, Asset] = {}
        self._listeners = []
        self.errors: list[str] = []
        self.reload_all()

    # ---- notification (plain callbacks, no Qt dependency) -----------------
    def add_listener(self, fn):
        self._listeners.append(fn)

    def _notify(self):
        for fn in self._listeners:
            fn()

    # ---- queries -----------------------------------------------------------
    def names(self):
        return sorted(self._assets, key=str.lower)

    def __contains__(self, name):
        return name in self._assets

    def get(self, name) -> Asset | None:
        return self._assets.get(name)

    def exists_ci(self, name, ignore=None):
        return any(n.lower() == name.lower() and n != ignore for n in self._assets)

    def unique_name(self, base):
        name, i = base, 2
        while self.exists_ci(name):
            name = f"{base}_{i}"
            i += 1
        return name

    # ---- disk --------------------------------------------------------------
    def _path(self, name):
        if not valid_name(name):
            raise ValueError("Name may only contain letters, digits, space, '_' and '-'")
        return self.folder / (name + SUFFIX)

    def _write(self, asset):
        path = self._path(asset.name)
        tmp = path.with_name(path.name + ".tmp")
        tmp.write_text(json.dumps(asset.to_dict(), indent=1), encoding="utf-8")
        tmp.replace(path)

    def _read(self, name):
        return Asset.from_dict(name, json.loads(self._path(name).read_text(encoding="utf-8")))

    def reload_all(self):
        self._assets.clear()
        self.errors.clear()
        for path in sorted(self.folder.glob("*" + SUFFIX)):
            name = path.name[: -len(SUFFIX)]
            try:
                self._assets[name] = self._read(name)
            except Exception as exc:
                self.errors.append(f"{path.name}: {exc}")
        self._notify()

    def reload(self, name):
        """Throw away unsaved edits of one drawing."""
        self._assets[name] = self._read(name)
        self._notify()

    # ---- mutations ---------------------------------------------------------
    def add(self, asset: Asset):
        if self.exists_ci(asset.name):
            raise ValueError(f"'{asset.name}' already exists")
        self._write(asset)
        self._assets[asset.name] = asset
        self._notify()
        return asset

    def create(self, name, width, height, color=DEFAULT_COLOR):
        return self.add(Asset(name, Bitmap.empty(width, height), tuple(color)))

    def save(self, name):
        self._write(self._assets[name])

    def duplicate(self, name, new_name):
        src = self._assets[name]
        return self.add(Asset(new_name, src.bitmap.copy(), src.default_color))

    def rename(self, old, new):
        if self.exists_ci(new, ignore=old):
            raise ValueError(f"'{new}' already exists")
        old_path, new_path = self._path(old), self._path(new)
        if old_path.exists():
            old_path.rename(new_path)
        asset = self._assets.pop(old)
        asset.name = new
        self._assets[new] = asset
        if not new_path.exists():
            self._write(asset)
        self._notify()

    def delete(self, name):
        path = self._path(name)
        if path.exists():
            path.unlink()
        self._assets.pop(name, None)
        self._notify()

    def import_bitmap(self, base, bitmap, color=DEFAULT_COLOR):
        """Add a drawing, or reuse an identical one already stored under base / base_N."""
        base = safe_name(base)
        name, i = base, 2
        while name in self._assets:
            if np.array_equal(self._assets[name].bitmap.pixels, bitmap.pixels):
                return name
            name = f"{base}_{i}"
            i += 1
        self.add(Asset(name, bitmap.copy(), tuple(color)))
        return name
