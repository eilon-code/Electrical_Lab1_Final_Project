import json
from pathlib import Path
from assets.bitmap import Bitmap
from assets.gallery import Gallery
from assets.project import Project

PROJECT_FILE = "bricks.bbproj.json"
LEGACY_FULL = "general_brick.json"
LEGACY_BROKEN = "general_half_broken_brick.json"


class AssetManager:
    """Folder layout (next to main.py):

        gallery/        general drawings, one .bitmap.json each  (part 1)
        compositions/   multi-layer projects built from them     (part 2)
        outputs/        exported files for the FPGA
    """

    def __init__(self, root=None):
        self.root = Path(root) if root else Path(__file__).resolve().parents[1]
        self.output_dir = self.root / "outputs"
        self.compositions_dir = self.root / "compositions"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.compositions_dir.mkdir(parents=True, exist_ok=True)
        self.gallery = Gallery(self.root / "gallery")

    # ---- single bitmap (first, legacy format; only used for migration) -
    def load_legacy_bitmap(self, name: str) -> Bitmap:
        path = self.output_dir / name
        return Bitmap.from_dict(json.loads(path.read_text(encoding="utf-8")))

    # ---- projects -----------------------------------------------------
    @property
    def project_path(self) -> Path:
        return self.compositions_dir / PROJECT_FILE

    def load_project(self, path) -> Project:
        return Project.load(path, self.gallery)

    def load_or_create_project(self) -> Project:
        """Open the project, migrating older layouts; else a fresh brick template."""
        if self.project_path.exists():
            return self.load_project(self.project_path)
        old = self.output_dir / PROJECT_FILE            # v1: pixels embedded in layers
        if old.exists():
            return self.load_project(old)
        try:                                            # v0: two single-bitmap files
            return Project.from_legacy_bitmaps(self.load_legacy_bitmap(LEGACY_FULL),
                                               self.load_legacy_bitmap(LEGACY_BROKEN), self.gallery)
        except (FileNotFoundError, ValueError, KeyError):
            return Project.new_brick(self.gallery)
