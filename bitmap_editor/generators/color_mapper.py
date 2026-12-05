import numpy as np
from PIL import Image


def render_rgb(bitmap, brick_color=(231, 76, 60), background=(0, 0, 0)):
    """Render a single binary Bitmap as an RGB Pillow image (legacy helper)."""
    arr = np.empty((bitmap.height, bitmap.width, 3), dtype=np.uint8)
    arr[:, :] = background
    arr[bitmap.pixels.astype(bool)] = brick_color
    return Image.fromarray(arr, "RGB")


def array_to_image(rgb: np.ndarray, scale: int = 1) -> Image.Image:
    image = Image.fromarray(np.ascontiguousarray(rgb), "RGB")
    if scale > 1:
        image = image.resize((image.width * scale, image.height * scale), Image.NEAREST)
    return image


def rgb888_to_rgb444(rgb):
    r, g, b = (int(c) for c in rgb)
    return ((r >> 4) << 8) | ((g >> 4) << 4) | (b >> 4)


def array_to_rgb444(rgb: np.ndarray) -> np.ndarray:
    """(H, W, 3) uint8 -> (H, W) 12-bit words, 0xRGB."""
    a = rgb.astype(np.uint16)
    return ((a[..., 0] >> 4) << 8) | ((a[..., 1] >> 4) << 4) | (a[..., 2] >> 4)
