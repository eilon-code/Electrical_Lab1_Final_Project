from pathlib import Path
from generators.color_mapper import array_to_image


def export_image(project, variant, path, background=(0, 0, 0), scale=1):
    """Composite of all visible layers as PNG/BMP/... (format from the suffix)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    array_to_image(project.composite(variant, background), scale).save(path)
    return path
