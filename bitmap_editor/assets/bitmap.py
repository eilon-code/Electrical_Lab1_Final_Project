from dataclasses import dataclass
import numpy as np


@dataclass
class Bitmap:
    """Binary bitmap: 0 = transparent/background, 1 = set pixel."""
    width: int
    height: int
    pixels: np.ndarray

    def __post_init__(self):
        self.width = int(self.width)
        self.height = int(self.height)
        self.pixels = np.asarray(self.pixels, dtype=np.uint8)
        if self.pixels.shape != (self.height, self.width):
            raise ValueError(
                f"Expected pixel matrix shape {(self.height, self.width)}, "
                f"got {self.pixels.shape}"
            )
        self.pixels = (self.pixels != 0).astype(np.uint8)

    # ---- constructors -------------------------------------------------
    @classmethod
    def empty(cls, width: int, height: int):
        return cls(width, height, np.zeros((height, width), dtype=np.uint8))

    @classmethod
    def filled(cls, width: int, height: int):
        return cls(width, height, np.ones((height, width), dtype=np.uint8))

    def copy(self):
        return Bitmap(self.width, self.height, self.pixels.copy())

    def resized(self, width: int, height: int):
        """New bitmap, content anchored at the top-left corner."""
        out = Bitmap.empty(width, height)
        w, h = min(width, self.width), min(height, self.height)
        out.pixels[:h, :w] = self.pixels[:h, :w]
        return out

    # ---- editing ------------------------------------------------------
    def set_pixel(self, x: int, y: int, value: int):
        if 0 <= x < self.width and 0 <= y < self.height:
            self.pixels[y, x] = 1 if value else 0

    # ---- (de)serialisation -------------------------------------------
    def to_rows(self):
        """Compact, diff-friendly form: one string of 0/1 per row."""
        return ["".join("1" if v else "0" for v in row) for row in self.pixels]

    @classmethod
    def from_rows(cls, rows):
        height = len(rows)
        width = len(rows[0]) if height else 0
        arr = np.zeros((height, width), dtype=np.uint8)
        for y, row in enumerate(rows):
            if len(row) != width:
                raise ValueError("All rows must have the same length")
            for x, ch in enumerate(row):
                arr[y, x] = 1 if ch == "1" else 0
        return cls(width, height, arr)

    def to_dict(self):
        # Legacy single-bitmap format (kept so old files stay loadable)
        return {
            "width": self.width,
            "height": self.height,
            "pixels": self.pixels.tolist(),
            "pixel_semantics": "1=brick, 0=transparent",
        }

    @classmethod
    def from_dict(cls, data):
        return cls(data["width"], data["height"], data["pixels"])
