from pathlib import Path
from generators.color_mapper import array_to_image


def export_bmp(project, variant, path, background=(0, 0, 0), scale=1):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    array_to_image(project.composite(variant, background), scale).save(path, format="BMP")
    return path
